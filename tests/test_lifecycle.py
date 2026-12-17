"""v1.3.1 lifecycle guarantees: promotion recovery, removal ownership, host replacement restore, evidence identity, strict CI provenance.

Everything runs against synthetic state in temporary directories with the
injected FakeWorld; fault injection patches the exact boundaries (binary
replace, lock write, marker cleanup, host add/remove) without touching real
applications or host configurations.
"""
import asyncio
from datetime import datetime, timezone
import json
from pathlib import Path
import errno
import os
import re
import subprocess
import sys
import threading
import time
import unittest
from unittest import mock
from storytold_tools import setup as s
from storytold_tools.catalog import APP_IDS, preflight
from storytold_tools.common import ROOT, StorytoldError, digest, encoded, load_json
from storytold_tools.configuration import generate
from storytold_tools.releases import load_releases, require_complete_bundles
from tests.support import successful_report
from tests.test_setup import SetupCase

def mark(case, app, candidate, previous_pin, commit=None, label='test label'):
    marker=s.recovery_marker(case.paths,app);marker.parent.mkdir(exist_ok=True)
    marker.write_bytes(encoded({'schema_version':1,'app':app,'candidate_sha256':candidate,'previous_sha256':previous_pin['sha256'] if previous_pin else None,
                                'previous_pin':previous_pin,'commit':commit or (previous_pin or {}).get('revision') or 'a'*40,'label':label,'written_at':'2026-10-12T00:00:00+00:00'}))
    return marker

class PromotionRecoveryTests(SetupCase):
    def upgrade_target(self,body=b'SYNTHETIC v2'):
        self.world.releases['apps']['photocraft']['commit']='f0e1d2c3'*5;self.world.set_archive('photocraft',body)

    def test_failure_before_promotion_leaves_no_marker_and_no_change(self):
        self.setup(['photocraft']);before=self.snapshot_state();self.upgrade_target()
        self.world.fail_fetch={self.world.releases['apps']['photocraft']['assets']['macos']['name']}
        r=self.setup(['photocraft'],upgrade=True);self.assertEqual(r['status'],'failed')
        self.assertEqual(self.snapshot_state(),before);self.assertFalse(s.recovery_marker(self.paths,'photocraft').exists())
        self.assertEqual(s.recovery_state(self.paths,self.world.catalog,'photocraft'),{'state':'none'})

    def test_failure_during_binary_replace_is_reverted_on_the_next_run(self):
        self.setup(['photocraft']);before=self.snapshot_state();self.upgrade_target();target=str(self.installed('photocraft'))
        real_replace=s.os.replace
        def failing_replace(src,dst):
            if str(dst)==target: raise OSError('synthetic rename failure')
            return real_replace(src,dst)
        with mock.patch.object(s.os,'replace',failing_replace):
            r=self.setup(['photocraft'],upgrade=True)
        self.assertEqual(r['status'],'failed');self.assertIn('synthetic rename failure',r['apps'][0]['error'])
        self.assertEqual(self.installed('photocraft').read_bytes(),b'SYNTHETIC photocraft');self.assertEqual(self.lock.read_bytes(),before['lock'])
        marker=s.recovery_marker(self.paths,'photocraft');self.assertTrue(marker.is_file())  # kept: the exception path clears staging only
        self.assertEqual(s.recovery_state(self.paths,self.world.catalog,'photocraft')['state'],'reverted')
        r=self.setup(['photocraft'],upgrade=True);self.assertEqual(r['status'],'passed',r['apps'][0]);self.assertEqual(r['apps'][0]['recovery'],'reverted')
        self.assertEqual(self.installed('photocraft').read_bytes(),b'SYNTHETIC v2');self.assertFalse(marker.exists())
        exe=self.installed('photocraft');self.assertFalse(exe.with_name(exe.name+'.storytold-new').exists())

    def test_failure_while_writing_the_lock_keeps_the_marker_and_completes_later(self):
        self.setup(['photocraft']);old_lock=self.lock.read_bytes();self.upgrade_target();self.world.calls.clear()
        with mock.patch.object(s,'pin',side_effect=OSError('synthetic lock write failure')):
            r=self.setup(['photocraft'],upgrade=True)
        self.assertEqual(r['status'],'failed');self.assertIn('synthetic lock write failure',r['apps'][0]['error'])
        self.assertEqual(self.installed('photocraft').read_bytes(),b'SYNTHETIC v2');self.assertEqual(self.lock.read_bytes(),old_lock)  # binary new, lock old
        marker=s.recovery_marker(self.paths,'photocraft');self.assertTrue(marker.is_file());self.assertFalse((self.paths['state_dir']/'staging/photocraft').exists())
        self.assertEqual(self.mcp_mutations(),[]);self.assertEqual(s.recovery_state(self.paths,self.world.catalog,'photocraft')['state'],'completable')
        self.assertFalse(s.managed_binary(self.paths,self.world.catalog,'photocraft')['owned'])
        r=self.setup(['photocraft']);entry=r['apps'][0];self.assertEqual(r['status'],'passed',entry);self.assertEqual(entry['recovery'],'completable')
        self.assertTrue(any('completed an interrupted upgrade' in l for l in self.world.logs))
        self.assertEqual(load_json(self.lock)['apps']['photocraft']['sha256'],digest(b'SYNTHETIC v2'));self.assertEqual(load_json(self.lock)['apps']['photocraft']['revision'],'f0e1d2c3'*5)
        self.assertFalse(marker.exists());self.assertTrue(entry['install']['unchanged']);self.assertEqual(entry['registrations'][0]['status'],'already_registered')
        r=self.setup(['photocraft']);self.assertNotIn('recovery',r['apps'][0])  # idempotent: nothing left to reconcile

    def test_failure_finalizing_the_marker_leaves_a_consistent_state(self):
        self.setup(['photocraft']);self.upgrade_target()
        with mock.patch.object(s,'clear_recovery_marker',side_effect=OSError('synthetic unlink failure')):
            r=self.setup(['photocraft'],upgrade=True)
        self.assertEqual(r['status'],'failed');self.assertIn('synthetic unlink failure',r['apps'][0]['error'])
        self.assertTrue(s.managed_binary(self.paths,self.world.catalog,'photocraft')['owned']);self.assertTrue(s.recovery_marker(self.paths,'photocraft').is_file())
        self.assertEqual(s.recovery_state(self.paths,self.world.catalog,'photocraft')['state'],'consistent')
        r=self.setup(['photocraft']);self.assertEqual(r['status'],'passed');self.assertEqual(r['apps'][0]['recovery'],'consistent');self.assertFalse(s.recovery_marker(self.paths,'photocraft').exists())

    def test_marker_with_active_matching_neither_refuses_and_keeps_everything(self):
        self.setup(['photocraft']);old_pin=load_json(self.lock)['apps']['photocraft'];old_lock=self.lock.read_bytes()
        marker=mark(self,'photocraft',digest(b'candidate never seen'),old_pin);self.installed('photocraft').write_bytes(b'SOMETHING ELSE');self.world.calls.clear()
        for _ in range(2):
            r=self.setup(['photocraft'],upgrade=True);self.assertEqual(r['status'],'failed');self.assertIn('matches neither',r['apps'][0]['error'])
            self.assertEqual(self.installed('photocraft').read_bytes(),b'SOMETHING ELSE');self.assertEqual(self.lock.read_bytes(),old_lock);self.assertTrue(marker.is_file())
        r=self.remove(['photocraft']);self.assertEqual(r['status'],'attention');self.assertEqual(r['apps'][0]['recovery'],'ambiguous');self.assertEqual(self.mcp_mutations(),[])
        self.assertTrue(self.installed('photocraft').exists());self.assertTrue(marker.is_file());self.assertEqual(self.lock.read_bytes(),old_lock)
        st=s.status(hosts=None,env=self.env,home=self.home,system='Darwin',run=self.world.run,which=self.world.which,releases=self.world.releases,catalog=self.world.catalog)
        self.assertEqual([a['recovery'] for a in st['apps'] if a['app']=='photocraft'],['ambiguous'])

    def test_corrupt_marker_refuses_without_deleting_it(self):
        self.setup(['photocraft']);marker=s.recovery_marker(self.paths,'photocraft');marker.parent.mkdir(exist_ok=True);marker.write_bytes(b'{not json')
        r=self.setup(['photocraft']);self.assertEqual(r['status'],'failed');self.assertIn('unreadable',r['apps'][0]['error']);self.assertTrue(marker.is_file())
        marker.write_bytes(encoded({'schema_version':1,'app':'vectorcraft'}))  # wrong app, missing fields
        r=self.setup(['photocraft']);self.assertEqual(r['status'],'failed');self.assertIn('unreadable',r['apps'][0]['error']);self.assertTrue(marker.is_file())
        self.assertTrue(s.managed_binary(self.paths,self.world.catalog,'photocraft')['owned'])  # the installation itself was not touched

    def test_stale_marker_with_untouched_installation_is_cleared(self):
        self.setup(['photocraft']);old_pin=load_json(self.lock)['apps']['photocraft']
        marker=mark(self,'photocraft',digest(b'never promoted'),old_pin)
        self.assertEqual(s.recovery_state(self.paths,self.world.catalog,'photocraft')['state'],'reverted')
        r=self.setup(['photocraft']);self.assertEqual(r['status'],'passed');self.assertEqual(r['apps'][0]['recovery'],'reverted');self.assertFalse(marker.exists())

    def test_installation_works_again_after_recovery(self):
        self.setup(['photocraft']);self.upgrade_target()
        with mock.patch.object(s,'pin',side_effect=OSError('synthetic')): self.setup(['photocraft'],upgrade=True)
        self.assertEqual(self.setup(['photocraft'])['status'],'passed')  # recovery
        self.world.releases['apps']['photocraft']['commit']='0a1b2c3d'*5;self.world.set_archive('photocraft',b'SYNTHETIC v3')
        r=self.setup(['photocraft'],upgrade=True);self.assertEqual(r['status'],'passed',r['apps'][0])
        self.assertEqual(self.installed('photocraft').read_bytes(),b'SYNTHETIC v3');self.assertTrue(s.managed_binary(self.paths,self.world.catalog,'photocraft')['owned'])

