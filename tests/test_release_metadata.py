"""Signed release metadata (ADR-003): an unchanged build adopts a newer reviewed pin, and every unsafe document is refused.

Everything is synthetic: archives, cosign, probes and host CLIs are the fakes of
tests/test_setup.py. These tests prove the lifecycle logic only; they say nothing
about any real upstream release.
"""
from datetime import date, datetime, time, timedelta, timezone
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock
from scripts import publish_metadata
from storytold_tools import release_metadata as rm
from storytold_tools import setup as s
from storytold_tools.common import ROOT, StorytoldError, digest, encoded, load_json
from storytold_tools.doctor import report as doctor_report
from storytold_tools.releases import load_releases, load_signatures
from tests.test_setup import SetupCase, synthetic_tar, synthetic_zip

# A document must be issued on or after the bundled manifest's review date, and every pin refresh moves that date, so the
# clock here runs from it (noon six days later; 2026-12-20 for a manifest reviewed on 2026-12-14) instead of from a fixed
# day the next refresh would overtake.
REVIEWED = date.fromisoformat(load_releases()['reviewed'])
NOW = datetime.combine(REVIEWED + timedelta(days=6), time(12), tzinfo=timezone.utc)
GOOD_BUNDLE = {'mediaType': 'application/vnd.dev.sigstore.bundle.v0.3+json', 'verificationMaterial': {'x': 1}, 'messageSignature': {'y': 2}}


def moved(releases: dict, app: str, version: str, commit: str) -> dict:
    """A copy of `releases` with `app` at another upstream release; asset names follow the version."""
    out = json.loads(json.dumps(releases)); row = out['apps'][app]; old = row['version']
    row.update(version=version, tag='v' + version, commit=commit)
    for asset in row['assets'].values():
        asset['name'] = asset['name'].replace(old, version)
    return out


class MetadataSetupCase(SetupCase):
    """setup() with the bundled manifest of FakeWorld left untouched: only signed documents bring newer pins."""
    def setUp(self):
        super().setUp()
        temp = tempfile.TemporaryDirectory(prefix='storytold-metadata-'); self.addCleanup(temp.cleanup)
        self.docs = Path(temp.name).resolve()

    def newer(self, app='soundcraft', version='0.22.0', commit='3f9c2a71' * 5, body=b'SYNTHETIC soundcraft 0.22.0', base=None) -> tuple[dict, dict]:
        """Releases and signatures for a newer upstream `app`, its archives served by the fake network."""
        w = self.world; rel = moved(base or w.releases, app, version, commit)
        for plat, asset in rel['apps'][app]['assets'].items():
            member = app + '-cli' + ('.exe' if plat == 'windows-x64' else '')
            data = synthetic_tar(member, body) if asset['name'].endswith('.tar.gz') else synthetic_zip(member, body)
            w.archives[asset['name']] = data; asset.update(sha256=digest(data), bytes=len(data))
        sigs = json.loads(json.dumps(w.signatures))
        sigs['bundles'] = {n: e for n, e in sigs['bundles'].items() if n in {a['name'] for r in rel['apps'].values() for a in r['assets'].values()}}
        return rel, sigs

    def write(self, doc: dict, *, name='storytold-release-metadata.json', bundle=GOOD_BUNDLE) -> Path:
        path = self.docs / name; path.write_bytes(encoded(doc))
        if bundle is not None:
            (self.docs / (name + '.sigstore.json')).write_text(json.dumps(bundle))
        return path

    def document(self, releases=None, signatures=None, *, serial=10, issued=NOW - timedelta(hours=1), **kw) -> dict:
        releases = releases or self.world.releases
        return rm.build(releases, signatures if signatures is not None else self.world.signatures, serial=serial, issued=issued, **kw)

    def setup(self, apps, **kw):
        kw.setdefault('now', NOW)
        return super().setup(apps, **kw)

    def cosign_calls(self):
        return [c for c in self.world.calls if Path(c[0]).name == 'cosign' and 'verify-blob' in c]

    def stored(self):
        return rm.read_state(self.paths['state_dir'])


