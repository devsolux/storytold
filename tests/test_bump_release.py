"""The workflow's own patch release after a pin move: version bump, changelog section and the jobs around them. Offline."""
from pathlib import Path
import re
import tempfile
import unittest
from storytold_tools.catalog import load_catalog
from storytold_tools.common import ROOT,StorytoldError
from storytold_tools.releases import load_releases
from scripts.bump_release import bump,changelog,next_version,pin_moves

NAMES={app:row['name'] for app,row in load_catalog().items()}
REPORT={'reviewed':'2026-10-24','changed':['pdfcraft','cadcraft'],
        'moves':{'pdfcraft':{'from':'0.11.0','to':'0.11.1'},'cadcraft':{'from':'0.11.0','to':'0.11.0'}}}
PROJECT='{\n  "name": "storytold",\n  "version": "1.5.5",\n  "license": "MIT"\n}\n'
PREVIOUS='## 1.5.5 — 2026-10-23\n\nSummary.\n\n- Old entry.\n'
PINS='- Pins moved: CADCraft 0.11.0 (assets re-published), PdfCraft 0.11.0 → 0.11.1.\n'

class VersionTests(unittest.TestCase):
    def test_patch_bump(self):
        self.assertEqual(next_version('1.5.5'),'1.5.6');self.assertEqual(next_version('1.5.9'),'1.5.10')
    def test_malformed_versions_refused(self):
        for v in ('1.5','1.5.5-rc1','v1.5.5','1.5.x','1.5.5.1'):
            with self.assertRaisesRegex(StorytoldError,'unexpected project version'): next_version(v)

class PinMoveTests(unittest.TestCase):
    def test_sorted_by_display_name_and_republished_assets_named(self):
        self.assertEqual(pin_moves(REPORT,NAMES),['CADCraft 0.11.0 (assets re-published)','PdfCraft 0.11.0 → 0.11.1'])
    def test_no_move_unknown_app_or_malformed_move_refused(self):
        for report in ({'changed':[]},{'moves':{}},{'moves':[]},'not a report'):
            with self.assertRaisesRegex(StorytoldError,'no moved pin'): pin_moves(report,NAMES)
        with self.assertRaisesRegex(StorytoldError,'unknown app'): pin_moves({'moves':{'nope':{'from':'1','to':'2'}}},NAMES)
        with self.assertRaisesRegex(StorytoldError,'malformed move'): pin_moves({'moves':{'cadcraft':{'from':'1'}}},NAMES)

class BumpTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='storytold-bump-');self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name).resolve();(self.root/'packaging').mkdir()
        self.project=self.root/'packaging/project.json';self.project.write_text(PROJECT,encoding='utf-8')
        self.log=self.root/'CHANGELOG.md'
    def test_unreleased_entries_follow_the_pins(self):
        self.log.write_text('# Changelog\n\n## Unreleased\n\n- Pending entry.\n  Continued.\n\n'+PREVIOUS,encoding='utf-8')
        result=bump(self.root,REPORT,NAMES,'2026-10-24','123')
        self.assertEqual((result['previous'],result['version'],result['changelog']),('1.5.5','1.5.6','unreleased_entries_kept'))
        self.assertEqual(result['pins'],['CADCraft 0.11.0 (assets re-published)','PdfCraft 0.11.0 → 0.11.1'])
        self.assertEqual(self.project.read_text(encoding='utf-8'),PROJECT.replace('1.5.5','1.5.6'))
        text=self.log.read_text(encoding='utf-8');flat=' '.join(text.split())
        self.assertTrue(text.startswith('# Changelog\n\n## 1.5.6 — 2026-10-24\n\nAutomated release by the Craft release refresh (run 123): 2 pins'),text)
        self.assertIn('2 pins moved on 2026-10-24. Each moved app needs its card and smoke tool rechecked at the new tag.',flat)
        self.assertNotIn('Unreleased',text);self.assertTrue(all(len(line)<=78 for line in text.splitlines()),text)
        self.assertTrue(text.endswith('\n\n'+PINS+'- Pending entry.\n  Continued.\n\n'+PREVIOUS),text)
    def test_new_section_without_unreleased(self):
        self.log.write_text('# Changelog\n\n'+PREVIOUS,encoding='utf-8')
        result=bump(self.root,REPORT,NAMES,'2026-10-24',None)
        self.assertEqual(result['changelog'],'new_section');text=self.log.read_text(encoding='utf-8')
        self.assertNotIn('run ',text);self.assertIn('refresh: 2 pins',text)
        self.assertTrue(text.startswith('# Changelog\n\n## 1.5.6 — 2026-10-24\n\n'));self.assertTrue(text.endswith('\n\n'+PINS+'\n'+PREVIOUS),text)
    def test_empty_unreleased_section_is_replaced(self):
        self.log.write_text('# Changelog\n\n## Unreleased\n\n'+PREVIOUS,encoding='utf-8')
        self.assertEqual(bump(self.root,REPORT,NAMES,'2026-10-24',None)['changelog'],'new_section')
        text=self.log.read_text(encoding='utf-8');self.assertNotIn('Unreleased',text);self.assertTrue(text.endswith(PINS+'\n'+PREVIOUS),text)
    def test_one_moved_pin_reads_singular(self):
        self.log.write_text('# Changelog\n\n'+PREVIOUS,encoding='utf-8')
        bump(self.root,{'moves':{'wordcraft':{'from':'0.9.0','to':'0.9.1'}}},NAMES,'2026-10-24','7')
        text=self.log.read_text(encoding='utf-8');self.assertIn('(run 7): 1 pin moved on 2026-10-24.',' '.join(text.split()));self.assertIn('- Pins moved: WordCraft 0.9.0 → 0.9.1.\n',text)
    def test_refusals_leave_both_files_unchanged(self):
        cases=(('## Unreleased\n','must start with'),('# Changelog\n\n## 1.5.6 — 2026-10-24\n\nTaken.\n','already has a 1.5.6 section'),
               ('# Changelog\n\nprose first\n','unexpected changelog layout'))
        for text,message in cases:
            self.log.write_text(text,encoding='utf-8')
            with self.assertRaisesRegex(StorytoldError,message): bump(self.root,REPORT,NAMES,'2026-10-24',None)
            self.assertEqual((self.project.read_text(encoding='utf-8'),self.log.read_text(encoding='utf-8')),(PROJECT,text))
        self.log.write_text('# Changelog\n\n'+PREVIOUS,encoding='utf-8')
        with self.assertRaisesRegex(StorytoldError,'no moved pin'): bump(self.root,{'moves':{}},NAMES,'2026-10-24',None)
        with self.assertRaises(ValueError): bump(self.root,REPORT,NAMES,'24.10.2026',None)
        self.project.write_text('{"version": "1.5.5", "nested": {"version": "1.5.5"}}',encoding='utf-8')
        with self.assertRaisesRegex(StorytoldError,'exactly once'): bump(self.root,REPORT,NAMES,'2026-10-24',None)
        self.project.write_text('{"version": 155}',encoding='utf-8')
        with self.assertRaisesRegex(StorytoldError,'must be a string'): bump(self.root,REPORT,NAMES,'2026-10-24',None)
        self.assertEqual(self.log.read_text(encoding='utf-8'),'# Changelog\n\n'+PREVIOUS)