class RemovalOwnershipTests(SetupCase):
    def test_registration_with_same_path_but_different_arguments_is_kept(self):
        self.setup(['photocraft']);self.world.hosts['codex']['photocraft']['args']=['mcp','--extra'];self.world._sync_codex_toml()
        r=self.remove(['photocraft']);rows={x['host']:x for x in r['apps'][0]['registrations']}
        self.assertEqual(rows['codex']['action'],'kept');self.assertIn('arguments',rows['codex']['reason']);self.assertEqual(rows['claude']['action'],'unregister')
        self.assertEqual(r['status'],'attention');self.assertIn('photocraft',self.world.hosts['codex'])
        # The kept entry still launches the managed binary, so binary and pin stay instead of dangling.
        entry=r['apps'][0];self.assertEqual(entry['binary']['action'],'kept');self.assertIn('`codex mcp remove photocraft`',entry['binary']['reason'])
        self.assertTrue(self.installed('photocraft').exists());self.assertEqual(entry['pin']['action'],'kept')

    def test_remove_archives_every_evidence_file_instead_of_deleting(self):
        self.setup(['photocraft']);ev=self.paths['evidence_dir']
        for name in ('photocraft-candidate.json','photocraft-call.json'): (ev/name).write_text('{"kept": true}')
        r=self.remove(['photocraft']);self.assertEqual(r['status'],'ok',r)
        for name in ('photocraft.json','photocraft-candidate.json','photocraft-call.json'): self.assertFalse((ev/name).exists(),name)
        archived={p.name.rsplit('-2',1)[0] for p in (ev/'archive').iterdir()}
        self.assertEqual(archived,{'photocraft','photocraft-candidate','photocraft-call'})

    def test_registration_in_another_scope_is_kept(self):
        self.setup(['photocraft']);self.world.claude_scope='Project config (shared via .mcp.json)'
        r=self.remove(['photocraft']);rows={x['host']:x for x in r['apps'][0]['registrations']}
        self.assertEqual(rows['claude']['action'],'kept');self.assertIn('scope',rows['claude']['reason']);self.assertIn('photocraft',self.world.hosts['claude'])

    def test_registration_absent_from_the_user_scope_file_is_kept(self):
        self.setup(['photocraft']);(self.home/'.codex/config.toml').write_text('[other]\nkeep = true\n')
        r=self.remove(['photocraft']);rows={x['host']:x for x in r['apps'][0]['registrations']}
        self.assertEqual(rows['codex']['action'],'kept');self.assertIn('scope cannot be confirmed',rows['codex']['reason'])

    def test_registration_with_cwd_or_env_is_kept(self):
        self.world.codex_cwd='/somewhere';self.setup(['photocraft'])
        r=self.remove(['photocraft']);rows={x['host']:x for x in r['apps'][0]['registrations']}
        self.assertEqual(rows['codex']['action'],'kept');self.assertIn('cwd or env',rows['codex']['reason'])

    def test_missing_pin_keeps_registration_and_binary(self):
        self.setup(['photocraft']);lock=load_json(self.lock);del lock['apps']['photocraft'];self.lock.write_bytes(encoded(lock));self.world.calls.clear()
        r=self.remove(['photocraft']);entry=r['apps'][0]
        self.assertEqual([x['action'] for x in entry['registrations']],['kept','kept']);self.assertIn('no pin',entry['registrations'][0]['reason'])
        self.assertEqual(entry['binary']['action'],'kept');self.assertEqual(self.mcp_mutations(),[]);self.assertTrue(self.installed('photocraft').exists())

    def test_missing_host_cli_is_read_from_its_user_scope_file_not_guessed(self):
        self.setup(['photocraft']);self.world.available={'codex'}
        # claude is off PATH but ~/.claude.json still launches the binary: deleting it would leave claude a dangling server.
        r=self.remove(['photocraft']);entry=r['apps'][0];rows={x['host']:x for x in entry['registrations']}
        self.assertEqual(rows['codex']['action'],'unregister');self.assertEqual(rows['claude']['action'],'kept');self.assertIn('still registers photocraft',rows['claude']['reason'])
        self.assertEqual(r['status'],'attention');self.assertEqual(entry['binary']['action'],'kept');self.assertEqual(entry['pin']['action'],'kept')
        self.assertTrue(self.installed('photocraft').exists());self.assertIn('photocraft',load_json(self.home/'.claude.json')['mcpServers'])
        self.world.available={'codex','claude'};r=self.remove(['photocraft'])
        self.assertEqual(r['status'],'ok',r);self.assertFalse(self.installed('photocraft').exists());self.assertEqual(self.world.hosts['claude'],{})
        # A host whose user-scope file has no entry is reported as such and blocks nothing.
        self.world.available={'codex'};self.setup(['wordcraft']);r=self.remove(['wordcraft']);rows={x['host']:x for x in r['apps'][0]['registrations']}
        self.assertEqual(rows['claude']['action'],'none');self.assertIn('no entry',rows['claude']['reason']);self.assertEqual(r['status'],'ok');self.assertFalse(self.installed('wordcraft').exists())
        # Named explicitly but absent from PATH: never reported as cleanly removed.
        self.setup(['vectorcraft'],hosts=['codex']);r=self.remove(['vectorcraft'],hosts=['claude']);rows={x['host']:x for x in r['apps'][0]['registrations']}
        self.assertEqual(r['status'],'attention');self.assertEqual(rows['claude']['action'],'kept');self.assertIn('could not be inspected',rows['claude']['reason'])
        self.assertEqual(rows['codex']['action'],'kept');self.assertTrue(self.installed('vectorcraft').exists())

    def test_host_limited_removal_keeps_the_binary_another_host_launches(self):
        self.setup(['photocraft'])
        r=self.remove(['photocraft'],hosts=['claude']);entry=r['apps'][0];rows={x['host']:x for x in entry['registrations']}
        self.assertEqual(rows['claude']['action'],'unregister');self.assertEqual(rows['codex']['action'],'kept');self.assertIn('--host codex',rows['codex']['reason'])
        self.assertEqual(r['status'],'attention');self.assertEqual(entry['binary']['action'],'kept');self.assertEqual(entry['pin']['action'],'kept');self.assertIsNone(entry['evidence'])
        self.assertTrue(self.installed('photocraft').exists());self.assertIn('photocraft',self.world.hosts['codex']);self.assertIn('photocraft',load_json(self.lock)['apps'])
        r=self.remove(['photocraft'],hosts=['codex']);entry=r['apps'][0];rows={x['host']:x for x in entry['registrations']}
        self.assertEqual(r['status'],'ok',r);self.assertEqual(rows['codex']['action'],'unregister');self.assertEqual(rows['claude']['action'],'none')
        self.assertEqual(entry['binary']['action'],'delete');self.assertEqual(entry['pin']['action'],'drop');self.assertEqual(self.world.hosts,{'codex':{},'claude':{}})

    def test_failed_unregistration_is_reported_and_the_rest_continues(self):
        self.setup(['photocraft']);self.setup(['vectorcraft']);self.world.fail_remove={'claude'}
        r=self.remove(['photocraft','vectorcraft']);self.assertEqual(r['status'],'attention')
        for entry in r['apps']:
            rows={x['host']:x for x in entry['registrations']}
            self.assertEqual(rows['codex']['action'],'unregister');self.assertEqual(rows['claude']['action'],'kept');self.assertIn('removal failed',rows['claude']['reason'])
            self.assertEqual(entry['binary']['action'],'kept');self.assertEqual(entry['pin']['action'],'kept');self.assertTrue(self.installed(entry['app']).exists())
        self.world.fail_remove=set();r=self.remove(['photocraft','vectorcraft'])
        self.assertEqual(r['status'],'ok',r);self.assertEqual(load_json(self.lock)['apps'],{});self.assertEqual(self.world.hosts,{'codex':{},'claude':{}})

    def test_pin_outlives_a_registration_that_could_not_be_inspected(self):
        self.setup(['photocraft']);self.installed('photocraft').unlink()
        def flaky(argv):
            if Path(argv[0]).name=='claude' and argv[2]=='get': return (2,'','claude: config is being written')
            return self.world.run(argv)
        r=self.remove(['photocraft'],run=flaky);entry=r['apps'][0];rows={x['host']:x for x in entry['registrations']}
        self.assertEqual(r['status'],'attention');self.assertEqual(rows['claude']['action'],'kept');self.assertEqual(entry['pin']['action'],'kept')
        self.assertIn('photocraft',load_json(self.lock)['apps'])  # without the pin, the next run could never prove the claude entry is Storytold's
        r=self.remove(['photocraft']);self.assertEqual(r['status'],'ok',r);self.assertEqual(r['apps'][0]['pin']['action'],'drop');self.assertEqual(self.world.hosts['claude'],{})

    def test_removal_is_idempotent(self):
        self.setup(['photocraft']);first=self.remove(['photocraft']);self.assertEqual(first['status'],'ok')
        second=self.remove(['photocraft']);self.assertEqual(second['status'],'ok')
        self.assertEqual([x['action'] for x in second['apps'][0]['registrations']],['none','none']);self.assertEqual(second['apps'][0]['binary']['action'],'none');self.assertIsNone(second['apps'][0]['pin'])

    def test_dangling_registration_after_a_deleted_binary_is_still_removed(self):
        self.setup(['photocraft']);self.installed('photocraft').unlink()  # binary gone, pin and registration remain
        r=self.remove(['photocraft']);entry=r['apps'][0];self.assertEqual(r['status'],'ok')
        self.assertEqual([x['action'] for x in entry['registrations']],['unregister','unregister']);self.assertEqual(entry['pin']['action'],'drop');self.assertEqual(self.world.hosts,{'codex':{},'claude':{}})