class AdoptionTests(MetadataSetupCase):
    def test_an_unchanged_build_adopts_a_newer_pin_from_signed_metadata(self):
        bundled_before = json.dumps(self.world.releases, sort_keys=True)
        r = self.setup(['soundcraft']); self.assertEqual(r['status'], 'passed', r['apps'][0])
        self.assertEqual(r['release_metadata']['source'], 'bundled'); old_pin = load_json(self.lock)['apps']['soundcraft']
        rel, sigs = self.newer()
        path = self.write(self.document(rel, sigs))
        r = self.setup(['soundcraft'], upgrade=True, release_metadata=path)
        entry = r['apps'][0]
        self.assertEqual(r['status'], 'passed', entry); self.assertEqual(entry['release'], 'v0.22.0')
        self.assertEqual(self.installed('soundcraft').read_bytes(), b'SYNTHETIC soundcraft 0.22.0')
        pin = load_json(self.lock)['apps']['soundcraft']
        self.assertEqual(pin['revision'], '3f9c2a71' * 5); self.assertTrue(pin['version'].startswith('0.22.0')); self.assertNotEqual(pin, old_pin)
        self.assertEqual(r['release_metadata']['source'], 'refreshed'); self.assertTrue(r['release_metadata']['stored'])
        self.assertTrue(r['release_metadata']['signature_verified']); self.assertEqual(len(self.cosign_calls()), 1)
        # The cosign call names this build's identity and issuer, never one taken from the document.
        call = self.cosign_calls()[0]
        self.assertEqual(call[call.index('--certificate-identity-regexp') + 1], self.world.releases['signers']['sigstore_identity_regexp'])
        self.assertEqual(self.stored()['serial'], 10)
        # The software and its bundled manifest did not change; launch arguments still come from config/apps.json.
        self.assertEqual(json.dumps(self.world.releases, sort_keys=True), bundled_before)
        self.assertEqual(self.world.hosts['claude']['soundcraft']['args'], s.launch_args(self.world.catalog, 'soundcraft', self.paths))
        # A later run without the flag resolves the accepted document: kept, nothing downloaded or verified again.
        self.world.calls.clear()
        r = self.setup(['soundcraft']); self.assertEqual(r['status'], 'passed', r['apps'][0])
        self.assertEqual(r['apps'][0]['release'], 'v0.22.0'); self.assertTrue(r['apps'][0]['install']['unchanged'])
        self.assertFalse([c for c in self.world.calls if c[0] == 'fetch']); self.assertFalse(self.cosign_calls())

    def test_dry_run_checks_the_document_but_runs_and_stores_nothing(self):
        rel, sigs = self.newer(); path = self.write(self.document(rel, sigs))
        r = self.setup(['soundcraft'], dry_run=True, release_metadata=path)
        self.assertEqual(r['apps'][0]['release'], 'v0.22.0'); self.assertFalse(r['release_metadata']['signature_verified'])
        self.assertFalse(r['release_metadata']['stored']); self.assertEqual(self.world.calls, [])
        self.assertEqual(sorted(p.name for p in self.home.iterdir()), [])
        # An invalid document is still refused by the preview.
        bad = self.document(moved(self.world.releases, 'anicraft', '0.4.0', '7a4c6e92' * 5), {**self.world.signatures, 'bundles': {}})
        with self.assertRaisesRegex(StorytoldError, 'anicraft: 0.4.0 is outside'):
            self.setup(['soundcraft'], dry_run=True, release_metadata=self.write(bad, name='bad.json'))

    def test_list_and_doctor_report_the_accepted_document_passively(self):
        rel, sigs = self.newer(); self.setup(['soundcraft'], upgrade=True, release_metadata=self.write(self.document(rel, sigs)))
        listing = s.status(hosts=None, env=self.env, home=self.home, system=self.world.system, run=self.world.run, which=self.world.which,
                           releases=self.world.releases, catalog=self.world.catalog, now=NOW)
        rows = {a['app']: a for a in listing['apps']}
        self.assertEqual(listing['release_metadata']['serial'], 10); self.assertEqual(rows['soundcraft']['manifest'], 'v0.22.0')
        self.assertTrue(rows['soundcraft']['manifest_commit_pinned'])


