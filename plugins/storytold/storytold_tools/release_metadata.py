"""Independently refreshed, signed release metadata (docs/architecture.md, ADR-003).

The release manifest and Sigstore bundle store that a Storytold build bundles
(config/releases.json, config/signatures.json) stay its reviewed bootstrap. A
maintainer may publish both again, after the review the source ledger records, as
one document (`storytold-release-metadata.json`) with a Sigstore bundle beside it
(`<document>.sigstore.json`), signed keyless by the same release-workflow identity
the bundled manifest pins. An installed build adopts such a document only when an
operator passes it to `setup --release-metadata`, so a compatible newer upstream
release needs no Storytold source change, rebuild or software release:

- the signature is checked over the exact bytes, against the bundled signers,
  before the document is parsed;
- the document may change release pins, archives, Sigstore bundles and
  revocations only. The app set, the signers, each app's smoke tool and every
  launch argument belong to the software (config/apps.json and this build's
  version gates), and every pin must pass `launchable`, so metadata can never
  move an app past `WINDOWLESS_THROUGH` or below `ROOTS_SINCE`/`HEADLESS_SINCE`;
- it must be no older than the bundled manifest, newer than any document accepted
  before (an equal serial only for the identical document), and not expired;
- revocations accumulate: no later document can pin what an accepted one revoked.

The accepted document and its state stay in the private setup state folder, so
later `setup` and `doctor` runs resolve the same pins until a newer document is
accepted or a newer build bundles newer pins; its revocations keep applying either
way. Resolving reads files only: nothing here downloads, and nothing but the
explicit acceptance runs cosign.
"""
from __future__ import annotations
from datetime import datetime, timedelta, timezone
from pathlib import Path
import re
import tempfile
from typing import Callable
from .catalog import APP_IDS, launchable
from .common import MAX_JSON, StorytoldError, digest, encoded, keys, parse_json, replace_file, require, sha, snapshot
from .releases import pinned_archives, validate_releases, validate_signature_store

KIND = 'storytold-release-metadata'
SCHEMA_VERSION = 1
DOCUMENT = 'release-metadata.json'          # the accepted document, byte for byte as signed
STATE = 'release-metadata.state.json'       # serial, digest, validity and revocations of the accepted document
MAX_LIFETIME = timedelta(days=180)
DEFAULT_LIFETIME = timedelta(days=45)
STAMP = '%Y-%m-%dT%H:%M:%SZ'
Runner = Callable[[list[str]], tuple[int, str, str]]
Which = Callable[[str], str | None]


def stamp(moment: datetime) -> str:
    return moment.astimezone(timezone.utc).strftime(STAMP)