class OperatorIntentTests(SetupCase):
    """A run does what the operator asked, refuses what it cannot do, and its preview says the same."""
    def test_a_second_changing_run_is_refused_while_one_holds_the_run_lock(self):
        self.setup(['photocraft']);before=self.snapshot_state();self.world.calls.clear()
        with s.single_run(self.paths['state_dir']):
            with self.assertRaisesRegex(StorytoldError,'another setup run'): self.setup(['vectorcraft'])
            with self.assertRaisesRegex(StorytoldError,'another setup run'): self.remove(['photocraft'])
            self.assertTrue(self.setup(['vectorcraft'],dry_run=True)['dry_run']);self.assertEqual(self.remove(['photocraft'],dry_run=True)['status'],'ok')  # previews take no lock
        self.assertEqual(self.snapshot_state(),before);self.assertEqual(self.mcp_mutations(),[]);self.assertFalse(self.installed('vectorcraft').exists())
        self.assertEqual(self.setup(['vectorcraft'])['status'],'passed')

    def test_the_run_lock_is_released_when_its_holder_is_killed(self):
        state=self.paths['state_dir'];state.mkdir(parents=True,mode=0o700)
        code='import sys,time\nfrom pathlib import Path\nfrom storytold_tools import setup as s\nwith s.single_run(Path(sys.argv[1])):\n    print("held",flush=True);time.sleep(60)\n'
        child=subprocess.Popen([sys.executable,'-c',code,str(state)],cwd=ROOT,stdout=subprocess.PIPE,text=True)
        watchdog=threading.Timer(60,child.kill);watchdog.start()  # a child that never starts must not hang the suite
        try:
            self.assertEqual(child.stdout.readline().strip(),'held')
            with self.assertRaisesRegex(StorytoldError,'another setup run'):
                with s.single_run(state): pass
            # A holder in another process blocks the real commands too, before they change anything.
            with self.assertRaisesRegex(StorytoldError,'another setup run'): self.setup(['photocraft'])
            with self.assertRaisesRegex(StorytoldError,'another setup run'): self.remove(['photocraft'])
            self.assertFalse(self.installed('photocraft').exists());self.assertEqual(self.mcp_mutations(),[])
        finally:
            watchdog.cancel();child.kill();child.wait();child.stdout.close()
        deadline=time.monotonic()+10  # POSIX releases at once; Windows may take a moment after the kill
        while True:
            try:
                with s.single_run(state): break  # no cleanup ran in the killed holder; the OS released the lock
            except StorytoldError:
                if time.monotonic()>deadline: raise
                time.sleep(0.1)

    @unittest.skipIf(os.name=='nt','the real msvcrt branch runs on Windows CI')
    def test_the_windows_lock_branch_locks_refuses_and_always_unlocks(self):
        import fcntl
        from types import SimpleNamespace
        state=self.paths['state_dir'];state.mkdir(parents=True,mode=0o700);calls=[]
        def locking(fd,mode,n):
            calls.append(mode)
            if mode==fake.LK_UNLCK: fcntl.flock(fd,fcntl.LOCK_UN);return
            try: fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except OSError as exc: raise OSError(errno.EACCES,'Permission denied') from exc  # what msvcrt raises when held
        fake=SimpleNamespace(LK_NBLCK=2,LK_UNLCK=0,locking=locking)
        nt=SimpleNamespace(**{k:getattr(os,k) for k in ('open','close','lseek','fstat','O_RDWR','O_CREAT','SEEK_SET')},name='nt')
        with mock.patch.object(s,'os',nt),mock.patch.dict(sys.modules,{'msvcrt':fake}):
            with s.single_run(state):
                with self.assertRaisesRegex(StorytoldError,'another setup run'):
                    with s.single_run(state): pass
            with s.single_run(state): pass
        self.assertEqual(calls,[2,2,0,2,0])

    @unittest.skipIf(os.name=='nt','flock is POSIX')
    def test_a_lock_failure_that_is_not_contention_is_named_as_such(self):
        state=self.paths['state_dir'];state.mkdir(parents=True,mode=0o700)
        with mock.patch('fcntl.flock',side_effect=OSError(errno.ENOLCK,'No locks available')):
            with self.assertRaisesRegex(StorytoldError,'could not lock .*file locks'):
                with s.single_run(state): pass
        (state/s.RUN_LOCK).unlink();(state/s.RUN_LOCK).mkdir()
        with self.assertRaises((StorytoldError,OSError)):
            with s.single_run(state): pass  # a directory where the lock file belongs is refused, not locked

    def test_an_explicitly_named_host_that_is_missing_fails_the_run(self):
        self.world.available={'claude'}
        r=self.setup(['photocraft'],hosts=['codex']);self.assertEqual(r['status'],'failed');self.assertEqual(r['apps'][0]['status'],'installed_no_host_cli')
        self.assertIn('codex',r['warnings'][0]);self.assertEqual(self.world.hosts['claude'],{})
        r=self.setup(['photocraft'],hosts=['codex','claude']);self.assertEqual(r['status'],'failed');self.assertEqual(r['apps'][0]['status'],'registered')
        self.assertIn('photocraft',self.world.hosts['claude']);self.assertEqual(self.setup(['photocraft'])['status'],'passed')  # no --host: every CLI on PATH

    def test_an_unacknowledged_app_is_skipped_and_never_stops_the_batch(self):
        self.setup(['cadcraft'],acknowledge_unconfined=True);old=self.installed('cadcraft').read_bytes()
        self.world.releases['apps']['cadcraft']['commit']='0a1b2c3d'*5;self.world.set_archive('cadcraft',b'SYNTHETIC cadcraft v2')
        self.installed('filmcraft').write_bytes(b'not storytold')
        r=self.setup(['filmcraft','cadcraft','soundcraft']);rows={a['app']:a for a in r['apps']}
        self.assertEqual(rows['filmcraft']['status'],'needs_acknowledgement');self.assertIn('move it aside',rows['filmcraft']['error'])
        self.assertEqual(rows['cadcraft']['status'],'needs_acknowledgement');self.assertIn('--upgrade',rows['cadcraft']['error'])
        self.assertEqual(rows['soundcraft']['status'],'registered');self.assertEqual(r['status'],'failed')
        self.assertEqual(self.installed('cadcraft').read_bytes(),old);self.assertEqual(self.installed('filmcraft').read_bytes(),b'not storytold')

    def test_dry_run_predicts_what_the_real_run_does(self):
        self.setup(['photocraft']);self.installed('vectorcraft').write_bytes(b'not storytold');before=self.snapshot_state();self.world.calls.clear()
        r=self.setup(['photocraft','vectorcraft','wordcraft'],dry_run=True);rows={a['app']:a for a in r['apps']}
        self.assertEqual((rows['photocraft']['binary'],rows['photocraft']['download'],rows['photocraft']['predicted_status']),('keep',None,'registered'))
        self.assertEqual(rows['photocraft']['registrations'],{'codex':'already_registered','claude':'already_registered'})
        self.assertEqual((rows['vectorcraft']['binary'],rows['vectorcraft']['predicted_status']),('refuse','failed'));self.assertIn('move it aside',rows['vectorcraft']['reason'])
        self.assertEqual(rows['wordcraft']['predicted_status'],'not_reached');self.assertFalse(r['would_pass'])
        self.assertEqual(self.snapshot_state(),before);self.assertEqual(self.world.calls,[])
        real=self.setup(['photocraft','vectorcraft','wordcraft']);self.assertEqual([a['status'] for a in real['apps']],['registered','failed','not_reached'])
        # A moved pin needs --upgrade; a differing registration needs --replace.
        self.installed('vectorcraft').unlink();self.world.releases['apps']['photocraft']['commit']='0a1b2c3d'*5;self.world.set_archive('photocraft',b'SYNTHETIC v2')
        self.world.hosts['codex']['vectorcraft']={'command':'/elsewhere/vectorcraft-cli','args':['mcp']};self.world._sync_codex_toml()
        r=self.setup(['photocraft','vectorcraft'],dry_run=True);self.assertEqual(r['apps'][0]['binary'],'refuse');self.assertIn('--upgrade',r['apps'][0]['reason'])
        r=self.setup(['photocraft','vectorcraft'],dry_run=True,upgrade=True);rows={a['app']:a for a in r['apps']}
        self.assertEqual(rows['photocraft']['binary'],'upgrade');self.assertTrue(rows['photocraft']['download'].endswith('.zip'))
        self.assertEqual(rows['vectorcraft']['registrations'],{'codex':'refuse: registered differently; needs --replace','claude':'add'})
        self.assertEqual(rows['vectorcraft']['predicted_status'],'partially_registered');self.assertFalse(r['would_pass'])
        r=self.setup(['vectorcraft'],dry_run=True,replace=True);self.assertEqual(r['apps'][0]['registrations']['codex'],'replace');self.assertTrue(r['would_pass'])

    def test_a_work_root_setup_would_refuse_is_caught_before_anything_is_created(self):
        # The default ~/storytold may already hold something else, such as a clone of this repository: never adopted.
        (self.home/'storytold').mkdir()
        r=self.setup(['photocraft'],dry_run=True);self.assertFalse(r['would_pass']);self.assertIn('not a Storytold workspace',r['warnings'][0])
        self.assertIn('CRAFT_WORK_ROOT',r['warnings'][0])
        self.assertEqual(r['apps'][0]['predicted_status'],'not_reached')
        with self.assertRaisesRegex(StorytoldError,'not a Storytold workspace'): self.setup(['photocraft'])
        self.assertFalse(self.paths['state_dir'].exists());self.assertFalse(self.bin.exists());self.assertEqual(self.world.calls,[])