class RefusalTests(MetadataSetupCase):
    def refused(self, doc_or_path, pattern, **kw):
        path = doc_or_path if isinstance(doc_or_path, Path) else self.write(doc_or_path)
        with self.assertRaisesRegex(StorytoldError, pattern):
            self.setup(['soundcraft'], upgrade=True, release_metadata=path, **kw)
        self.assertIsNone(self.stored()); self.assertFalse([c for c in self.world.calls if c[0] == 'fetch'])
        self.assertFalse(self.installed('soundcraft').exists())

    def test_a_signature_from_another_identity_is_refused_before_parsing(self):
        rel, sigs = self.newer()
        self.refused(self.write(self.document(rel, sigs), bundle={'verificationMaterial': {'forged': True}}), 'Sigstore verification')

    def test_unparseable_bytes_with_a_bad_signature_never_reach_the_parser(self):
        path = self.docs / 'junk.json'; path.write_bytes(b'{not json'); (self.docs / 'junk.json.sigstore.json').write_text('{"verificationMaterial":{}}')
        self.refused(path, 'Sigstore verification')

    def test_missing_bundle_or_cosign_is_refused(self):
        rel, sigs = self.newer()
        self.refused(self.write(self.document(rel, sigs), bundle=None), 'no Sigstore bundle')
        self.world.cosign_ok = None
        self.refused(self.write(self.document(rel, sigs), name='other.json'), 'cosign is required')

    def test_a_document_cannot_change_signers_smoke_tools_or_the_app_set(self):
        rel, sigs = self.newer()
        other = json.loads(json.dumps(rel)); other['signers']['sigstore_identity_regexp'] = '^.*$'
        self.refused(self.document(other, {**sigs, 'signed_by': '^.*$'}), 'may not change the signers')
        other = json.loads(json.dumps(rel)); other['apps']['soundcraft']['smoke_tool'] = 'soundcraft_delete_everything'
        self.refused(self.document(other, sigs), 'may not change the smoke tool')
        other = json.loads(json.dumps(rel)); other['apps']['soundcraft']['args'] = ['--no-roots']
        self.refused(self.document(other, sigs), 'release soundcraft')
        other = json.loads(json.dumps(rel)); del other['apps']['wordcraft']
        self.refused(self.document(other, sigs), 'exactly the catalog apps')

    def test_held_and_pre_root_versions_are_refused(self):
        held = moved(self.world.releases, 'anicraft', '0.4.0', '7a4c6e92' * 5)
        self.refused(self.document(held, {**self.world.signatures, 'bundles': {}}), 'anicraft: 0.4.0 is outside')
        early = moved(self.world.releases, 'anicraft', '0.2.9', '7a4c6e92' * 5)
        self.refused(self.document(early, {**self.world.signatures, 'bundles': {}}), 'anicraft: 0.2.9 is outside')

    def test_expiry_lifetime_and_issue_time_are_enforced(self):
        rel, sigs = self.newer()
        self.refused(self.document(rel, sigs, issued=NOW - timedelta(days=5), lifetime=timedelta(days=2)), 'expired')
        self.refused(self.document(rel, sigs, lifetime=timedelta(days=181)), 'within 180 days')
        self.refused(self.document(rel, sigs, issued=NOW - timedelta(days=19), lifetime=timedelta(days=60)),
                     'older than the manifest this build bundles')

    def test_rollback_and_replay_are_refused(self):
        rel, sigs = self.newer()
        first = self.write(self.document(rel, sigs, serial=10), name='ten.json')
        self.assertEqual(self.setup(['soundcraft'], upgrade=True, release_metadata=first)['status'], 'passed')
        # The identical document again is fine (re-running setup), but an older serial or other bytes under the same one are not.
        self.assertEqual(self.setup(['soundcraft'], release_metadata=first)['status'], 'passed')
        for name, doc in (('nine.json', self.document(rel, sigs, serial=9)),
                          ('ten-other.json', self.document(rel, sigs, serial=10, revoked=['0' * 64]))):
            with self.assertRaisesRegex(StorytoldError, 'rollback or replay'):
                self.setup(['soundcraft'], release_metadata=self.write(doc, name=name))
        self.assertEqual(self.stored()['serial'], 10)

    def test_a_tampered_accepted_document_is_refused_not_replaced(self):
        rel, sigs = self.newer(); self.setup(['soundcraft'], upgrade=True, release_metadata=self.write(self.document(rel, sigs)))
        accepted = self.paths['state_dir'] / rm.DOCUMENT
        accepted.write_bytes(accepted.read_bytes().replace(b'0.22.0', b'0.23.0'))
        with self.assertRaisesRegex(StorytoldError, 'differs from the accepted release metadata'):
            self.setup(['soundcraft'])

    def test_expired_accepted_metadata_blocks_installs_until_a_newer_document(self):
        rel, sigs = self.newer(); self.setup(['soundcraft'], upgrade=True, release_metadata=self.write(self.document(rel, sigs)))
        later = NOW + timedelta(days=60)
        with self.assertRaisesRegex(StorytoldError, 'expired'):
            self.setup(['photocraft'], now=later)
        preview = self.setup(['photocraft'], now=later, dry_run=True)
        self.assertTrue(any('expired' in w for w in preview['warnings'])); self.assertFalse(preview['would_pass'])
        fresh = self.write(self.document(rel, sigs, serial=11, issued=later - timedelta(hours=1)), name='eleven.json')
        self.assertEqual(self.setup(['photocraft'], now=later, release_metadata=fresh)['status'], 'passed')


