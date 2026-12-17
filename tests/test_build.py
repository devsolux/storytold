from pathlib import Path
import hashlib
import io
import json
import os
import shutil
import stat
import subprocess
import sys
import tarfile
import unittest
import unittest.mock
import zipfile
from storytold_tools.build import (DSH_COMPATIBILITY,DSH_TAR_TIME,source_map,render,build,package,clean,disposable,
                                   allowlist,ensure_owned,unpublishable,verify_plugin)
from storytold_tools.common import ROOT,StorytoldError,encoded
from tests.support import WorkspaceCase

class BuildTests(WorkspaceCase):
    def setUp(self):
        super().setUp();self.repo=self.base/'repository with spaces';self.repo.mkdir()
        for name,data in source_map().items():
            p=self.repo/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
    def test_shared_manifest_identity_and_skill(self):
        target=build(self.repo)
        project=json.loads((self.repo/'packaging/project.json').read_text())
        for name in ('plugin.json','.claude-plugin/plugin.json','.cursor-plugin/plugin.json','package.json'):
            manifest=json.loads((target/name).read_text())
            self.assertEqual((manifest['name'],manifest['license']),('storytold','MIT'))
            self.assertEqual((manifest['version'],manifest['description']),(project['version'],project['description']))
            self.assertFalse({'mcpServers','mcp','hooks','agents','commands','rules','scripts'}&set(manifest))
        # One portable manifest: no legacy copy or overlay that a host would read instead of it.
        for legacy in ('.plugin','.antigravity-plugin','.codex-plugin'):
            self.assertFalse((target/legacy).exists(),legacy)
        self.assertEqual(json.loads((target/'plugin.json').read_text())['$schema'],
                         'https://agent-plugins.org/schemas/1.0.0/plugin.schema.json')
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
    def test_portable_route_and_dsh_bundle(self):
        target=build(self.repo)
        # Antigravity, Copilot CLI and VS Code take the portable route: skills/<name>/SKILL.md, nothing auto-active.
        self.assertEqual(sorted(q.relative_to(target).as_posix() for q in target.glob('skills/*/SKILL.md')),['skills/craft/SKILL.md'])
        for name in ('mcp.json','mcp_config.json','hooks.json','rules','agents','commands','hooks',
                     'com.google.antigravity','com.github.copilot'):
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
        def repin(app,version):
            def edit(text):
                data=json.loads(text);row=data['apps'][app];old=row['version']
                row.update(tag='v'+version,version=version)
                for a in row['assets'].values(): self.assertIn(old,a['name']);a['name']=a['name'].replace(old,version)
                return encoded(data).decode('utf-8')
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
        claude="'icon':'./assets/logo.png'})"
        portable="encoded({'$schema':AGENT_PLUGINS_SCHEMA,**common,"
        no_legacy="require(not any(n.split('/')[0] in LEGACY_MANIFEST_DIRS"
        cases=[
            ('README.md',swap_hosts,'installation hosts must be'),
            # The release workflow's write token never runs repository code, and its release carries the built files.
            ('.github/workflows/releases.yml',once('      - name: Publish the next GitHub release from the merged changelog section, with the built files\n',
                                                   '      - run: python scripts/check.py\n'
                                                   '      - name: Publish the next GitHub release from the merged changelog section, with the built files\n'),
             'must run no repository code'),
            ('.github/workflows/releases.yml',once('--latest "$@"','--latest'),'publishes them with the release'),
            # Template injection: ${{ }} is pasted into the script before the shell parses it.
            ('.github/workflows/releases.yml',once('      - run: python scripts/test.py\n','      - run: echo "${{ github.event.head_commit.message }}"\n'),
             'inside a run script on line'),
            ('.github/workflows/releases.yml',once('          python scripts/build.py source\n','          python scripts/build.py source\n          echo "${{ github.ref_name }}"\n'),
             'inside a run script on line'),
            ('.github/workflows/releases.yml',once('on:\n  workflow_dispatch:\n','on:\n  workflow_run:\n    workflows: [x]\n  workflow_dispatch:\n'),'workflow_run'),
            ('.github/workflows/releases.yml',once('    runs-on: ${{ matrix.os }}\n','    runs-on: [self-hosted, ${{ matrix.os }}]\n'),'self-hosted'),
            ('.github/workflows/releases.yml',once("permissions:\n  contents: read\nconcurrency:","concurrency:"),'no top-level permissions'),
            ('.github/workflows/releases.yml',once('concurrency:\n  group: storytold-releases\n  cancel-in-progress: false\n',''),'no top-level concurrency'),
            # CI runs locally: a workflow starts only on demand or on a pushed tag, never on a branch push, pull request or schedule.
            ('.github/workflows/releases.yml',once('on:\n  workflow_dispatch:\n','on:\n  pull_request:\n  workflow_dispatch:\n'),'pull_request trigger'),
            ('.github/workflows/releases.yml',once('on:\n  workflow_dispatch:\n',"on:\n  workflow_dispatch:\n  schedule:\n    - cron: '0 3 * * *'\n"),'schedule trigger'),
            ('.github/workflows/releases.yml',once('on:\n  workflow_dispatch:\n','on:\n  workflow_dispatch:\n  push:\n'),'push trigger beyond tags'),
            ('.github/workflows/releases.yml',once('on:\n  workflow_dispatch:\n',"on:\n  push:\n    tags: ['v*']\n    branches: [main]\n  workflow_dispatch:\n"),
             'push trigger beyond tags'),
            ('.github/workflows/releases.yml',once('on:\n  workflow_dispatch:\n','on: [push, workflow_dispatch]\n'),'push trigger beyond tags'),
            ('.github/workflows/releases.yml',once('on:\n  workflow_dispatch:\n','on:\n  workflow_dispatch:\n# not the end of on:\n  pull_request:\n'),
             'pull_request trigger'),
            ('.github/workflows/releases.yml',once('          python scripts/build.py dsh\n',''),'built read-only'),
            # The release workflow's bump inserts each section after this preamble and refuses any other head.
            ('CHANGELOG.md',once('All notable changes to this project will be documented in this file.\n\n',''),'CHANGELOG.md must open with the preamble'),
            ('README.DE.md',once('- [Installation](#installation)\n',''),'table of contents must link'),
            ('README.TR.md',once('### Diğer host\'lar\n','### Diğer\n'),'installation hosts must be'),
            ('README.TR.md',once('### Codex CLI\n','### Codex CLI\n\n`<owner>`\n'),'placeholder'),
            ('README.md',once('### Codex CLI\n','### Codex CLI\n\nSee {{plugin}}.\n'),'placeholder'),
            (build_py,once(claude,"'icon':'./assets/logo.png','version':'0.0.0'})"),'identity'),
            (build_py,once(claude,"'icon':'../logo.png'})"),'leaves the plugin'),
            # The portable manifest against the pinned Agent Plugins 1.0.0 schema.
            (build_py,once(portable,"encoded({**common,"),'fails the Agent Plugins 1.0.0 schema'),
            (build_py,once(portable,portable+"'skills':'./skills/',"),'unknown property'),
            (build_py,once("'extensions':{'com.openai':","'extensions':{'com.example':1,'com.openai':"),'expected object'),
            ('packaging/schemas/agent-plugins/1.0.0/plugin.schema.json',once('"maxLength": 64','"maxLength": 128'),
             'pinned Agent Plugins schema modified'),
            # No legacy copy or overlay that a host reads instead of plugin.json, even without the build's refusal.
            (build_py,both(once(no_legacy,"require(True or not any(n.split('/')[0] in LEGACY_MANIFEST_DIRS"),
                           once(add,add+";result['.plugin/plugin.json']=result['plugin.json']")),'no legacy or overlay manifest'),
            (build_py,both(once(no_legacy,"require(True or not any(n.split('/')[0] in LEGACY_MANIFEST_DIRS"),
                           once(add,add+";result['.antigravity-plugin/plugin.json']=b'{}'")),'no legacy or overlay manifest'),
            (build_py,once(add,add+";result['.codex-plugin/plugin.json']=b'{}'"),'shadow the portable plugin.json'),
            # A client namespace folder would load that host's agents, rules, hooks or MCP overlay.
            (build_py,once(add,add+";result['com.github.copilot/agents/x.md']=b'x'"),'no host may discover'),
            ('.agents/plugins/marketplace.json',once('"interface": {','"interface": {"chat.agentSkillsLocations": {"skills": true}, '),
             'chat.agentSkillsLocations is deprecated'),
            ('skills/craft/SKILL.md',once('\ndescription: ','\ndescription: '+'x'*1100),'description 1 to 1024'),
            # A recheck that finds the open-window route in a new pin must bring --headless with it.
            ('skills/craft/references/apps/gridcraft.md',once('Since 0.13.0 list_windows','Since 0.21.0 `mcp --when-closed` exists. Since 0.13.0 list_windows'),
             'gridcraft: the card documents the open-window route'),
            ('config/apps.json',once('"mcp",\n        "--headless",\n        "--compact"','"mcp",\n        "--compact"'),'launch flags need a reviewed'),
            # AniCraft is held at 0.3.0: a newer pin may reach the open window, an older one has no roots.
            ('config/releases.json',repin('anicraft','0.4.0'),'anicraft: pinned past the last release reviewed without an open-window route'),
            ('config/releases.json',repin('anicraft','0.2.1'),'anicraft: pinned before the release that takes the catalog launch flags'),
            ('config/releases.json',repin('gridcraft','0.21.0'),'gridcraft: pinned past the last release reviewed without an open-window route'),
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
            (build_py,both(once("require(not any(n.split('/')[0] in {'rules'","require(True or not any(n.split('/')[0] in {'rules'"),
                           once(add,add+";result['agents/x.md']=b'x'")),'no host may discover'),
        ]
        for path,edit,message in cases:
            with self.subTest(path=path,message=message):
                r=self.check_with(path,edit)
                self.assertEqual(r.returncode,1,r.stdout[-300:]);self.assertIn(message,r.stderr)
    def test_a_release_workflow_may_start_on_a_pushed_tag(self):
        r=self.check_with('.github/workflows/releases.yml',
                          lambda t:t.replace('on:\n  workflow_dispatch:\n',"on:\n  push:\n    tags:\n      - 'v*'\n  workflow_dispatch:\n",1))
        self.assertEqual(r.returncode,0,r.stderr)
    def test_check_refuses_a_vscode_workspace_file(self):
        # chat.agentSkillsLocations served only VS Code's deprecated Local harness; VS Code installs the plugin.
        (self.repo/'.vscode').mkdir();(self.repo/'.vscode/settings.json').write_bytes(b'{"editor.tabSize": 2}\n')
        p=self.repo/'packaging/files.json';data=json.loads(p.read_bytes())
        data['source']=sorted(data['source']+['.vscode/settings.json']);p.write_bytes((json.dumps(data,indent=2)+'\n').encode())
        r=subprocess.run([sys.executable,str(self.repo/'scripts/check.py')],capture_output=True,text=True,encoding='utf-8',
                         env={**os.environ,'PYTHONIOENCODING':'utf-8'},check=False)
        self.assertEqual(r.returncode,1,r.stdout[-300:]);self.assertIn('no VS Code workspace file',r.stderr)
    def test_an_unlisted_workflow_cannot_escape_the_checks(self):
        # GitHub runs every file under .github/workflows/, so check.py and the build must see each one.
        (self.repo/'.github/workflows/preview.yml').write_text('on: pull_request_target\n')
        with self.assertRaisesRegex(StorytoldError,'unlisted GitHub configuration.*preview.yml'): source_map(self.repo)
        r=subprocess.run([sys.executable,str(self.repo/'scripts/check.py')],capture_output=True,text=True,check=False)
        self.assertEqual(r.returncode,1);self.assertIn('unlisted GitHub configuration',r.stderr)
    def test_github_push_publishes_only_allowlisted_untracked_files(self):
        if not shutil.which('git') or not shutil.which('make'):self.skipTest('git or GNU make unavailable')
        build(self.repo)
        # The developer's own global excludes must not decide what this test sees.
        isolated=unittest.mock.patch.dict(os.environ,{'GIT_CONFIG_GLOBAL':os.devnull,'GIT_CONFIG_NOSYSTEM':'1'})
        isolated.start();self.addCleanup(isolated.stop)
        subprocess.run(['git','init','-q'],cwd=self.repo,check=True)
        self.assertEqual(unpublishable(self.repo),[])  # every allowlisted file and the generated plugin may be added
        (self.repo/'client-brief.txt').write_text('private fixture');(self.repo/'.env').write_text('NOT_A_REAL_SECRET=test')
        (self.repo/'skills/craft/notes.md').write_text('scratch')
        # .env stays out through .gitignore; the other two would be published by git add -A.
        self.assertEqual(unpublishable(self.repo),['client-brief.txt','skills/craft/notes.md'])
        r=subprocess.run([sys.executable,str(self.repo/'scripts/build.py'),'publishable','--root',str(self.repo)],capture_output=True,text=True,check=False)
        self.assertEqual(r.returncode,1);self.assertIn('client-brief.txt',r.stderr)
        for target,command in (('github-push','git add -A;'),('github-initial-commit','git add -A &&')):
            r=subprocess.run(['make','-n',target,'PYTHON='+sys.executable],cwd=self.repo,capture_output=True,text=True)
            self.assertLess(r.stdout.index('scripts/build.py publishable'),r.stdout.index(command),target)
    def test_workflow_policy_reads_run_blocks_without_yaml(self):
        sys.path.insert(0,str(ROOT/'scripts'))
        try: from check import workflow_problems
        finally: sys.path.remove(str(ROOT/'scripts'))
        safe=('on:\n  workflow_dispatch:\n    inputs:\n      x:\n        type: string\n'
              'permissions:\n  contents: read\nconcurrency:\n  group: a\njobs:\n  a:\n    runs-on: ${{ matrix.os }}\n    steps:\n'
              '      - uses: actions/checkout@'+'a'*40+'\n      - env:\n          T: ${{ github.event.pull_request.title }}\n'
              '        run: |\n          echo "$T"\n      - name: after\n        with:\n          x: ${{ inputs.x }}\n')
        self.assertEqual(workflow_problems(safe),[])
        self.assertTrue(workflow_problems(safe.replace('echo "$T"','echo "$T"\n          echo ${{ inputs.x }}')))
        self.assertTrue(workflow_problems(safe.replace('@'+'a'*40,'@v4')))
        self.assertTrue(workflow_problems(safe+'      - run: >\n          ${{ github.head_ref }}\n'))
        # Triggers: on demand or a pushed tag only, in block, list or scalar form; anything else runs locally instead.
        block=safe[:safe.index('permissions:\n')];self.assertTrue(block.startswith('on:\n'))
        for on in ("on:\n  push:\n    tags:\n      - 'v*'\n  workflow_dispatch:\n",'on: workflow_dispatch\n','on: [workflow_dispatch]\n',
                   "on:\n  # a release\n  push:\n    tags: ['v*']\n"):
            with self.subTest(on=on):self.assertEqual(workflow_problems(safe.replace(block,on,1)),[])
        for on in ('on: push\n','on: [workflow_dispatch, pull_request]\n','on:\n  - push\n','on: {push: {tags: [v1]}}\n',
                   "'on':\n  merge_group:\n",'on:\n  push:\n    tags: [v1]\n    paths: [x]\n','on:\n',
                   'on:\n  workflow_dispatch:\n# a comment does not end the block\n  schedule:\n    - cron: x\n'):
            with self.subTest(on=on):self.assertTrue(workflow_problems(safe.replace(block,on,1)))
    def test_schema_evaluator_fails_closed_with_ecma_anchors(self):
        sys.path.insert(0,str(ROOT/'scripts'))
        try: from check import schema_errors
        finally: sys.path.remove(str(ROOT/'scripts'))
        schema=json.loads((ROOT/'packaging/schemas/agent-plugins/1.0.0/plugin.schema.json').read_bytes())
        manifest=json.loads(render(ROOT)['plugin.json'])
        self.assertEqual(schema_errors(manifest,schema),[])
        # ECMA-262 `$` does not match before a trailing newline, as Python's does.
        self.assertTrue(schema_errors({**manifest,'name':'storytold\n'},schema))
        self.assertTrue(schema_errors({**manifest,'name':'a'*65},schema))
        # A keyword the evaluator does not implement is an error, never a pass.
        self.assertTrue(schema_errors(manifest,{**schema,'unevaluatedProperties':False}))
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
    def test_dist_zip_is_the_installable_plugin_folder(self):
        target=build(self.repo);p=package(self.repo,'plugin');v=verify_plugin(self.repo,p)
        version=json.loads((self.repo/'packaging/project.json').read_text())['version']
        self.assertEqual((v['version'],v['sha256']),(version,hashlib.sha256(p.read_bytes()).hexdigest()))
        # Unpacked, the ZIP is the plugin folder itself: manifests at its root, no wrapping directory.
        with zipfile.ZipFile(p) as z:
            self.assertEqual({n:z.read(n) for n in z.namelist()},
                             {q.relative_to(target).as_posix():q.read_bytes() for q in target.rglob('*') if q.is_file()})
            self.assertIn('plugin.json',z.namelist());self.assertIn('.claude-plugin/plugin.json',z.namelist())
    def test_dist_refuses_a_zip_that_is_not_the_committed_plugin(self):
        build(self.repo);p=package(self.repo,'plugin');good=p.read_bytes();sums=p.with_name(p.name+'.sha256')
        with zipfile.ZipFile(io.BytesIO(good)) as z: members={n:z.read(n) for n in z.namelist()}
        def rezip(files,folder='',mode=None):
            out=io.BytesIO()
            with zipfile.ZipFile(out,'w') as z:
                for n,b in sorted(files.items()):
                    info=zipfile.ZipInfo(folder+n);info.create_system=3
                    info.external_attr=((mode if mode and n=='link' else stat.S_IFREG|0o644))<<16;z.writestr(info,b)
            return out.getvalue()
        cases=[(rezip(members,'storytold/'),'no plugin.json at its root'),
               (rezip({**members,'extra.txt':b'x'}),'differs from the committed'),
               (rezip({n:b for n,b in members.items() if not n.startswith('skills/')}),'carries no Skill'),
               (rezip({**members,'plugin.json':members['plugin.json'].replace(b'"storytold"',b'"other"',1)}),'names another plugin'),
               (rezip({**members,'link':b'/etc/passwd'},mode=stat.S_IFLNK|0o777),'not a confined regular file'),
               (good[:-40],'not a readable ZIP')]
        # Bytes, as package() writes it: write_text would give the .sha256 file a CRLF on Windows.
        for data,message in cases:
            with self.subTest(message):
                p.write_bytes(data);sums.write_bytes((hashlib.sha256(data).hexdigest()+'  '+p.name+'\n').encode())
                with self.assertRaisesRegex(StorytoldError,message): verify_plugin(self.repo,p)
        p.write_bytes(good);sums.write_bytes(('0'*64+'  '+p.name+'\n').encode())
        with self.assertRaisesRegex(StorytoldError,'does not match its .sha256'): verify_plugin(self.repo,p)
    def test_dist_target_is_offline_and_verifies(self):
        if not shutil.which('make'):self.skipTest('GNU make unavailable')
        (self.repo/'dist').mkdir(exist_ok=True)  # a dist/ directory must not make the phony target look up to date
        r=subprocess.run(['make','-n','dist','release','PYTHON='+sys.executable],cwd=self.repo,capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(r.stdout.count('scripts/build.py dist'),2);self.assertNotIn('scripts/build.py plugin',r.stdout)
        for word in ('plugin install','plugin add','git push','gh release','curl','pip install'):
            self.assertNotIn(word,r.stdout)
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
        # A manual release publishes only the pushed main commit, and only once make audit passed on it.
        # The dry run must print the recipe, not run it: a line naming $(MAKE) directly would run under make -n.
        r=subprocess.run(['make','-n','github-release','PYTHON='+sys.executable],cwd=self.repo,capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        for word in ('scripts/check.py','git rev-parse origin/main','git ls-remote --exit-code --tags','--target "$SHA"'):
            self.assertIn(word,r.stdout)
        self.assertLess(r.stdout.index(' audit || '),r.stdout.index('gh release create "v$VERSION"'))
        # The release carries the archives built at that commit, each with its checksum.
        self.assertLess(r.stdout.index('scripts/build.py $KIND'),r.stdout.index('gh release create "v$VERSION"'))
        for name in ('plugin.zip','source.zip','dsh.tgz'):
            self.assertIn(f'"$DIST-{name}" "$DIST-{name}.sha256"',r.stdout)

    def test_new_test_must_not_silently_escape_discovery(self):
        (self.repo/'tests/test_unlisted.py').write_text('def test_regression(): pass\n')
        with self.assertRaises(StorytoldError):
            source_map(self.repo)