class RemovalReferenceTests(SetupCase):
    """The binary and its pin stay while anything in the hosts' files may still start it, and every failure keeps its report."""
    def rows(self,r,i=0): return {x['host']:x for x in r['apps'][i]['registrations']}

    def test_a_kept_registration_the_host_cannot_describe_keeps_binary_and_pin(self):
        self.setup(['photocraft']);self.world.claude_text_omits_command=True
        r=self.remove(['photocraft']);e=r['apps'][0]
        self.assertEqual(self.rows(r)['claude']['action'],'kept');self.assertEqual((e['binary']['action'],e['pin']['action']),('kept','kept'))
        self.assertTrue(self.installed('photocraft').exists())
        # A local-scope entry shadows the user-scope one Storytold wrote: `mcp get` shows another command, ~/.claude.json still starts the binary.
        self.world.claude_text_omits_command=False;self.world.claude_scope='Local config (private to you in this project)'
        self.world.hosts['claude']['photocraft']={'command':'/elsewhere/photocraft-cli','args':['mcp']}  # not synced: the file keeps Storytold's entry
        r=self.remove(['photocraft']);e=r['apps'][0]
        self.assertEqual(e['binary']['action'],'kept');self.assertTrue(self.installed('photocraft').exists());self.assertIn('photocraft',load_json(self.home/'.claude.json')['mcpServers'])

    def test_an_unregistration_the_user_scope_file_does_not_show_is_not_trusted(self):
        self.setup(['photocraft'])
        def silent(argv):
            if Path(argv[0]).name=='claude' and argv[2]=='remove': return (0,'','')  # exit 0, file unchanged
            return self.world.run(argv)
        r=self.remove(['photocraft'],run=silent);e=r['apps'][0]
        self.assertEqual(self.rows(r)['claude']['action'],'kept');self.assertIn('reported success',self.rows(r)['claude']['reason'])
        self.assertEqual((r['status'],e['binary']['action'],e['pin']['action']),('attention','kept','kept'))

    def test_another_name_an_alias_or_a_local_scope_entry_keeps_the_binary(self):
        self.setup(['photocraft']);binary=str(self.installed('photocraft'))
        self.world.hosts['claude']['photo-alias']={'command':binary,'args':['mcp']};self.world._sync_claude_json()
        r=self.remove(['photocraft']);e=r['apps'][0]
        self.assertEqual([x['action'] for x in e['registrations']],['unregister','unregister']);self.assertEqual(e['references'],["claude user-scope entry 'photo-alias'"])
        self.assertEqual((r['status'],e['binary']['action'],e['pin']['action']),('attention','kept','kept'));self.assertIn('photo-alias',e['binary']['reason'])
        self.world.hosts['claude'].pop('photo-alias');self.world._sync_claude_json();data=load_json(self.home/'.claude.json')
        data['projects']={'/Users/someone/private-project':{'mcpServers':{'photocraft':{'type':'stdio','command':binary,'args':[]}}}}
        (self.home/'.claude.json').write_bytes(encoded(data))
        r=self.remove(['photocraft']);e=r['apps'][0]
        self.assertEqual(e['references'],["claude local-scope entry 'photocraft'"]);self.assertNotIn('private-project',json.dumps(r));self.assertEqual(e['binary']['action'],'kept')
        del data['projects'];data['mcpServers']={};(self.home/'.claude.json').write_bytes(encoded(data))
        if os.name!='nt':
            link=self.home/'link-to-photocraft';link.symlink_to(binary)  # another spelling of the same file
            self.world.hosts['codex']['pc2']={'command':str(link),'args':[]};self.world._sync_codex_toml()
            r=self.remove(['photocraft']);self.assertEqual(r['apps'][0]['references'],["codex user-scope entry 'pc2'"]);self.assertTrue(self.installed('photocraft').exists())
            self.world.hosts['codex'].pop('pc2');self.world._sync_codex_toml()
        r=self.remove(['photocraft']);self.assertEqual(r['status'],'ok',r);self.assertFalse(self.installed('photocraft').exists())

    def test_settings_mcp_add_never_writes_make_an_entry_foreign(self):
        self.setup(['photocraft']);toml=self.home/'.codex/config.toml'
        toml.write_text(toml.read_text().replace('[mcp_servers.photocraft]\n','[mcp_servers.photocraft]\nstartup_timeout_sec = 30\n'))
        r=self.remove(['photocraft'],dry_run=True)
        self.assertEqual(self.rows(r)['codex']['action'],'kept');self.assertIn('settings beyond',self.rows(r)['codex']['reason']);self.assertEqual(r['apps'][0]['binary']['action'],'kept')
        # --replace would lose those settings on a failed add, so it refuses before touching anything; the preview says so too.
        self.world.hosts['codex']['photocraft']['command']='/elsewhere/photocraft-cli';self.world._sync_codex_toml()
        toml.write_text(toml.read_text().replace('[mcp_servers.photocraft]\n','[mcp_servers.photocraft]\nstartup_timeout_sec = 30\n'));self.world.calls.clear()
        self.assertTrue(self.setup(['photocraft'],dry_run=True,replace=True)['apps'][0]['registrations']['codex'].startswith('refuse'))
        r=self.setup(['photocraft'],replace=True);row=[x for x in r['apps'][0]['registrations'] if x['host']=='codex'][0]
        self.assertEqual(row['status'],'failed');self.assertIn('cannot restore',row['error']);self.assertFalse(any(c[2]=='remove' for c in self.mcp_mutations()))

    def test_host_file_contents_never_reach_a_report(self):
        from storytold_tools.doctor import registrations
        self.setup(['photocraft']);self.world.available={'codex'};claude=self.home/'.claude.json'
        claude.write_text('{"mcpServers": {}, "userID": "a", "userID": "b"}')
        r=self.remove(['photocraft']);text=json.dumps(r)
        self.assertIn('not valid JSON',self.rows(r)['claude']['reason']);self.assertNotIn('userID',text);self.assertTrue(self.installed('photocraft').exists())
        with self.assertRaisesRegex(StorytoldError,'not valid JSON') as caught: registrations(claude,'mcpServers')
        self.assertNotIn('userID',str(caught.exception))
        claude.write_text(json.dumps({'mcpServers':{'photocraft':{'command':{'token':'SECRET-TOKEN'}}}}))
        r=self.remove(['photocraft'],dry_run=True);self.assertNotIn('SECRET-TOKEN',json.dumps(r));self.assertIsNone(self.rows(r)['claude']['command'])
        self.world.available=set();(self.home/'.codex/config.toml').write_text('a = '+'['*5000)  # deep nesting: tomllib raises RecursionError
        r=self.remove(['photocraft'],dry_run=True);self.assertIn('not valid TOML',self.rows(r)['codex']['reason'])
        self.assertEqual(self.setup(['photocraft'],dry_run=True)['apps'][0]['registrations'],{})  # no host CLI on PATH, and no traceback

    def test_a_late_failure_is_reported_and_the_other_apps_still_run(self):
        self.setup(['photocraft']);self.setup(['vectorcraft']);(self.paths['evidence_dir']/'archive').write_text('a file where archive/ belongs')
        r=self.remove(['photocraft','vectorcraft']);self.assertEqual(r['status'],'attention');self.assertEqual([a['app'] for a in r['apps']],['photocraft','vectorcraft'])
        for e in r['apps']: self.assertEqual(e['evidence']['action'],'kept');self.assertEqual(e['binary']['action'],'delete');self.assertFalse(self.installed(e['app']).exists())
        (self.paths['evidence_dir']/'archive').unlink();self.setup(['photocraft']);self.setup(['vectorcraft']);original=s.remove_app
        def boom(app,*a,**k):
            if app=='photocraft': raise OSError('synthetic disk error')
            return original(app,*a,**k)
        with mock.patch.object(s,'remove_app',boom): r=self.remove(['photocraft','vectorcraft'])
        rows={a['app']:a for a in r['apps']};self.assertEqual(r['status'],'attention');self.assertIn('synthetic disk error',rows['photocraft']['error'])
        self.assertEqual(rows['vectorcraft']['binary']['action'],'delete');self.assertTrue(self.installed('photocraft').exists())

    def test_a_failed_delete_or_pin_rewrite_is_reported_and_retried_cleanly(self):
        self.setup(['photocraft']);target=self.installed('photocraft');unlink=Path.unlink
        def refuse(p,*a,**k):
            if p==target: raise PermissionError('synthetic: read-only volume')
            return unlink(p,*a,**k)
        with mock.patch.object(Path,'unlink',refuse): r=self.remove(['photocraft'])
        e=r['apps'][0];self.assertEqual((r['status'],e['binary']['action'],e['pin']['action']),('attention','kept','kept'));self.assertIsNone(e['evidence'])
        r=self.remove(['photocraft']);self.assertEqual(r['status'],'ok',r);self.assertFalse(target.exists())
        self.setup(['vectorcraft'])
        with mock.patch.object(s,'replace_file',side_effect=OSError('synthetic: disk full')): r=self.remove(['vectorcraft'])
        e=r['apps'][0];self.assertEqual((r['status'],e['binary']['action'],e['pin']['action']),('attention','delete','kept'));self.assertIn('vectorcraft',load_json(self.lock)['apps'])
        r=self.remove(['vectorcraft']);self.assertEqual((r['status'],r['apps'][0]['pin']['action']),('ok','drop'))

    def test_a_leftover_writing_marker_is_refused_before_anything_changes(self):
        self.setup(['photocraft']);marker=self.lock.with_name(self.lock.name+'.writing');marker.write_text('4242');before=self.snapshot_state();self.world.calls.clear()
        r=self.remove(['photocraft'],dry_run=True);self.assertEqual(r['status'],'attention');self.assertEqual(r['apps'][0]['pin']['action'],'kept')
        self.assertFalse(self.setup(['photocraft'],dry_run=True)['would_pass'])
        with self.assertRaisesRegex(StorytoldError,'left over'): self.remove(['photocraft'])
        with self.assertRaisesRegex(StorytoldError,'left over'): self.setup(['photocraft'])
        self.assertEqual(self.snapshot_state(),before);self.assertEqual(self.mcp_mutations(),[]);marker.unlink()
        self.assertEqual(self.remove(['photocraft'])['status'],'ok')