class RevocationTests(MetadataSetupCase):
    def test_a_document_cannot_pin_what_it_revokes(self):
        rel, sigs = self.newer(); archive = rel['apps']['soundcraft']['assets'][self.world.plat]['sha256']
        with self.assertRaisesRegex(StorytoldError, 'also revokes'):
            self.setup(['soundcraft'], release_metadata=self.write(self.document(rel, sigs, revoked=[archive])))

    def test_a_revoked_installed_binary_is_outdated_and_never_restored(self):
        self.assertEqual(self.setup(['soundcraft'])['status'], 'passed')
        old_binary = load_json(self.lock)['apps']['soundcraft']['sha256']
        rel, sigs = self.newer()
        path = self.write(self.document(rel, sigs, revoked=[old_binary]))
        # Without --upgrade setup refuses to keep it, and says why.
        r = self.setup(['soundcraft'], release_metadata=path)
        self.assertEqual(r['status'], 'failed'); self.assertIn('revoked by release metadata; pass --upgrade', r['apps'][0]['error'])
        # The upgrade's probe fails: the revoked previous binary is not put back.
        self.world.probe_fail_bin_dirs.add(str(self.bin))
        r = self.setup(['soundcraft'], upgrade=True, release_metadata=path); entry = r['apps'][0]
        self.assertEqual(entry['status'], 'promoted_unverified'); self.assertNotIn('rollback', entry)
        self.assertIn('not restored because release metadata revokes it', entry['next'])
        self.assertEqual(self.installed('soundcraft').read_bytes(), b'SYNTHETIC soundcraft 0.22.0')

    def test_revocations_accumulate_so_a_later_document_cannot_reactivate_an_artifact(self):
        rel, sigs = self.newer(); old_archive = self.world.releases['apps']['soundcraft']['assets'][self.world.plat]['sha256']
        r = self.setup(['soundcraft'], upgrade=True, release_metadata=self.write(self.document(rel, sigs, revoked=[old_archive]), name='ten.json'))
        self.assertEqual(r['status'], 'passed', r['apps'][0])
        # Serial 11 omits the revocation and moves SoundCraft back to the revoked release: refused, and the revocation stays.
        back = self.document(self.world.releases, self.world.signatures, serial=11)
        with self.assertRaisesRegex(StorytoldError, 'revocations are permanent'):
            self.setup(['soundcraft'], upgrade=True, release_metadata=self.write(back, name='eleven.json'))
        # Serial 12 omits it too but pins nothing revoked: accepted, and the earlier revocation is kept.
        r = self.setup(['soundcraft'], release_metadata=self.write(self.document(rel, sigs, serial=12), name='twelve.json'))
        self.assertEqual(r['status'], 'passed', r['apps'][0]); self.assertIn(old_archive, self.stored()['revoked'])
        self.assertIn(old_archive, r['release_metadata']['revoked'])

    def test_revocations_outlive_a_newer_bundled_manifest_and_block_the_download(self):
        # The document replaces PhotoCraft's release and revokes the archive the bundled manifest pins.
        rel, sigs = self.newer()
        rel, sigs = self.newer('photocraft', '0.25.0', '5e8b1d04' * 5, b'SYNTHETIC photocraft 0.25.0', base=rel)
        archive = self.world.releases['apps']['photocraft']['assets'][self.world.plat]['sha256']
        r = self.setup(['photocraft'], release_metadata=self.write(self.document(rel, sigs, revoked=[archive])))
        self.assertEqual(r['status'], 'passed', r['apps'][0]); self.assertEqual(r['apps'][0]['release'], 'v0.25.0')
        # A later build bundles newer reviewed pins (still naming that archive): its manifest wins, the revocation still applies.
        newer_build = json.loads(json.dumps(self.world.releases)); newer_build['reviewed'] = (NOW + timedelta(days=10)).date().isoformat()
        self.world.calls.clear()
        r = self.setup(['photocraft'], releases=newer_build, upgrade=True, now=NOW + timedelta(days=11))
        self.assertTrue(r['release_metadata'].get('superseded')); self.assertEqual(r['release_metadata']['source'], 'bundled')
        self.assertIn('revoked by release metadata; nothing was downloaded', r['apps'][0]['error'])
        self.assertFalse([c for c in self.world.calls if c[0] == 'fetch'])


