from pathlib import Path
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import unittest
import zipfile
from storytold_tools.build import (DSH_COMPATIBILITY,DSH_TAR_TIME,source_map,render,build,package,clean,disposable,
                                   allowlist,ensure_owned)
from storytold_tools.common import ROOT,StorytoldError
from tests.support import WorkspaceCase

class BuildTests(WorkspaceCase):
    def setUp(self):
        super().setUp();self.repo=self.base/'repository with spaces';self.repo.mkdir()
        for name,data in source_map().items():
            p=self.repo/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
    def test_shared_manifest_identity_and_skill(self):
        target=build(self.repo)
        project=json.loads((self.repo/'packaging/project.json').read_text())
        for name in ('plugin.json','.plugin/plugin.json','.claude-plugin/plugin.json','.cursor-plugin/plugin.json',
                     '.antigravity-plugin/plugin.json','package.json'):
            manifest=json.loads((target/name).read_text())
            self.assertEqual((manifest['name'],manifest['license']),('storytold','MIT'))
            self.assertEqual((manifest['version'],manifest['description']),(project['version'],project['description']))
            self.assertFalse({'mcpServers','mcp','hooks','agents','commands','rules','scripts'}&set(manifest))
        # One portable manifest at both locations, so the copy Copilot CLI reads cannot drift.
        self.assertEqual((target/'.plugin/plugin.json').read_bytes(),(target/'plugin.json').read_bytes())
        cursor=json.loads((target/'.cursor-plugin/plugin.json').read_text())
        self.assertEqual((cursor['skills'],cursor['logo']),('./skills/','./assets/logo.png'))
        self.assertFalse({'rules','agents','commands'}&set(cursor))
        self.assertTrue((target/'LICENSE').read_text().startswith('MIT License'))
        # Root plugin.json carries the OpenAI extension; the legacy overlay is not shipped.
        self.assertFalse((target/'.codex-plugin').exists())
        interface=json.loads((target/'plugin.json').read_text())['extensions']['com.openai']['interface']
        self.assertEqual((interface['displayName'],interface['developerName']),('Storytold','devsolux'))
        self.assertEqual((interface['composerIcon'],interface['logo']),('./assets/icon.png','./assets/logo.png'))
        self.assertEqual(json.loads((target/'.claude-plugin/plugin.json').read_text())['icon'],'./assets/logo.png')
        # The portable manifest refuses unknown top-level keys, so the icon stays out of it.
        self.assertNotIn('icon',json.loads((target/'plugin.json').read_text()))
        for name in ('assets/icon.png','assets/logo.png'):
            self.assertTrue((target/name).read_bytes().startswith(b'\x89PNG\r\n\x1a\n'))
        self.assertFalse((target/'assets/icon.svg').exists())
        self.assertTrue((target/'skills/craft/SKILL.md').exists())
        self.assertFalse((target/'.mcp.json').exists());self.assertFalse((target/'mcp.json').exists())
    def test_antigravity_overlay_and_dsh_bundle(self):
        target=build(self.repo)
        # Antigravity reads its overlay before plugin.json; the overlay adds only its schema, name and logo.
        overlay=json.loads((target/'.antigravity-plugin/plugin.json').read_text())
        self.assertEqual(overlay['$schema'],'https://antigravity.google/schemas/v1/plugin.json')
        self.assertEqual((overlay['displayName'],overlay['logo']),('Storytold','./assets/logo.png'))
        self.assertEqual([q.name for q in (target/'.antigravity-plugin').iterdir()],['plugin.json'])
        for name in ('mcp_config.json','hooks.json','rules','agents','commands','hooks'):
            self.assertFalse((target/name).exists(),name)
        # DSH: a declarative npm bundle, no code to run on install.
        bundle=json.loads((target/'package.json').read_text())
        self.assertIs(bundle['private'],True)
        self.assertEqual((bundle['engines'],bundle['dsh']),({'dsh':DSH_COMPATIBILITY},{'bundle':{'patch':'./cordis.patch.yml'}}))
        self.assertFalse({'main','exports','bin','dependencies','peerDependencies','optionalDependencies','files'}&set(bundle))
        patch=(target/'cordis.patch.yml').read_text()
        self.assertIn("name: '@deepseek-ai/dsh-skill-filesystem'",patch)
        self.assertIn('includeDefaultRoots: false',patch)
        self.assertIn(".resolve('storytold/package.json')",patch)
    def test_dsh_tarball_is_the_runtime_as_one_npm_package(self):
        target=build(self.repo);path=package(self.repo,'dsh')
        version=json.loads((self.repo/'packaging/project.json').read_text())['version']
        self.assertEqual(path.name,f'storytold-{version}-dsh.tgz')
        data=path.read_bytes();self.assertEqual(data,package(self.repo,'dsh').read_bytes())
        self.assertEqual(data[4:8],b'\0\0\0\0')  # gzip header mtime
        self.assertEqual(path.with_name(path.name+'.sha256').read_text(),hashlib.sha256(data).hexdigest()+'  '+path.name+'\n')
        with tarfile.open(path,'r:gz') as t:
            members=t.getmembers();files={m.name:t.extractfile(m).read() for m in members}
        self.assertEqual([m.name for m in members],sorted(files))
        for m in members:
            self.assertTrue(m.isfile() and (m.mode,m.uid,m.gid,m.uname,m.gname,m.mtime)==(0o644,0,0,'','',DSH_TAR_TIME),m.name)
        runtime={q.relative_to(target).as_posix():q.read_bytes() for q in target.rglob('*') if q.is_file()}
        self.assertEqual(files,{'package/'+name:body for name,body in runtime.items()})
        skills={name:body for name,body in source_map(self.repo).items() if name.startswith('skills/')}
        self.assertTrue(skills);self.assertEqual({n:files['package/'+n] for n in skills},skills)
    def check_with(self,path,edit):
        # Bytes in and out: write_text would turn every \n into \r\n on Windows, a change of its own.
        p=self.repo/path;original=p.read_bytes();p.write_bytes(edit(original.decode('utf-8')).encode('utf-8'))
        try:
            return subprocess.run([sys.executable,str(self.repo/'scripts/check.py')],capture_output=True,text=True,
                                  encoding='utf-8',env={**os.environ,'PYTHONIOENCODING':'utf-8'},check=False)
        finally:
            p.write_bytes(original);self.assertEqual(p.read_bytes(),original)
    def test_check_refuses_broken_host_packaging(self):
        r=self.check_with('README.md',lambda t:t);self.assertEqual(r.returncode,0,r.stderr)
        def once(old,new):
            def edit(text):
                self.assertEqual(text.count(old),1,old);return text.replace(old,new)
            return edit
        def swap_hosts(text):
            return text.replace('### Claude Code\n','### @\n').replace('### Codex CLI\n','### Claude Code\n').replace('### @\n','### Codex CLI\n')
        def both(*edits):
            def edit(text):
                for one in edits:text=one(text)
                return text
            return edit
        build_py='storytold_tools/build.py'
        add="result[DSH_PATCH]=dsh_patch(p['name'])"
        overlay="'logo':'./assets/logo.png'})"
        cases=[
            ('README.md',swap_hosts,'installation hosts must be'),
            # The release workflow's write token never runs repository code, and its release carries the built files.
            ('.github/workflows/releases.yml',once('      - name: Publish the next GitHub release from the merged changelog section, with the built files\n',
                                                   '      - run: python scripts/check.py\n'
                                                   '      - name: Publish the next GitHub release from the merged changelog section, with the built files\n'),
             'must run no repository code'),
            ('.github/workflows/releases.yml',once('--latest "$@"','--latest'),'publishes them with the release'),
            ('.github/workflows/releases.yml',once('          python scripts/build.py dsh\n',''),'built read-only'),
            ('README.DE.md',once('- [Installation](#installation)\n',''),'table of contents must link'),
            ('README.TR.md',once('### Diğer host\'lar\n','### Diğer\n'),'installation hosts must be'),
            ('README.TR.md',once('### Codex CLI\n','### Codex CLI\n\n`<owner>`\n'),'placeholder'),
            ('README.md',once('### Codex CLI\n','### Codex CLI\n\nSee {{plugin}}.\n'),'placeholder'),
            (build_py,once(overlay,"'logo':'./assets/logo.png','skills':'./skills/'})"),'Antigravity overlay'),
            (build_py,once(overlay,"'logo':'./assets/logo.png','version':'0.0.0'})"),'identity'),
            (build_py,once(overlay,"'logo':'../logo.png'})"),'leaves the plugin'),
            (build_py,once("'private':True,","'private':True,'scripts':{'postinstall':'node x.js'},"),'scripts'),
            (build_py,once("'private':True,","'private':True,'main':'index.js',"),'DSH package.json'),
            (build_py,once("'engines':{'dsh':DSH_COMPATIBILITY}","'engines':{'dsh':'*'}"),'engines.dsh'),
            (build_py,once("includeDefaultRoots: false","includeDefaultRoots: true"),'default roots'),
            (build_py,once(r"bundledSkillDir: !!js {skills}\n'",r"bundledSkillDir: !!js {skills}\n- remove:\n    - id: other\n'"),
             'exactly one row'),
            (build_py,once(add,add+";result['mcp_config.json']=b'{}'"),'auto-activate'),
            (build_py,once(add,add+";result['rules/x.md']=b'x'"),'rules'),
            # The check stands on its own when the generator's refusals are gone.
            (build_py,both(once("require(not {'.mcp.json'","require(True or not {'.mcp.json'"),
                           once(add,add+";result['hooks.json']=b'{}'")),'no host may discover'),
            (build_py,both(once("require(not any(n.split('/')[0]","require(True or not any(n.split('/')[0]"),
                           once(add,add+";result['agents/x.md']=b'x'")),'no host may discover'),
            (build_py,both(once("require([n for n in result if n.startswith('.antigravity-plugin/')]",
                                "require(True or [n for n in result if n.startswith('.antigravity-plugin/')]"),
                           once(add,add+";result['.antigravity-plugin/skills/x/SKILL.md']=b'x'")),'skills and other components'),
        ]
        for path,edit,message in cases:
            with self.subTest(path=path,message=message):
                r=self.check_with(path,edit)
                self.assertEqual(r.returncode,1,r.stdout[-300:]);self.assertIn(message,r.stderr)
    def test_generated_drift_is_detected(self):
        build(self.repo);p=self.repo/'skills/craft/SKILL.md';p.write_text(p.read_text()+'\nSource change.\n')
        with self.assertRaises(StorytoldError): build(self.repo,check=True)
        build(self.repo);build(self.repo,check=True)
    def test_user_edit_in_generated_file_preserved(self):
        target=build(self.repo);p=target/'README.md';p.write_text('user edit')
        with self.assertRaises(StorytoldError): build(self.repo)
        self.assertEqual(p.read_text(),'user edit')
    def test_unowned_target_not_adopted(self):
        p=self.repo/'plugins/storytold';p.mkdir(parents=True);(p/'mine').write_text('keep')
        with self.assertRaises(StorytoldError): build(self.repo)
        self.assertEqual((p/'mine').read_text(),'keep')
    def test_unexpected_generated_empty_directory_preserved(self):
        p=build(self.repo);(p/'user-created').mkdir()
        with self.assertRaises(StorytoldError): build(self.repo)
        self.assertTrue((p/'user-created').exists())
    def test_private_unlisted_files_never_packaged(self):
        (self.repo/'.env').write_text('NOT_A_REAL_SECRET=test')
        (self.repo/'client-private.txt').write_text('private fixture')
        build(self.repo);p=package(self.repo,'source')
        with zipfile.ZipFile(p) as z:
            self.assertNotIn('storytold/.env',z.namelist());self.assertNotIn('storytold/client-private.txt',z.namelist())
    def test_reproducible_archives(self):
        build(self.repo)
        for kind in ('source','plugin'):
            first=package(self.repo,kind).read_bytes()
            self.assertEqual(first,package(self.repo,kind).read_bytes())
    def test_archive_has_valid_sorted_confined_members(self):
        build(self.repo)
        with zipfile.ZipFile(package(self.repo,'plugin')) as z:
            self.assertIsNone(z.testzip());self.assertEqual(z.namelist(),sorted(z.namelist()))
            self.assertTrue(all('..' not in Path(n).parts and not n.startswith('/') for n in z.namelist()))
    def test_relocation_and_packaged_cli(self):
        build(self.repo);new=self.repo.with_name('relocated');self.repo.rename(new)
        build(new,check=True)
        r=subprocess.run([sys.executable,str(new/'plugins/storytold/storytold.py'),'doctor'],capture_output=True,text=True,check=False)
        self.assertEqual(r.returncode,0,r.stderr)
        version=json.loads((new/'packaging/project.json').read_text())['version']
        self.assertEqual(json.loads(r.stdout)['storytold'],version)
    def test_archive_change_is_not_silent_overwrite(self):
        build(self.repo);p=package(self.repo);p.write_bytes(b'user changed archive')
        with self.assertRaises(StorytoldError): package(self.repo)
        self.assertEqual(p.read_bytes(),b'user changed archive')
    def test_clean_preserves_workspace_venv_and_plugin(self):
        build(self.repo)
        (self.repo/'.venv').mkdir();(self.repo/'.venv/keep').write_text('keep')
        disposable(self.repo,'.build');disposable(self.repo,'dist')
        clean(self.repo)
        self.assertTrue((self.repo/'.venv/keep').exists());self.assertTrue((self.repo/'plugins/storytold').exists())
        self.assertTrue(self.work.exists())
    def test_clean_validates_all_targets_before_deleting(self):
        disposable(self.repo,'.build');(self.repo/'dist').mkdir();(self.repo/'dist/keep').write_text('keep')
        with self.assertRaises((OSError,StorytoldError)): clean(self.repo)
        self.assertTrue((self.repo/'.build').exists());self.assertTrue((self.repo/'dist/keep').exists())
    def test_source_symlink_rejected(self):
        p=self.repo/'README.md';p.unlink()
        try:p.symlink_to(ROOT/'README.md')
        except OSError as e:self.skipTest('OS symlinks unavailable: '+str(e))
        with self.assertRaises(StorytoldError): render(self.repo)
    def test_install_commands_are_correct_and_opt_in(self):
        if not shutil.which('make'):self.skipTest('GNU make unavailable')
        r=subprocess.run(['make','-n','install-claude','install-codex','PYTHON='+sys.executable],cwd=self.repo,capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertIn('claude plugin install storytold@devsolux-storytold',r.stdout)
        self.assertIn('codex plugin add storytold@devsolux-storytold',r.stdout)
        # agy takes a GitHub URL only for a repository-root plugin, so the local target names the generated runtime.
        r=subprocess.run(['make','-n','install-antigravity-local','PYTHON='+sys.executable],cwd=self.repo,capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        # GNU make writes $(CURDIR) with forward slashes on Windows too (C:/Users/...).
        self.assertIn('agy plugin install "'+self.repo.resolve().as_posix()+'/plugins/storytold"',r.stdout)
        r=subprocess.run(['make','-n','build','PYTHON='+sys.executable],cwd=self.repo,capture_output=True,text=True)
        self.assertNotIn('plugin install',r.stdout);self.assertNotIn('pip install',r.stdout)
        # The DSH bundle is only packaged; installing it into a DSH profile is the user's step.
        r=subprocess.run(['make','-n','package-dsh','PYTHON='+sys.executable],cwd=self.repo,capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr);self.assertIn('scripts/build.py dsh',r.stdout)
        for word in ('dsh plugin','npm ','plugin add','plugin install'):
            self.assertNotIn(word,r.stdout)
        # Release and the push gate are offline; only explicit github-* targets publish.
        r=subprocess.run(['make','-n','release','publish-check','PYTHON='+sys.executable],cwd=self.repo,capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        for word in ('git push','git commit','gh repo','gh release','plugin install','plugin add'):
            self.assertNotIn(word,r.stdout)
        # A manual release publishes only the pushed main commit, and only once CI passed on it.
        r=subprocess.run(['make','-n','github-release','PYTHON='+sys.executable],cwd=self.repo,capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        for word in ('scripts/check.py','git rev-parse origin/main','git ls-remote --exit-code --tags','--commit "$SHA"','--target "$SHA"'):
            self.assertIn(word,r.stdout)
        self.assertLess(r.stdout.index('"completed success"'),r.stdout.index('gh release create "v$VERSION"'))
        # The release carries the archives built at that commit, each with its checksum.
        self.assertLess(r.stdout.index('scripts/build.py $KIND'),r.stdout.index('gh release create "v$VERSION"'))
        for name in ('plugin.zip','source.zip','dsh.tgz'):
            self.assertIn(f'"$DIST-{name}" "$DIST-{name}.sha256"',r.stdout)

    def test_new_test_must_not_silently_escape_discovery(self):
        (self.repo/'tests/test_unlisted.py').write_text('def test_regression(): pass\n')
        with self.assertRaises(StorytoldError):
            source_map(self.repo)