class PreviewAccuracyTests(SetupCase):
    """--dry-run predicts the failures a real run would meet at layout, registration, recovery and (on Linux/Windows) provenance."""
    def test_unreadable_files_unrestorable_replacements_and_layout_do_not_pass(self):
        self.setup(['photocraft']);claude=self.home/'.claude.json'
        claude.write_text('{not json');r=self.setup(['vectorcraft'],dry_run=True)
        self.assertTrue(r['apps'][0]['registrations']['claude'].startswith('unknown'));self.assertEqual(r['apps'][0]['predicted_status'],'registration_unknown');self.assertFalse(r['would_pass'])
        claude.unlink();self.world._sync_claude_json()
        self.world.codex_cwd='/custom';self.world.hosts['codex']['wordcraft']={'command':'/elsewhere/wordcraft-cli','args':['mcp']};self.world._sync_codex_toml()
        r=self.setup(['wordcraft'],dry_run=True,replace=True);self.assertIn('cwd',r['apps'][0]['registrations']['codex']);self.assertFalse(r['would_pass'])
        self.assertEqual(self.setup(['wordcraft'],replace=True)['apps'][0]['status'],'partially_registered')  # what the preview said
        self.world.codex_cwd=None;self.world._sync_codex_toml()
        if os.name!='nt':
            self.bin.chmod(0o775);r=self.setup(['photocraft'],dry_run=True);self.assertFalse(r['would_pass']);self.assertTrue(any('writable by group' in w for w in r['warnings']))
            before=self.snapshot_state()
            with self.assertRaisesRegex(StorytoldError,'writable by group'): self.setup(['photocraft'])
            self.assertEqual(self.snapshot_state(),before);self.bin.chmod(0o755)
            self.paths['evidence_dir'].chmod(0o755);self.assertFalse(self.setup(['photocraft'],dry_run=True)['would_pass']);self.paths['evidence_dir'].chmod(0o700)
        self.assertTrue(self.setup(['photocraft'],dry_run=True)['would_pass'])

    def test_recovery_markers_are_predicted_without_being_touched(self):
        self.setup(['photocraft']);old_pin=load_json(self.lock)['apps']['photocraft']
        marker=mark(self,'photocraft',digest(b'candidate never seen'),old_pin);self.installed('photocraft').write_bytes(b'SOMETHING ELSE');before=self.snapshot_state()
        r=self.setup(['photocraft','wordcraft'],dry_run=True,upgrade=True)
        self.assertEqual([a['predicted_status'] for a in r['apps']],['failed','not_reached']);self.assertEqual(r['apps'][0]['recovery'],'ambiguous');self.assertFalse(r['would_pass'])
        self.assertEqual(self.snapshot_state(),before);self.assertTrue(marker.is_file())
        self.assertEqual([a['status'] for a in self.setup(['photocraft','wordcraft'],upgrade=True)['apps']],['failed','not_reached'])