class DoctorTests(unittest.TestCase):
    """doctor reads the accepted document and probe evidence from files; it never runs anything."""
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='storytold-doctor-metadata-'); self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve(); self.home = self.base / 'home'; (self.home / '.codex').mkdir(parents=True)
        self.env = {'PATH': ''}
        self.state = s.state_dir(self.env, self.home); (self.state / 'evidence').mkdir(parents=True)
        bundled = load_releases(); self.rel = moved(bundled, 'soundcraft', '0.22.0', '3f9c2a71' * 5)
        names = {a['name'] for r in self.rel['apps'].values() for a in r['assets'].values()}
        sigs = load_signatures(); sigs = {**sigs, 'bundles': {n: e for n, e in sigs['bundles'].items() if n in names}}
        self.doc = rm.build(self.rel, sigs, serial=7, issued=NOW - timedelta(hours=1), revoked=['a' * 64])
        data = encoded(self.doc); (self.state / rm.DOCUMENT).write_bytes(data)
        (self.state / rm.STATE).write_bytes(encoded({'schema_version': 1, 'serial': 7, 'sha256': digest(data), 'issued': self.doc['issued'],
                                                     'expires': self.doc['expires'], 'accepted_at': rm.stamp(NOW), 'revoked': ['a' * 64]}))
        (self.state / 'installations.lock.json').write_text(json.dumps({'schema_version': 1, 'platform': {}, 'apps': {
            'soundcraft': {'revision': '3f9c2a71' * 5, 'version': '0.22.0 (test)', 'sha256': 'b' * 64},
            'photocraft': {'revision': bundled['apps']['photocraft']['commit'], 'version': '0.24.6 (test)', 'sha256': 'a' * 64}}}))
        (self.state / 'evidence/soundcraft.json').write_text(json.dumps({'status': 'discovery_and_call_passed', 'binary_sha256': 'b' * 64,
                                                                          'captured_at': '2026-12-20T11:00:00+00:00'}))
        (self.state / 'evidence/photocraft.json').write_text(json.dumps({'status': 'discovery_and_call_passed', 'binary_sha256': 'c' * 64}))

    def run_report(self, now=NOW):
        with mock.patch.object(subprocess, 'run', side_effect=AssertionError('doctor executed a process')), \
             mock.patch.object(subprocess, 'Popen', side_effect=AssertionError('doctor started a process')):
            r = doctor_report(self.env, self.base, self.home, [], now=now)
        return r, {a['app']: a for a in r['apps']}

    def test_observations_are_independent_and_carry_freshness(self):
        before = sorted((str(p), p.read_bytes()) for p in self.state.rglob('*') if p.is_file())
        r, apps = self.run_report()
        self.assertEqual(r['schema_version'], 2); self.assertEqual(r['release_metadata']['serial'], 7)
        self.assertEqual(r['release_metadata']['source'], 'refreshed')
        sound = apps['soundcraft']; obs = sound['observations']
        self.assertEqual(sound['manifest_release'], 'v0.22.0'); self.assertIs(sound['up_to_date'], True)
        self.assertEqual(obs['last_probe']['freshness'], 'cached'); self.assertEqual(obs['trust']['value'], 'verified_at_install')
        self.assertEqual(obs['eligibility'], {'value': 'eligible', 'release': 'v0.22.0', 'through': None, 'release_data': 'refreshed', 'freshness': 'cached'})
        self.assertEqual(obs['executable']['value'], 'absent'); self.assertEqual(obs['connection']['freshness'], 'not_checked')
        self.assertEqual(obs['acceptance']['freshness'], 'not_checked')
        photo = apps['photocraft']['observations']
        self.assertEqual(photo['trust']['value'], 'revoked'); self.assertIs(apps['photocraft']['up_to_date'], False)
        self.assertEqual(photo['last_probe']['freshness'], 'stale')  # evidence about another binary than the pinned one
        self.assertEqual(apps['anicraft']['observations']['eligibility']['value'], 'held')
        self.assertEqual(apps['anicraft']['observations']['eligibility']['through'], '0.3.0')
        self.assertEqual(apps['vectorcraft']['observations']['last_probe'], {'value': None, 'freshness': 'not_checked'})
        after = sorted((str(p), p.read_bytes()) for p in self.state.rglob('*') if p.is_file())
        self.assertEqual(before, after)

    def test_expired_and_tampered_documents_are_reported(self):
        r, apps = self.run_report(now=NOW + timedelta(days=60))
        self.assertTrue(r['release_metadata']['expired']); self.assertIn('newer signed document', r['release_metadata']['next'])
        self.assertEqual(apps['soundcraft']['observations']['eligibility']['freshness'], 'stale')
        (self.state / rm.DOCUMENT).write_bytes(encoded({**self.doc, 'serial': 8}))
        r, apps = self.run_report()
        self.assertEqual(r['release_metadata']['source'], 'unreadable')
        self.assertTrue(any(e['host'] == 'release_metadata' for e in r['host_config_errors']))
        self.assertEqual(apps['soundcraft']['manifest_release'], load_releases()['apps']['soundcraft']['tag'])
        self.assertEqual(apps['soundcraft']['observations']['eligibility']['freshness'], 'unknown')
        self.assertNotEqual(apps['soundcraft']['status'], 'registration_unknown')


class PublishTests(unittest.TestCase):
    def test_the_reviewed_checkout_yields_a_valid_document(self):
        doc = publish_metadata.document(serial=3, issued=NOW, lifetime=timedelta(days=30), revoked=[])
        self.assertEqual(doc['kind'], rm.KIND); self.assertEqual(doc['releases'], load_releases()); self.assertEqual(doc['serial'], 3)

    def test_a_pin_the_ledger_does_not_record_is_refused(self):
        from storytold_tools.catalog import load_catalog
        rel = moved(load_releases(), 'soundcraft', '0.22.0', '3f9c2a71' * 5)
        ledger = (ROOT / 'docs/source-ledger.md').read_text(encoding='utf-8')
        self.assertEqual(publish_metadata.unreviewed(rel, load_catalog(), ledger), ['soundcraft v0.22.0 (3f9c2a7)'])
        self.assertEqual(publish_metadata.unreviewed(rel, load_catalog(), ledger + '\nSoundCraft v0.22.0 (`3f9c2a7`) reviewed.\n'), [])


if __name__ == '__main__':
    unittest.main()