class WorkflowTests(unittest.TestCase):
    """The refresh job bumps before it builds and checks; after the merge, a read-only job builds the release
    files and only the release job, with gh alone, publishes the release with them."""
    def test_refresh_bumps_before_build_and_release_publishes_after_the_merge(self):
        text=(ROOT/'.github/workflows/releases.yml').read_text(encoding='utf-8')
        refresh=text[text.index('\n  refresh:'):text.index('\n  publish:')];publish=text[text.index('\n  publish:'):text.index('\n  verify:')]
        merge=text[text.index('\n  merge:'):text.index('\n  assets:')]
        assets=text[text.index('\n  assets:'):text.index('\n  release:')];release=text[text.index('\n  release:'):]
        self.assertLess(refresh.index('scripts/refresh_releases.py'),refresh.index('scripts/bump_release.py'))
        self.assertLess(refresh.index('scripts/bump_release.py'),refresh.index('scripts/build.py build'))
        self.assertLess(refresh.index('scripts/build.py build'),refresh.index('scripts/check.py'))
        for name in ('packaging/project.json','CHANGELOG.md'):
            self.assertIn(name,refresh);self.assertIn(name,publish)
        for job in (merge,release):
            self.assertNotIn('python',job);self.assertNotIn('actions/checkout',job)
        self.assertIn('--match-head-commit',merge);self.assertIn('sha: ${{ steps.merge.outputs.sha }}',merge)
        # The files come from the merged commit, built without the write token.
        self.assertIn('needs: [refresh, merge]',assets);self.assertIn('contents: read',assets);self.assertNotIn('contents: write',assets)
        self.assertIn('ref: ${{ needs.merge.outputs.sha }}',assets)
        # dist builds the plugin ZIP and reads it back before it can be attached.
        for kind in ('dist','source','dsh'):
            self.assertIn('python scripts/build.py '+kind,assets)
        self.assertEqual(text.count('gh release create'),1);self.assertIn('gh release create',release)
        self.assertIn('needs: [refresh, merge, assets]',release)
        self.assertLess(release.index('sha256sum -c'),release.index('gh release create'))
        self.assertIn("needs.refresh.outputs.version != ''",release);self.assertIn('MERGED_SHA: ${{ needs.merge.outputs.sha }}',release)
        self.assertIn('--target "$MERGED_SHA"',release);self.assertIn('--latest "$@"',release)
    def test_the_bot_pull_request_rides_out_a_transient_api_error(self):
        text=(ROOT/'.github/workflows/releases.yml').read_text(encoding='utf-8')
        publish=text[text.index('\n  publish:'):text.index('\n  verify:')];merge=text[text.index('\n  merge:'):]
        loop=publish[publish.index('for attempt in'):publish.index('\n          done\n')]
        # Each attempt looks before it creates: a create that failed may still have opened the pull request.
        self.assertLess(loop.index('find_pr'),loop.index('gh pr create'));self.assertIn('gh pr edit',loop);self.assertIn('sleep',loop)
        self.assertIn('GitHub said:',publish)
        self.assertLess(merge.index('for attempt in'),merge.index('gh pr list'));self.assertLess(merge.index('gh pr list'),merge.index('gh pr merge'))
    def test_refresh_runs_on_demand_only(self):
        # The operator starts each refresh (make github-run-workflow); no schedule or push starts one.
        text=(ROOT/'.github/workflows/releases.yml').read_text(encoding='utf-8');trigger=text[text.index('\non:'):text.index('\npermissions:')]
        self.assertEqual(trigger,'\non:\n  workflow_dispatch:')
        self.assertEqual(re.findall(r'cron:',text),[])
        # The Sigstore identity names the file path, so the workflow's name is free to change but the file is not.
        self.assertIn(r'\.github/workflows/releases\.yml@refs/heads/main',load_releases()['signers']['sigstore_identity_regexp'])
    def test_only_the_release_workflow_runs_on_github(self):
        # CI runs locally (make ci, make security, the git hooks): the bot's pull request starts no other workflow,
        # and a manual release is gated by make audit on the pushed commit, not by a CI run on GitHub.
        self.assertEqual(sorted(p.name for p in (ROOT/'.github/workflows').iterdir()),['releases.yml'])
        self.assertFalse(any((ROOT/'.github'/name).exists() for name in ('dependabot.yml','dependabot.yaml')))
        make=(ROOT/'Makefile').read_text(encoding='utf-8');release=make[make.index('\ngithub-release:'):]
        self.assertNotIn('gh run list',release);self.assertLess(release.index('$(AUDIT_MAKE) audit'),release.index('gh release create'))
        # make -n runs a recipe line that names $(MAKE) directly, which would publish during a dry run.
        self.assertNotIn('$(MAKE)',release);self.assertNotIn('${MAKE}',release)