class LinuxPreviewTests(SetupCase):
    system='Linux';machine='x86_64'
    def test_dry_run_predicts_the_provenance_gate(self):
        r=self.setup(['photocraft'],dry_run=True);a=r['apps'][0]  # nothing signed in the fake world yet
        self.assertEqual(a['predicted_status'],'failed');self.assertIn('--trust-upstream-sums',a['reason']);self.assertFalse(r['would_pass'])
        self.assertEqual(self.setup(['photocraft'])['apps'][0]['status'],'failed')  # what the preview said
        self.assertTrue(self.setup(['photocraft'],dry_run=True,trust_upstream_sums=True)['would_pass'])
        self.world.sign('photocraft');self.assertTrue(self.setup(['photocraft'],dry_run=True)['would_pass'])
        self.world.cosign_ok=None;r=self.setup(['photocraft'],dry_run=True);self.assertIn('cosign is not on PATH',r['apps'][0]['reason'])

class ReplacementTests(SetupCase):
    def stale_codex(self,args=('mcp',)):
        self.world.hosts['codex']['photocraft']={'command':'/elsewhere/photocraft-cli','args':list(args)};self.world._sync_codex_toml()
    def codex_row(self,r): return [x for x in r['apps'][0]['registrations'] if x['host']=='codex'][0]
    def codex_adds(self): return [c for c in self.mcp_mutations() if c[2]=='add' and Path(c[0]).name=='codex']

    def test_successful_replacement(self):
        self.stale_codex();r=self.setup(['photocraft'],replace=True);self.assertEqual(self.codex_row(r)['status'],'registered')
        self.assertEqual(self.world.hosts['codex']['photocraft']['command'],str(self.installed('photocraft')))

    def test_failure_while_removing_keeps_the_original(self):
        self.stale_codex(('mcp','--flag','/path with spaces/x'));self.world.fail_remove={'codex'}
        r=self.setup(['photocraft'],replace=True);row=self.codex_row(r)
        self.assertEqual(row['status'],'failed');self.assertIn('removal failed',row['error']);self.assertEqual(self.world.hosts['codex']['photocraft']['args'],['mcp','--flag','/path with spaces/x'])
        self.assertEqual(self.codex_adds(),[])

    def test_failure_while_adding_restores_the_original_and_verifies_it(self):
        original=('mcp','--flag','/path with spaces/x','--two');self.stale_codex(original);self.world.fail_add_once={'codex'};self.world.calls.clear()
        r=self.setup(['photocraft'],replace=True);row=self.codex_row(r)
        self.assertEqual(row['status'],'failed');self.assertIn('was restored and verified',row['error']);self.assertNotIn('registration_lost',row)
        self.assertEqual(self.world.hosts['codex']['photocraft'],{'command':'/elsewhere/photocraft-cli','args':list(original)})
        last=self.codex_adds()[-1];self.assertEqual(last[last.index('--')+1:],['/elsewhere/photocraft-cli',*original])  # argv restored verbatim, spaces intact

    def test_failed_restoration_is_reported_with_the_manual_command(self):
        self.stale_codex(('mcp','--flag','/path with spaces/x'));self.world.fail_add={'codex'}
        r=self.setup(['photocraft'],replace=True);row=self.codex_row(r)
        self.assertEqual(row['status'],'failed');self.assertTrue(row.get('registration_lost'));self.assertIn('Re-add it by hand',row['error'])
        self.assertIn('codex mcp add photocraft -- /elsewhere/photocraft-cli mcp --flag '
                      +('"/path with spaces/x"' if os.name=='nt' else "'/path with spaces/x'"),row['error']);self.assertNotIn('photocraft',self.world.hosts['codex'])
        self.assertEqual(r['status'],'failed');self.assertEqual(r['apps'][0]['status'],'partially_registered')

    def test_scope_mismatch_and_unrestorable_entries_refuse_before_removal(self):
        self.world.hosts['claude']['photocraft']={'command':'/elsewhere/photocraft-cli','args':['mcp']};self.world._sync_claude_json();self.world.claude_scope='Local config'
        r=self.setup(['photocraft'],replace=True);row=[x for x in r['apps'][0]['registrations'] if x['host']=='claude'][0]
        self.assertEqual(row['status'],'failed');self.assertIn('not user scope',row['error']);self.assertIn('photocraft',self.world.hosts['claude'])
        self.world.claude_scope='User config (available in all your projects)';self.world.claude_json=False;(self.home/'.claude.json').unlink()  # text only: args cannot be recovered
        r=self.setup(['photocraft'],replace=True);row=[x for x in r['apps'][0]['registrations'] if x['host']=='claude'][0]
        self.assertEqual(row['status'],'failed');self.assertIn('cannot be recovered',row['error']);self.assertIn('photocraft',self.world.hosts['claude'])
        self.world.claude_json=True;self.world.codex_cwd='/custom';self.stale_codex()
        r=self.setup(['photocraft'],replace=True);self.assertIn('cannot restore',self.codex_row(r)['error']);self.assertIn('photocraft',self.world.hosts['codex'])
        self.assertFalse(any(c[2]=='remove' for c in self.mcp_mutations()))

    def test_normal_registration_stays_idempotent(self):
        self.setup(['photocraft']);self.world.calls.clear();r=self.setup(['photocraft'],replace=True)
        self.assertEqual({x['status'] for x in r['apps'][0]['registrations']},{'already_registered'});self.assertEqual(self.mcp_mutations(),[])

