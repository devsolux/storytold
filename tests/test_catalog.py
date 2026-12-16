from copy import deepcopy
import json
import os
from pathlib import Path
import tempfile
import unittest
from storytold_tools.catalog import (APP_IDS,HEADLESS,HEADLESS_SINCE,ROOTS_SINCE,WINDOWLESS_THROUGH,launchable,load_catalog,selected,load_lock,
                                      inventory,templates,preflight,windowless)
from storytold_tools.common import ROOT,encoded,StorytoldError
from tests.support import WorkspaceCase

class CatalogTests(WorkspaceCase):
    def test_catalog_has_every_app(self):
        self.assertEqual(set(self.catalog),set(APP_IDS))
    def test_native_root_flags_exact(self):
        self.assertEqual(sum(a['confinement']=='read_write' for a in self.catalog.values()),len(APP_IDS)-4)
        self.assertEqual({a for a,r in self.catalog.items() if r['confinement']=='os_only'},{'filmcraft','lightcraft','gridcraft','cadcraft'})
        # Every app whose pinned `mcp` can reach the person's open window is launched headless.
        self.assertEqual({a for a,r in self.catalog.items() if '--headless' in r['args']},
                         {'vectorcraft','figcraft','photocraft','texturecraft','wordcraft','materialcraft','lightcraft'})
        self.assertTrue(all(r['args'][:2]==['mcp','--headless'] for r in self.catalog.values() if '--headless' in r['args']))
        self.assertEqual(self.catalog['lightcraft']['args'],['mcp','--headless','--compact'])
        # Both PdfCraft roots apply: a path must be inside --root and inside the matching automation root.
        self.assertEqual(self.catalog['pdfcraft']['args'],['mcp','--automation-read-root','{work}','--automation-write-root','{outputs}','--root','{work}','--compact'])
        # MaterialCraft keeps its short root spelling (the --automation-* aliases arrived in 0.2.0, after its review).
        self.assertEqual(self.catalog['materialcraft']['args'],['mcp','--headless','--read-root','{work}','--write-root','{outputs}'])
        self.assertEqual(self.catalog['texturecraft']['args'],['mcp','--headless','--automation-read-root','{work}','--automation-write-root','{outputs}'])
        # AniCraft 0.3.0 has no open-window route and refuses `--headless` as unknown (WINDOWLESS_THROUGH).
        self.assertEqual(self.catalog['anicraft']['args'],['mcp','--automation-read-root','{work}','--automation-write-root','{outputs}'])
    def test_newly_rooted_apps_need_the_release_that_added_the_flags(self):
        # These releases refuse unknown mcp flags, so an older pin would not start; preflight refuses it before any launch.
        # FigCraft took the roots in 0.7.0 and `--headless` in 0.19.0; the launch needs both.
        for app,old,new in (('deckcraft','v0.7.0','0.8.0'),('designcraft','v0.8.0','0.9.0'),('figcraft','v0.6.0','0.19.0'),('pdfcraft','v0.8.0','0.9.0')):
            self.pins['apps'][app]['version']=old;self.save_pins()
            with self.assertRaisesRegex(StorytoldError,'ignore or refuse them; run setup --app '+app+' --upgrade --replace'): self.pf([app],ack=False)
            self.pins['apps'][app]['version']=f'{new} (v{new}, synthetic)';self.save_pins()
            x=self.pf([app],ack=False)['launches'][0]
            expected=['mcp']+(['--headless'] if app in HEADLESS else [])+['--automation-read-root',str(self.work),'--automation-write-root',str(self.work/'outputs')]
            self.assertEqual(x['args'][:len(expected)],expected)
    def test_headless_apps_need_the_release_that_takes_the_flag(self):
        # Their `mcp` refuses an unknown flag, so an older pin would not start; preflight refuses it before any launch.
        for app,since in HEADLESS_SINCE.items():
            major,minor,patch=since
            older=f'{major}.{minor}.{patch-1}' if patch else f'{major}.{minor-1}.99'
            # A readable older release names the missing flag; an unreadable label fails closed at the first gate it meets.
            for label,message in ((f'{older} (v{older}, synthetic)','predates `mcp --headless`'),('synthetic-test-only','predates'),
                                  (f'{major}.{minor}.{patch}-rc1','predates')):
                with self.subTest(app=app,label=label):
                    self.pins['apps'][app]['version']=label;self.save_pins()
                    with self.assertRaisesRegex(StorytoldError,message+'.*run setup --app '+app+' --upgrade --replace'): self.pf([app])
            current='.'.join(map(str,since))
            self.pins['apps'][app]['version']=f'{current} (v{current}, synthetic)';self.save_pins()
            self.assertEqual(self.pf([app])['launches'][0]['args'][:2],['mcp','--headless'])
        # LightCraft's `mcp` has taken the flag since 0.1.0: no release gate.
        self.pins['apps']['lightcraft']['version']='synthetic-test-only';self.save_pins()
        self.assertEqual(self.pf(['lightcraft'])['launches'][0]['args'],['mcp','--headless','--compact'])
    def test_windowless_apps_launch_only_the_reviewed_release(self):
        # AniCraft's main branch sends plain `mcp` to the person's open window, and the catalog launches it without
        # `--headless`: a newer or unreadable pin must not start. Releases before 0.3.0 take any `--key value` and have no
        # roots, so the window is exactly the reviewed release.
        self.assertFalse(set(WINDOWLESS_THROUGH)&HEADLESS)
        # Every app is launched headless, held at its reviewed release, or reviewed as keeping its launch (with roots) headless
        # on main: SoundCraft and DeckCraft. A new app or a changed main branch must be placed here by a review.
        self.assertEqual(set(WINDOWLESS_THROUGH),{'anicraft','filmcraft','pdfcraft','effectcraft','gridcraft','designcraft','cadcraft'})
        self.assertEqual(HEADLESS|set(WINDOWLESS_THROUGH)|{'soundcraft','deckcraft'},set(APP_IDS))
        self.assertTrue(all(self.catalog[a]['confinement']=='read_write' for a in ('soundcraft','deckcraft')))
        self.assertEqual(ROOTS_SINCE['anicraft'],(0,3,0))
        for app,(major,minor,patch) in WINDOWLESS_THROUGH.items():
            ceiling=f'{major}.{minor}.{patch}'
            for label in (f'{major}.{minor}.{patch+1} (v{major}.{minor}.{patch+1}, synthetic)',f'v{major}.{minor+1}.0',f'{major+1}.0.0'):
                with self.subTest(app=app,label=label):
                    self.assertFalse(launchable(app,label))
                    self.pins['apps'][app]['version']=label;self.save_pins()
                    with self.assertRaisesRegex(StorytoldError,f'{app}: .* is newer than {ceiling}, the last release reviewed'):self.pf([app])
            with self.subTest(app=app,label=ceiling):
                self.assertTrue(launchable(app,ceiling));self.assertFalse(windowless(app,'unreadable'))
                self.pins['apps'][app]['version']=f'{ceiling} (v{ceiling}, synthetic)';self.save_pins()
                self.assertEqual(self.pf([app])['launches'][0]['args'][:1],['mcp'])
        self.assertTrue(windowless('soundcraft','99.0.0'));self.assertTrue(windowless('deckcraft','99.0.0'))
        for label,message in (('0.3.1 (v0.3.1, synthetic)','is newer than 0.3.0'),('v0.4.0','is newer than 0.3.0'),
                              ('1.0.0 (v1.0.0, synthetic)','is newer than 0.3.0'),('0.2.1 (v0.2.1, synthetic)','predates its root flags'),
                              ('synthetic-test-only','predates its root flags'),('0.3.0-nightly.20261212','predates its root flags'),
                              ('0.3.0abc','predates its root flags')):
            with self.subTest(label=label):
                self.assertFalse(launchable('anicraft',label))
                self.pins['apps']['anicraft']['version']=label;self.save_pins()
                with self.assertRaisesRegex(StorytoldError,message):self.pf(['anicraft'])
        self.assertFalse(windowless('anicraft','0.3.1'));self.assertFalse(windowless('anicraft','unreadable'))
        self.assertTrue(windowless('photocraft','synthetic-test-only'))
        for label in ('0.3.0 (v0.3.0, synthetic)','v0.3.0'):
            self.assertTrue(launchable('anicraft',label))
            self.pins['apps']['anicraft']['version']=label;self.save_pins()
            x=self.pf(['anicraft'],ack=False)['launches'][0]
            self.assertEqual(x['args'],['mcp','--automation-read-root',str(self.work),'--automation-write-root',str(self.work/'outputs')])
    def test_roots_need_a_release_that_honours_them(self):
        # SoundCraft before 0.7.0 ignores unknown mcp flags, so an older or unreadable pin must not launch with roots.
        for label in ('0.6.1 (v0.6.1, synthetic)','synthetic-test-only','v0.6.9','0.7.0-rc1','٠.٧.٠','0.7.0abc'):
            self.pins['apps']['soundcraft']['version']=label;self.save_pins()
            with self.assertRaisesRegex(StorytoldError,'--upgrade --replace'): self.pf(['soundcraft'],ack=False)
        for label in ('0.7.0 (v0.7.0, synthetic)','v0.10.2'):
            self.pins['apps']['soundcraft']['version']=label;self.save_pins()
            x=self.pf(['soundcraft'],ack=False)['launches'][0]
            self.assertEqual(x['args'],['mcp','--automation-read-root',str(self.work),'--automation-write-root',str(self.work/'outputs')])
    def test_only_documented_compact_flags(self):
        self.assertEqual({a for a,r in self.catalog.items() if '--compact' in r['args']},{'pdfcraft','lightcraft'})
    def test_no_live_or_http_flags(self):
        for row in self.catalog.values():
            self.assertNotIn('--connect',row['args']);self.assertNotIn('--bridge',row['args'])
    def test_selection_rejects_duplicates_and_unknown(self):
        for value in (['gridcraft','gridcraft'],['unknown']):
            with self.assertRaises(StorytoldError): selected(value)
    def test_inventory_does_not_execute(self):
        r=inventory(self.bin,list(APP_IDS),self.catalog)
        self.assertTrue(r['all_present']);self.assertFalse(r['executed_binaries'])
    def test_inventory_reports_missing_independently(self):
        (self.bin/('gridcraft-cli'+('.exe' if os.name=='nt' else ''))).unlink()
        r=inventory(self.bin,['gridcraft','photocraft'],self.catalog)
        self.assertFalse(r['all_present']);self.assertTrue(r['apps'][1]['present'])
    def test_preflight_contains_absolute_exact_argv(self):
        pf=self.pf(['vectorcraft']);x=pf['launches'][0]
        self.assertEqual(x['args'][0:2],['mcp','--headless'])
        self.assertEqual(x['working_directory'],str(self.work))
        self.assertFalse(pf['native_runtime_verified'])
    def test_example_lock_is_not_accepted(self):
        with self.assertRaises(StorytoldError): load_lock(ROOT/'config/installations.lock.example.json',['photocraft'])
    def test_platform_mismatch_rejected(self):
        self.pins['platform']['system']='DifferentOS';self.save_pins()
        with self.assertRaises(StorytoldError): self.pf()
    def test_hash_mismatch_rejected(self):
        self.pins['apps']['photocraft']['sha256']='a'*64;self.save_pins()
        with self.assertRaises(StorytoldError): self.pf()
    def test_mutable_or_placeholder_revision_rejected(self):
        for revision in ('main','latest','0'*40):
            self.pins['apps']['photocraft']['revision']=revision;self.save_pins()
            with self.assertRaises(StorytoldError): self.pf()
    def test_unknown_and_malformed_unused_lock_entries_rejected(self):
        self.pins['apps']['gridcraft']['version']=None;self.save_pins()
        with self.assertRaises(StorytoldError): self.pf(['photocraft'])
    def test_unconfined_needs_explicit_ack(self):
        with self.assertRaises(StorytoldError): self.pf(['gridcraft'],ack=False)
        pf=self.pf(['gridcraft'],ack=True);self.assertFalse(pf['os_isolation_verified'])
    def test_wrong_output_root_rejected(self):
        with self.assertRaises(StorytoldError): preflight(self.bin,self.work,self.work/'inputs',self.lock,['photocraft'],self.catalog)
    def test_binary_group_write_rejected(self):
        if os.name=='nt': self.skipTest('POSIX mode check')
        (self.bin/'photocraft-cli').chmod(0o775)
        with self.assertRaises(StorytoldError): self.pf()
    def test_hardlinked_binary_rejected(self):
        p=self.bin/('photocraft-cli'+('.exe' if os.name=='nt' else ''))
        os.link(p,self.base/'binary-link')
        with self.assertRaises(StorytoldError): self.pf()
    def test_catalog_mutation_requires_reviewed_implementation(self):
        root=self.base/'catalog-copy';(root/'config').mkdir(parents=True)
        c=json.loads((ROOT/'config/apps.json').read_text());c['apps'][1]['args']=['mcp']
        (root/'config/apps.json').write_bytes(encoded(c))
        with self.assertRaises(StorytoldError): load_catalog(root)
    def test_templates_contain_only_direct_native_stdio(self):
        d=templates(self.catalog)
        for body in d.values():
            v=json.loads(body);self.assertEqual(set(v['mcpServers']),set(APP_IDS))
            for app,s in v['mcpServers'].items():
                self.assertIn(app+'-cli',s['command']);self.assertNotIn('url',s)
    def test_fingerprint_changes_with_workspace(self):
        from storytold_tools.workspace import init_workspace
        first=self.pf()['launches'][0]['fingerprint']
        w=self.base/'other';init_workspace(w)
        pf=preflight(self.bin,w,w/'outputs',self.lock,['photocraft'],self.catalog)
        self.assertNotEqual(first,pf['launches'][0]['fingerprint'])

    def test_lock_in_native_workspace_rejected(self):
        self.lock=self.work/'outputs/untrusted-lock.json'
        self.save_pins()
        with self.assertRaises(StorytoldError):
            self.pf()