def instant(value: object, label: str) -> datetime:
    require(isinstance(value, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z', value), f'release metadata {label} must be YYYY-MM-DDTHH:MM:SSZ')
    try:
        return datetime.strptime(value, STAMP).replace(tzinfo=timezone.utc)
    except ValueError:
        raise StorytoldError(f'release metadata {label} is not a valid time') from None


def build(releases: dict, signatures: dict, *, serial: int, issued: datetime, lifetime: timedelta = DEFAULT_LIFETIME,
          revoked: tuple[str, ...] | list[str] = ()) -> dict:
    """The document a maintainer signs; scripts/publish_metadata.py adds the review checks around it."""
    return {'schema_version': SCHEMA_VERSION, 'kind': KIND, 'serial': serial, 'issued': stamp(issued),
            'expires': stamp(issued + lifetime), 'revoked': sorted({sha(r) for r in revoked}),
            'releases': releases, 'signatures': signatures}


def validate(doc: object, bundled: dict) -> dict:
    """Schema and policy checks against the build's bundled manifest; no signature, clock or state is consulted."""
    doc = keys(doc, {'schema_version', 'kind', 'serial', 'issued', 'expires', 'revoked', 'releases', 'signatures'}, label='release metadata')
    require(doc['kind'] == KIND and type(doc['schema_version']) is int and doc['schema_version'] == SCHEMA_VERSION,
            'not a Storytold release metadata document of a supported version')
    require(type(doc['serial']) is int and 0 < doc['serial'] < 2**63, 'release metadata serial must be a positive integer')
    issued, expires = instant(doc['issued'], 'issue time'), instant(doc['expires'], 'expiry')
    require(issued < expires <= issued + MAX_LIFETIME, f'release metadata must expire after it is issued and within {MAX_LIFETIME.days} days')
    require(doc['issued'][:10] >= bundled['reviewed'],
            f"release metadata issued {doc['issued'][:10]} is older than the manifest this build bundles ({bundled['reviewed']})")
    releases = validate_releases(doc['releases'])
    # The trust root and the integration contract are the software's; metadata carries release data only.
    require(releases['signers'] == bundled['signers'], 'release metadata may not change the signers this build trusts')
    require(set(releases['apps']) == set(bundled['apps']) == set(APP_IDS), 'release metadata must list exactly the catalog apps')
    for app, row in releases['apps'].items():
        require(row['smoke_tool'] == bundled['apps'][app]['smoke_tool'],
                f"{app}: release metadata may not change the smoke tool ({bundled['apps'][app]['smoke_tool']}); that needs a software update")
        require(launchable(app, row['version']),
                f"{app}: {row['version']} is outside this build's reviewed launch window (ROOTS_SINCE, HEADLESS_SINCE, WINDOWLESS_THROUGH)")
    signatures = validate_signature_store(doc['signatures'], releases)
    require(isinstance(doc['revoked'], list) and doc['revoked'] == sorted(set(doc['revoked'])), 'revoked must be a sorted list without repeats')
    revoked = {sha(r) for r in doc['revoked']}
    pinned = set(pinned_archives(releases).values()) | {e['binary_sha256'] for e in signatures['bundles'].values()}
    require(not revoked & pinned, 'release metadata pins an archive or binary it also revokes')
    return doc


def verify_signature(data: bytes, bundle: bytes, signers: dict, *, run: Runner, which: Which, name: str) -> None:
    """cosign verify-blob over a private copy of exactly the bytes the caller then parses (no swap between check and use)."""
    cosign = which('cosign')
    require(cosign, 'cosign is required to verify refreshed release metadata (https://docs.sigstore.dev/cosign/system_config/installation/); '
                    'without it, setup keeps the release manifest this build bundles')
    with tempfile.TemporaryDirectory(prefix='storytold-metadata-') as td:
        blob, sig = Path(td) / 'document.json', Path(td) / 'document.json.sigstore.json'
        blob.write_bytes(data); sig.write_bytes(bundle)
        code, out, err = run([cosign, 'verify-blob', '--bundle', str(sig), '--certificate-identity-regexp', signers['sigstore_identity_regexp'],
                              '--certificate-oidc-issuer', signers['sigstore_oidc_issuer'], str(blob)])
    require(code == 0, f"{name}: Sigstore verification against this build's release identity failed:\n{(out + err).strip()[:800]}")


def read_state(state_dir: Path) -> dict | None:
    path = state_dir / STATE
    if not path.is_file():
        return None
    state = keys(parse_json(snapshot(path, limit=MAX_JSON, body=True)[2] or b''),
                 {'schema_version', 'serial', 'sha256', 'issued', 'expires', 'accepted_at', 'revoked'}, label='release metadata state')
    require(state['schema_version'] == 1 and type(state['serial']) is int, 'unsupported release metadata state')
    sha(state['sha256']); instant(state['issued'], 'issue time'); instant(state['expires'], 'expiry')
    require(isinstance(state['revoked'], list), 'release metadata state revoked must be a list')
    for r in state['revoked']:
        sha(r)
    return state


def summary(source: str, *, bundled: dict, state: dict | None, now: datetime, **extra: object) -> dict:
    info = {'source': source, 'bundled_reviewed': bundled['reviewed'], 'revoked': list(state['revoked']) if state else []}
    if state:
        info.update(serial=state['serial'], sha256=state['sha256'], issued=state['issued'], expires=state['expires'],
                    accepted_at=state['accepted_at'], expired=now >= instant(state['expires'], 'expiry'))
    info.update(extra)
    return info


def check(document: Path, *, state_dir: Path, bundled: dict, run: Runner, which: Which, now: datetime, verify: bool = True) -> dict:
    """Every check an operator-supplied document must pass before it is used; reads, never writes.

    `verify=False` is the preview (`setup --dry-run`): all checks but the
    signature, so nothing is executed. Such a result can never be stored.
    """
    data = snapshot(document, limit=MAX_JSON, body=True)[2] or b''
    if verify:
        bundle = document.with_name(document.name + '.sigstore.json')
        require(bundle.is_file(), f'no Sigstore bundle beside the release metadata: expected {bundle}')
        # Trust precedes parsing: the signature is checked over these exact bytes before they are read as JSON.
        verify_signature(data, snapshot(bundle, limit=MAX_JSON, body=True)[2] or b'', bundled['signers'], run=run, which=which, name=document.name)
    doc = validate(parse_json(data), bundled)
    require(now < instant(doc['expires'], 'expiry'), f"release metadata serial {doc['serial']} expired at {doc['expires']}")
    previous = read_state(state_dir)
    not_older(doc['serial'], digest(data), previous)
    state = {'schema_version': 1, 'serial': doc['serial'], 'sha256': digest(data), 'issued': doc['issued'], 'expires': doc['expires'],
             'accepted_at': stamp(now), 'revoked': still_revoked(doc, previous)}
    info = summary('refreshed', bundled=bundled, state=state, now=now, stored=False, signature_verified=verify)
    info.pop('accepted_at')  # not accepted yet: `store` records the time
    return {'data': data, 'doc': doc, 'state': state, 'verified': verify, 'info': info}


def still_revoked(doc: dict, previous: dict | None) -> list[str]:
    """Revocations accumulate: a newer document cannot pin, and so reactivate, what an accepted one revoked."""
    earlier = set(previous['revoked']) if previous else set()
    pinned = set(pinned_archives(doc['releases']).values()) | {e['binary_sha256'] for e in doc['signatures']['bundles'].values()}
    require(not pinned & earlier, 'release metadata pins an artifact an earlier accepted document revoked; revocations are permanent '
                                  'for this installation')
    return sorted(earlier | set(doc['revoked']))


def not_older(serial: int, checksum: str, previous: dict | None) -> None:
    if previous is not None:
        require(serial > previous['serial'] or (serial == previous['serial'] and checksum == previous['sha256']),
                f"release metadata serial {serial} is not newer than the accepted serial {previous['serial']}; "
                'an older or different document with the same serial is refused (rollback or replay)')


def store(state_dir: Path, checked: dict, *, log: Callable[[str], None] = lambda s: None) -> dict:
    """Keep a verified document as the accepted one; the caller holds the setup run lock."""
    require(checked['verified'], 'release metadata is stored only after its signature was verified')
    # Checked again under the lock: another run may have accepted a newer document meanwhile.
    previous = read_state(state_dir)
    not_older(checked['state']['serial'], checked['state']['sha256'], previous)
    checked['state']['revoked'] = still_revoked(checked['doc'], previous)
    # The document first: a state that names a missing or other document is refused by `resolve`.
    replace_file(state_dir / DOCUMENT, checked['data'])
    replace_file(state_dir / STATE, encoded(checked['state']))
    doc = checked['doc']
    log(f"accepted release metadata serial {doc['serial']} (issued {doc['issued']}, expires {doc['expires']})")
    return {**checked['info'], 'revoked': checked['state']['revoked'], 'accepted_at': checked['state']['accepted_at'], 'stored': True}


def resolve(state_dir: Path, bundled: dict, bundled_signatures: Callable[[], dict], *, now: datetime) -> tuple[dict, Callable[[], dict], dict]:
    """Passive: the accepted document while it is the newest source, else the bundled manifest. Reads files only.

    Returns the releases, a function returning the matching signature store, and a
    summary. A state that does not match its document, or a document that no longer
    validates, raises: tampered or broken state is never silently replaced.
    """
    state = read_state(state_dir)
    if state is None:
        return bundled, bundled_signatures, summary('bundled', bundled=bundled, state=None, now=now)
    if state['issued'][:10] < bundled['reviewed']:
        # A newer Storytold build bundles newer reviewed pins; the accepted document's revocations still apply.
        return bundled, bundled_signatures, summary('bundled', bundled=bundled, state=state, now=now, superseded=True)
    data = snapshot(state_dir / DOCUMENT, limit=MAX_JSON, body=True)[2] or b''
    require(digest(data) == state['sha256'], f'{state_dir / DOCUMENT} differs from the accepted release metadata; '
                                             'pass the signed document to setup --release-metadata again')
    doc = validate(parse_json(data), bundled)
    require(doc['serial'] == state['serial'], 'release metadata state names another serial')
    return doc['releases'], lambda: doc['signatures'], summary('refreshed', bundled=bundled, state=state, now=now)


def revoked_hit(revoked: list[str] | set[str], *values: str | None) -> bool:
    return any(v in set(revoked) for v in values if v)


def text_summary(info: dict) -> str:
    if info.get('source') == 'refreshed':
        return f"refreshed release metadata serial {info['serial']} (expires {info['expires']})"
    return f"bundled release manifest reviewed {info['bundled_reviewed']}"