class EvidenceIdentityTests(SetupCase):
    def active_preflight(self,app='photocraft'):
        return preflight(self.bin,self.paths['work_root'],self.paths['output_root'],self.lock,[app],self.world.catalog,False)

    def test_candidate_and_active_evidence_describe_their_own_launch(self):
        r=self.setup(['photocraft']);entry=r['apps'][0]
        cand=load_json(self.paths['evidence_dir']/'photocraft-candidate.json');active=load_json(self.paths['evidence_dir']/'photocraft.json')
        self.assertEqual(cand['probed_bin_dir'],str(self.paths['state_dir']/'staging/photocraft/bin'));self.assertEqual(active['probed_bin_dir'],str(self.bin))
        self.assertEqual(entry['candidate_probe']['status'],'discovery_and_call_passed');self.assertEqual(entry['probe']['status'],'discovery_and_call_passed')
        self.assertEqual(entry['probe']['evidence'],str(self.paths['evidence_dir']/'photocraft.json'))

    def test_failed_active_probe_after_promotion_is_reported_and_not_registered(self):
        self.world.probe_fail_bin_dirs={str(self.bin)}
        r=self.setup(['photocraft']);entry=r['apps'][0]
        self.assertEqual(r['status'],'failed');self.assertEqual(entry['status'],'promoted_unverified');self.assertNotIn('registrations',entry)
        self.assertTrue(s.managed_binary(self.paths,self.world.catalog,'photocraft')['owned']);self.assertEqual(self.world.hosts,{'codex':{},'claude':{}})
        self.assertEqual(load_json(self.paths['evidence_dir']/'photocraft.json')['status'],'failed');self.assertEqual(entry['candidate_probe']['status'],'discovery_and_call_passed')
        self.world.probe_fail_bin_dirs=set();r=self.setup(['photocraft']);self.assertEqual(r['status'],'passed');self.assertEqual(r['apps'][0]['status'],'registered')

    def test_archived_evidence_is_never_overwritten(self):
        evidence_dir=self.paths['evidence_dir'];evidence_dir.mkdir(parents=True);fixed=datetime(2026,10,12,19,19,36,tzinfo=timezone.utc)
        with mock.patch.object(s,'datetime',mock.Mock(now=lambda tz=None: fixed)):  # several runs inside one timestamp
            for i in range(3):
                (evidence_dir/'photocraft.json').write_bytes(encoded({'run':i}));s.archive_evidence(evidence_dir,'photocraft')
        archived=sorted((evidence_dir/'archive').iterdir())
        self.assertEqual([p.name for p in archived],['photocraft-20261012T191936.000000Z-1.json','photocraft-20261012T191936.000000Z-2.json','photocraft-20261012T191936.000000Z.json'])
        self.assertEqual(sorted(load_json(p)['run'] for p in archived),[0,1,2]);self.assertFalse((evidence_dir/'photocraft.json').exists())
        s.archive_evidence(evidence_dir,'photocraft');self.assertEqual(len(list((evidence_dir/'archive').iterdir())),3)  # nothing to archive: no-op

    def test_skip_probe_leaves_no_evidence_and_configure_refuses(self):
        self.setup(['photocraft'],skip_probe=True);self.assertFalse((self.paths['evidence_dir']/'photocraft.json').exists())
        with self.assertRaises((StorytoldError,OSError)): generate(self.active_preflight(),self.paths['evidence_dir'],'claude')

    def test_configure_accepts_only_evidence_for_the_active_launch(self):
        self.setup(['photocraft'],skip_probe=True);pf=self.active_preflight();evidence=self.paths['evidence_dir']/'photocraft.json'
        active=asyncio.run(successful_report(pf['launches'][0]));evidence.write_bytes(encoded(active))
        out=json.loads(generate(pf,self.paths['evidence_dir'],'claude'));self.assertEqual(out['mcpServers']['photocraft']['command'],str(self.installed('photocraft')))
        # the same report made for the staged path is refused: its fingerprint names another launch
        staging=self.paths['state_dir']/'staging/photocraft';(staging/'bin').mkdir(parents=True);exe=self.installed('photocraft').name
        (staging/'bin'/exe).write_bytes(self.installed('photocraft').read_bytes());(staging/'bin'/exe).chmod(0o755);(staging/'lock.json').write_bytes(self.lock.read_bytes())
        staged=preflight(staging/'bin',self.paths['work_root'],self.paths['output_root'],staging/'lock.json',['photocraft'],self.world.catalog,False)['launches'][0]
        self.assertNotEqual(staged['fingerprint'],pf['launches'][0]['fingerprint'])
        evidence.write_bytes(encoded(asyncio.run(successful_report(staged))))
        with self.assertRaises(StorytoldError) as cm: generate(pf,self.paths['evidence_dir'],'claude')
        self.assertIn('launch_fingerprint',str(cm.exception))
        stale=dict(active);stale['binary_sha256']='0'*64;evidence.write_bytes(encoded(stale))  # evidence from a previous binary
        with self.assertRaises(StorytoldError) as cm: generate(pf,self.paths['evidence_dir'],'claude')
        self.assertIn('binary_sha256',str(cm.exception))

class StrictProvenanceTests(unittest.TestCase):
    def test_require_complete_bundles(self):
        releases=load_releases();name=releases['apps']['cadcraft']['assets']['macos']['name']
        full={'bundles':{a['name']:{} for row in releases['apps'].values() for a in row['assets'].values()}}
        self.assertEqual(len(require_complete_bundles(full,releases)),3*len(APP_IDS))
        partial={'bundles':{k:v for k,v in full['bundles'].items() if k!=name}}
        with self.assertRaises(StorytoldError) as cm: require_complete_bundles(partial,releases)
        self.assertIn(name,str(cm.exception))
    def test_release_workflow_verifies_strictly_after_the_bundle_check(self):
        text=(ROOT/'.github/workflows/releases.yml').read_text();verify=text[text.index('verify:'):text.index('merge:')]
        self.assertNotIn('--trust-upstream-sums',verify);self.assertLess(verify.index('scripts/check_bundles.py'),verify.index('storytold.py setup'))
        self.assertIn('sigstore/cosign-installer@',verify);self.assertLess(text.index('scripts/sign_releases.py'),text.index('verify:'))
        self.assertTrue(re.search(r'needs:\s*\[?refresh',verify));self.assertIn('scripts/build.py check',verify)
    def test_release_workflow_keeps_the_write_token_away_from_code(self):
        text=(ROOT/'.github/workflows/releases.yml').read_text()
        refresh=text[text.index('\n  refresh:'):text.index('\n  publish:')];publish=text[text.index('\n  publish:'):text.index('\n  verify:')]
        self.assertNotIn('contents: write',refresh);self.assertNotIn('pull-requests: write',refresh);self.assertIn('id-token: write',refresh)
        self.assertIn('contents: write',publish);self.assertNotIn('python',publish);self.assertNotIn('id-token',publish)
        self.assertNotIn('x-access-token',text);self.assertIn('gh auth setup-git',publish)


class BugHuntRegressionTests(SetupCase):
    """One case per runtime defect the 2026-12-14 review reproduced (docs/verification.md lists them)."""

    def test_remove_with_another_bin_dir_keeps_the_pin_of_the_real_install(self):
        self.assertEqual(self.setup(['photocraft'])['status'],'passed');real=self.installed('photocraft')
        a=self.remove(['photocraft'],bin_dir=str(self.home/'other-bin'))['apps'][0]
        self.assertEqual(a['status'],'attention');self.assertEqual(a['pin']['action'],'kept');self.assertIn(str(real),a['elsewhere'])
        self.assertIn('photocraft',load_json(self.lock)['apps']);self.assertTrue(real.is_file())
        a=self.remove(['photocraft'])['apps'][0]
        self.assertEqual(a['binary']['action'],'delete');self.assertFalse(real.exists())

    def upgrade_with_failing_active_probe(self):
        self.assertEqual(self.setup(['photocraft'])['status'],'passed');before=self.installed('photocraft').read_bytes()
        pin=load_json(self.lock)['apps']['photocraft']
        self.world.set_archive('photocraft',b'SYNTHETIC photocraft v2');self.world.releases['apps']['photocraft']['commit']='b2c3d4e5'*5
        self.world.probe_fail_bin_dirs={str(self.bin)}
        return before,pin,self.setup(['photocraft'],upgrade=True)['apps'][0]

    def test_upgrade_that_fails_the_active_probe_is_rolled_back(self):
        before,pin,entry=self.upgrade_with_failing_active_probe()
        self.assertEqual(entry['status'],'rolled_back');self.assertNotIn('registrations',entry)
        # The registrations that launch the active path start exactly the bytes and pin they did before.
        self.assertEqual(self.installed('photocraft').read_bytes(),before);self.assertEqual(load_json(self.lock)['apps']['photocraft'],pin)
        self.assertTrue(s.managed_binary(self.paths,self.world.catalog,'photocraft')['owned'])
        self.assertEqual({h:v['photocraft']['command'] for h,v in self.world.hosts.items()},{h:str(self.installed('photocraft')) for h in ('codex','claude')})
        self.assertFalse(s.staging_dir(self.paths,'photocraft').exists());self.assertEqual(s.recovery_state(self.paths,self.world.catalog,'photocraft')['state'],'none')

    def test_unchanged_binary_that_fails_the_active_probe_is_not_called_promoted(self):
        self.assertEqual(self.setup(['photocraft'])['status'],'passed');self.world.probe_fail_bin_dirs={str(self.bin)}
        entry=self.setup(['photocraft'])['apps'][0]
        self.assertEqual(entry['status'],'installed_unverified');self.assertIn('existing registrations are unchanged',entry['next'])

    def test_case_and_unicode_spellings_of_one_folder_count_as_one(self):
        from storytold_tools.common import within
        self.assertTrue(within('/x/Work/outputs/bin','/x/work'));self.assertTrue(within('/x/CAFE\u0301/a','/x/caf\u00e9'))
        self.assertFalse(within('/x/workshop','/x/work'))
        from storytold_tools.workspace import init_workspace
        work=self.home/'Work';init_workspace(work)
        with self.assertRaisesRegex(StorytoldError,'must stay outside the native workspace'):
            self.setup(['photocraft'],work_root=str(work),bin_dir=str(self.home/'work/outputs/bin'),lock=str(self.home/'WORK/outputs/pins.lock.json'))
        self.assertEqual([c for c in self.world.calls if c[0]=='fetch'],[])

    def test_layout_refusals_come_before_any_download(self):
        cases=[(dict(lock=str(self.home/'not-yet/installations.lock.json')),'folder of the installation lock'),
               (dict(bin_dir=str(self.home/'craft'),work_root=str(self.home/'craft/work')),'must not be inside the binary directory')]
        for options,message in cases:
            with self.subTest(message):
                self.world.calls.clear()
                with self.assertRaisesRegex(StorytoldError,message): self.setup(['photocraft'],**options)
                self.assertEqual([c for c in self.world.calls if c[0]=='fetch'],[])
        # The preview predicts the same stop instead of a passing run.
        preview=self.setup(['photocraft'],dry_run=True,lock=str(self.home/'not-yet/installations.lock.json'))
        self.assertTrue(any('folder of the installation lock' in w for w in preview['warnings']),preview.get('warnings'))
        self.assertFalse(preview['would_pass'])

    def test_a_dropped_download_is_a_report_row_not_a_traceback(self):
        import http.client
        def fetch(url,dest,limit): raise http.client.IncompleteRead(b'x',10)
        r=self.setup(['photocraft','vectorcraft'],fetch=fetch)
        self.assertEqual([(a['app'],a['status']) for a in r['apps']],[('photocraft','failed'),('vectorcraft','not_reached')])
        from storytold_tools import cli
        with mock.patch.object(cli,'run_setup',side_effect=http.client.IncompleteRead(b'x',10)), \
             mock.patch.dict(os.environ,{'STORYTOLD_STATE_DIR':str(self.home/'state')}), mock.patch('sys.stderr'):
            self.assertEqual(cli.main(['setup','--app','photocraft']),1)

    def test_staging_left_after_promotion_does_not_fail_the_app(self):
        real=s.clear_staging;calls=[]
        def clear(paths,app,log):
            calls.append(app)
            if len(calls)==2: raise PermissionError(13,'Permission denied','f')
            return real(paths,app,log)
        with mock.patch.object(s,'clear_staging',clear): r=self.setup(['photocraft','soundcraft'],acknowledge_unconfined=True)
        self.assertEqual([(a['app'],a['status']) for a in r['apps']],[('photocraft','registered'),('soundcraft','registered')])

    def test_replace_never_removes_what_cmd_exe_could_not_add_back(self):
        self.world.hosts['codex']['photocraft']={'command':'C:\\tools\\photocraft-cli.exe','args':['mcp']};self.world._sync_codex_toml()
        shim='C:\\Users\\Jo!\\AppData\\Roaming\\npm\\codex.cmd';which=lambda name:shim if name=='codex' else self.world.which(name)
        rows=s.register('photocraft',{'command':str(self.installed('photocraft')),'args':['mcp']},['codex'],self.world.run,True,
                        self.world.logs.append,which,self.env,self.home)
        self.assertEqual(rows[0]['status'],'failed');self.assertIn('nothing was removed',rows[0]['error'])
        self.assertEqual(self.mcp_mutations(),[]);self.assertIn('photocraft',self.world.hosts['codex'])
        with self.assertRaisesRegex(StorytoldError,'nothing was removed'): s.host_remove('codex','photocraft',self.world.run,which)

    def test_manual_command_pastes_as_the_same_arguments(self):
        import shlex
        command="/home/o'brien/my $HOME dir;x/J\u00f6rg/photocraft-cli"
        line=s.manual_add_command('codex','photocraft',command,['mcp','--flag','a b'],windows=False)
        self.assertEqual(shlex.split(line),['codex','mcp','add','photocraft','--',command,'mcp','--flag','a b'])
        line=s.manual_add_command('claude','photocraft','C:\\Users\\John Doe\\bin\\photocraft-cli.exe',['mcp'],windows=True)
        self.assertEqual(line,'claude mcp add --scope user photocraft -- "C:\\Users\\John Doe\\bin\\photocraft-cli.exe" mcp')

    def test_host_cli_output_is_read_as_utf8_whatever_the_locale(self):
        code,out,err=s.default_runner([sys.executable,'-c',"import sys;sys.stdout.buffer.write('J\u00f6rg '.encode()+bytes([255]))"])
        self.assertEqual(code,0);self.assertTrue(out.startswith('J\u00f6rg '),out);self.assertIn('\ufffd',out)

    @unittest.skipUnless(sys.platform=='darwin','macOS access control lists')
    def test_a_writable_acl_on_the_bin_dir_is_refused(self):
        self.bin.mkdir(parents=True,mode=0o755)
        if subprocess.run(['/bin/chmod','+a','everyone allow add_file,delete_child',str(self.bin)],capture_output=True).returncode:
            self.skipTest('chmod +a unavailable')
        self.assertTrue(any('access control list' in p for p in s.layout_problems(self.paths)))
        with self.assertRaisesRegex(StorytoldError,'access control list'): self.setup(['photocraft'])
