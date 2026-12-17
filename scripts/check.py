"""Offline structural checks. No native/host execution or remote schema fetches."""
from __future__ import annotations

import ast
import json
from pathlib import Path, PurePosixPath
import re
import sys
import tomllib
from urllib.parse import unquote, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from storytold_tools.build import (AGENT_PLUGINS_SCHEMA, DSH_COMPATIBILITY, DSH_PATCH, DSH_SKILL_PROVIDER,
                                   LEGACY_MANIFEST_DIRS, allowlist, dsh_patch, project, render, source_map)
from storytold_tools.catalog import (APP_IDS, HEADLESS, HEADLESS_SINCE, WINDOWLESS_THROUGH, honours_roots, load_catalog, takes_headless,
                                     templates, windowless)
from storytold_tools.probe import SDK_VERSION
from storytold_tools.releases import load_releases, load_signatures
from storytold_tools.common import ROOT, StorytoldError, digest, encoded, parse_json, require
from scripts.bump_release import HEAD as CHANGELOG_HEAD

APPLE_TEAM = 'DJ6XS33FX8'  # the ArtCraft team that notarizes every Craft macOS CLI (docs/source-ledger.md)
# The official Agent Plugins 1.0.0 manifest schema, kept in the repository so checks never fetch it:
# agentplugins/agent-plugins-spec tag v1.0.0 (bd38355), byte-identical to its published $id (docs/source-ledger.md).
PORTABLE_SCHEMA = 'packaging/schemas/agent-plugins/1.0.0/plugin.schema.json'
PORTABLE_SCHEMA_SHA256 = '0a4aad95ce337878ad38802ebf0daa3fde76abe3f65400c86bcbb1ec0b3ab883'
# Antigravity: `agy plugin validate --strict` and `agy plugin install` require a kebab-case name.
KEBAB_NAME = r'[a-z0-9]+(-[a-z0-9]+)*'
# Agent Skills (agentskills.io/specification): name 1-64, lowercase, single hyphens, equal to its folder.
SKILL_NAME = r'(?!.*--)[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?'
CURSOR_KEYS = {'author', 'description', 'homepage', 'license', 'logo', 'name', 'repository', 'skills', 'version'}
DSH_PACKAGE_KEYS = {'author', 'description', 'dsh', 'engines', 'homepage', 'icon', 'keywords', 'license', 'name',
                    'private', 'repository', 'version'}
# Listing limits the OpenAI plugin directory enforces (google/elephant-goldfish-model tests/unit/test_harnesses.py).
INTERFACE_LIMITS = {'displayName': 30, 'shortDescription': 30, 'longDescription': 4000, 'developerName': 80}
IDENTITY_FIELDS = ('name', 'version', 'description', 'license', 'author', 'homepage', 'repository')
# The Installation section lists hosts in this order in every README; only the section and
# Other hosts headings are translated.
HOST_ORDER = ('Claude Code', 'Codex CLI', 'Antigravity CLI', 'DeepSeek Harness Desktop')
INSTALL_SECTIONS = {'README.md': ('Installation', 'installation', 'Other hosts'),
                    'README.DE.md': ('Installation', 'installation', 'Weitere Hosts'),
                    'README.TR.md': ('Kurulum', 'kurulum', "Diğer host'lar")}


def installation_section(name: str, text: str, identity: dict) -> list[str]:
    """Hosts in the fixed order, each under its own heading, with real identifiers only."""
    section, anchor, other = INSTALL_SECTIONS[name]
    lines = text.splitlines()
    require(f'- [{section}](#{anchor})' in lines, f'{name}: the table of contents must link the {section} section')
    starts = [n for n, line in enumerate(lines) if line == '## ' + section]
    require(len(starts) == 1, f'{name}: exactly one "## {section}" section')
    end = next((n for n in range(starts[0] + 1, len(lines)) if lines[n].startswith('## ')), len(lines))
    body = lines[starts[0] + 1:end]
    hosts = [line[4:] for line in body if line.startswith('### ')]
    require(hosts == [*HOST_ORDER, other], f'{name}: installation hosts must be {[*HOST_ORDER, other]}, found {hosts}')
    joined = '\n'.join(body)
    for placeholder in ('{{', '}}', '<owner>', '<repo>', '<plugin-root>', 'TODO', 'egm@', 'elephant-goldfish'):
        require(placeholder not in joined, f'{name}: unexpanded or foreign placeholder in {section}: {placeholder}')
    for actual in ('github.com/' + identity['repository'], identity['name'] + '@' + identity['marketplace'],
                   'plugins/' + identity['name'], 'github.com/deepseek-ai/deepseek-harness'):
        require(actual in joined, f'{name}: {section} must name {actual}')
    return hosts


def schema_errors(value, schema: dict, at: str = '$') -> list[str]:
    """Evaluate the JSON Schema 2020-12 keywords the pinned manifest schema uses.

    Fails closed: a keyword it does not implement is an error, never a silent pass.
    """
    annotations = {'$schema', '$id', 'title', 'description'}
    implemented = annotations | {'type', 'properties', 'required', 'additionalProperties', 'const',
                                 'minLength', 'maxLength', 'pattern', 'items'}
    unknown = set(schema) - implemented
    if unknown:
        return [f'{at}: schema keyword not implemented by this check: {sorted(unknown)}']
    kinds = {'object': dict, 'array': list, 'string': str}
    if 'type' in schema:
        require(schema['type'] in kinds, f'schema type not implemented: {schema["type"]}')
        if not isinstance(value, kinds[schema['type']]):
            return [f'{at}: expected {schema["type"]}']
    errors = []
    if 'const' in schema and value != schema['const']:
        errors.append(f'{at}: must equal {schema["const"]!r}')
    if isinstance(value, str):
        if len(value) < schema.get('minLength', 0) or len(value) > schema.get('maxLength', len(value)):
            errors.append(f'{at}: length out of range')
        # ECMA-262 `$` does not match before a final newline as Python's does; \Z keeps that meaning.
        pattern = schema.get('pattern', '')
        if pattern.endswith('$') and not pattern.endswith('\\$'):
            pattern = pattern[:-1] + r'\Z'
        if pattern and not re.search(pattern, value):
            errors.append(f'{at}: does not match {schema["pattern"]}')
    if isinstance(value, list) and 'items' in schema:
        for n, item in enumerate(value):
            errors += schema_errors(item, schema['items'], f'{at}[{n}]')
    if isinstance(value, dict):
        properties = schema.get('properties', {})
        errors += [f'{at}: missing required {name!r}' for name in schema.get('required', []) if name not in value]
        for name, item in value.items():
            if name in properties:
                errors += schema_errors(item, properties[name], f'{at}.{name}')
            elif schema.get('additionalProperties', True) is False:
                errors.append(f'{at}: unknown property {name!r}')
            elif isinstance(schema.get('additionalProperties'), dict):
                errors += schema_errors(item, schema['additionalProperties'], f'{at}.{name}')
    return errors


def json_keys(value) -> set[str]:
    """Every object key in a parsed JSON document, at any depth."""
    if isinstance(value, dict):
        return set(value).union(*(json_keys(v) for v in value.values()))
    if isinstance(value, list):
        return set().union(*(json_keys(v) for v in value))
    return set()


def inside(generated: dict[str, bytes], path: str, label: str) -> None:
    """A manifest path is relative, stays in the plugin and names something the plugin ships."""
    require(isinstance(path, str) and path and not path.startswith('/') and '\\' not in path
            and not urlsplit(path).scheme, f'{label}: path must be relative: {path!r}')
    parts = [part for part in path.split('/') if part not in ('', '.')]
    require(parts and '..' not in parts, f'{label}: path leaves the plugin: {path!r}')
    target = '/'.join(parts)
    require(target in generated or any(n.startswith(target + '/') for n in generated),
            f'{label}: path is missing from the plugin: {path!r}')
ORIGINAL_HASHES = {
    'Claude_Code_Craft_Native_MCP_Project_Plan.md':
        'fabea9691589f563c6f9f7a8df89d2d8b835ea933315ad4d6c1ad5b8dfd0cbc1',
    'Crafting_Apps_CLI_MCP_Integration_Reference.md':
        '3f0ec5724b801db503d10947c2e06c5a0c79e68f0996cb7684f10a77ef92f45c',
}


def local_links(files: dict[str, bytes]) -> list[str]:
    """Validate file targets, not remote URLs or Markdown renderer anchor rules."""
    checked = []
    for name, data in sorted(files.items()):
        if not name.endswith('.md'):
            continue
        lines = data.decode('utf-8').splitlines()
        prose = []
        fence = None
        for line in lines:
            if line.lstrip().startswith(('```', '~~~')):
                marker = line.lstrip()[:3]
                fence = None if fence == marker else marker
                continue
            if fence is None:
                prose.append(line)
        for target in re.findall(r'\[[^\]\n]+\]\(([^\s)]+)(?:[^)]*)\)', '\n'.join(prose)):
            parsed = urlsplit(target.strip('<>'))
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            path = unquote(parsed.path)
            require(not path.startswith('/') and '\\' not in path, f'{name}: nonportable link {target}')
            parts = list(PurePosixPath(name).parent.parts)
            for part in path.split('/'):
                if part in ('', '.'):
                    continue
                if part == '..':
                    require(bool(parts), f'{name}: link escapes package: {target}')
                    parts.pop()
                else:
                    parts.append(part)
            resolved = '/'.join(parts)
            require(resolved in files or any(n.startswith(resolved.rstrip('/') + '/') for n in files),
                    f'{name}: missing local link {target}')
            checked.append(name + ' -> ' + resolved)
    return checked


def run_scripts(text: str) -> list[tuple[int, str]]:
    """(line, text) of every run: value, inline or block scalar, in a workflow without a YAML parser."""
    lines = text.splitlines()
    found = []
    for n, line in enumerate(lines, 1):
        m = re.match(r'(\s*(?:-\s+)?)run:(?:\s+(.*))?$', line)
        if not m:
            continue
        value = (m.group(2) or '').strip()
        found.append((n, value))
        if value[:1] in '|>':
            indent = len(m.group(1))
            for k in range(n, len(lines)):
                body = lines[k]
                if body.strip() and len(body) - len(body.lstrip(' ')) <= indent:
                    break
                found.append((k + 1, body))
    return found


def trigger_problems(text: str) -> list[str]:
    """Events beyond workflow_dispatch and a tag push in a workflow's top-level on: block, read without a YAML parser.

    CI runs on the maintainer's machine (make ci, make security, the git hooks), so a branch push, pull request,
    schedule or any other event would only spend GitHub-hosted minutes on what those gates already ran."""
    lines = text.splitlines()
    start = next((n for n, line in enumerate(lines) if re.match(r'''(on|'on'|"on")\s*:''', line)), None)
    if start is None:
        return ['no top-level on: block']
    inline = lines[start].split(':', 1)[1].split('#', 1)[0].strip()
    block = []
    for line in lines[start + 1:]:
        if line.strip() and not line[0].isspace() and not line.startswith('#'):
            break
        if line.strip() and not line.lstrip().startswith('#'):
            block.append(line)
    events: dict[str, list[str]] = {}
    if inline:
        # on: workflow_dispatch, on: [push, workflow_dispatch]; a flow mapping is refused rather than half-read.
        if inline.startswith('{'):
            return ['on: written as a flow mapping; write it as a block']
        events = {e.strip().strip('\'"'): [] for e in inline.strip('[]').split(',') if e.strip()}
    elif block:
        indent = len(block[0]) - len(block[0].lstrip())
        current = None
        for line in block:
            depth = len(line) - len(line.lstrip())
            if depth <= indent:
                key, _, value = line.strip().removeprefix('- ').partition(':')
                current = key.strip().strip('\'"')
                events[current] = [value.strip()] if value.strip() else []
            elif current is not None:
                events[current].append(line)
    why = 'CI runs locally; a workflow starts only on workflow_dispatch or a pushed v* tag'
    problems = []
    for event, body in sorted(events.items()):
        if event == 'workflow_dispatch':
            continue
        if event == 'push' and body and not body[0].startswith(('{', '[')):
            top = min(len(b) - len(b.lstrip()) for b in body)
            keys = {b.strip().partition(':')[0] for b in body if len(b) - len(b.lstrip()) == top}
            if keys == {'tags'}:
                continue
        problems.append(f'{event} trigger beyond tags ({why})' if event == 'push' else f'{event} trigger ({why})')
    return problems or ([] if events else ['empty on: block'])


def workflow_problems(text: str) -> list[str]:
    """The GitHub Actions rules every workflow here keeps, named by the attack each one closes."""
    problems = [f'action not pinned to a full commit: {x}' for x in re.findall(r'uses:\s*(\S+)', text)
                if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+@[0-9a-f]{40}', x)]
    problems += [f'{word} ({why})' for word, why in (
        ('pull_request_target', 'fork code with a write token'), ('workflow_run', 'privileged run after untrusted code'),
        ('self-hosted', 'fork jobs on a persistent host'), ('write-all', 'unscoped token'), ('secrets.', 'repository secrets'),
        ('actions/cache', 'cache shared with untrusted branches')) if word in text]
    if not re.search(r'^permissions:', text, re.M):
        problems.append('no top-level permissions (the token would get the repository default)')
    if not re.search(r'^concurrency:', text, re.M):
        problems.append('no top-level concurrency group (two release runs could overlap)')
    problems += trigger_problems(text)
    # ${{ }} expands into the script text before the shell starts; values reach a script through env: instead.
    problems += [f'${{{{ }}}} inside a run script on line {n}' for n, line in run_scripts(text) if '${{' in line]
    return problems


def check() -> dict:
    files = source_map()
    names = set(files)
    manifest = allowlist()
    checks = []
    parsed_counts = {'python': 0, 'json': 0, 'toml': 0}
    for name, data in sorted(files.items()):
        if name.endswith('.py'):
            ast.parse(data, filename=name)
            parsed_counts['python'] += 1
        elif name.endswith('.json'):
            parse_json(data)
            parsed_counts['json'] += 1
        elif name.endswith('.toml'):
            tomllib.loads(data.decode('utf-8'))
            parsed_counts['toml'] += 1
        else:
            continue
        checks.append('parse:' + name)
    require(manifest['source'] == sorted(manifest['source']) and manifest['plugin'] == sorted(manifest['plugin']),
            'packaging allowlists must be sorted')
    checks.append('sorted-explicit-allowlists')
    p = project()
    catalog = load_catalog()
    require(set(catalog) == set(APP_IDS), 'expected every native app')
    checks.append('native-apps-exact-reviewed-flags')
    # A card that documents the open-window route (`--when-closed`) means the pinned `mcp` can leave the
    # launch roots for the person's window; only `--headless` keeps the catalog's launch out of it.
    windowed = sorted(app for app in APP_IDS
                      if '--when-closed' in files[f'skills/craft/references/apps/{app}.md'].decode('utf-8')
                      and '--headless' not in catalog[app]['args'])
    require(not windowed, f'{", ".join(windowed)}: the card documents the open-window route (--when-closed) '
                          'but the catalog launches it without --headless')
    require(set(HEADLESS_SINCE) <= HEADLESS, 'HEADLESS_SINCE names an app the catalog does not launch with --headless')
    # The ceiling stands in for --headless only while the pinned `mcp` refuses that flag; once the launch has it, it goes.
    require(not set(WINDOWLESS_THROUGH) & HEADLESS, 'WINDOWLESS_THROUGH names an app the catalog already launches with --headless')
    checks.append('open-window-apps-launch-headless')
    for name, data in templates(catalog).items():
        require(files['config/' + name] == data, f'launch template drift: {name}')
        checks.append('template:' + name)
    releases = load_releases()
    require(files['config/releases.json'] == encoded(releases),
            'config/releases.json must be canonical JSON; regenerate it with scripts/refresh_releases.py')
    for app, row in releases['apps'].items():
        for asset in row['assets'].values():
            require(asset['name'].startswith(app + '-'), f'{app}: manifest asset belongs to another app')
    checks.append('release-manifest-reviewed-pins-three-platforms')
    # A pin before the release that takes the launch flags would refuse them or, like SoundCraft before 0.7.0 and AniCraft
    # before 0.3.0, run without its roots; preflight refuses it at setup, and the manifest must not offer it.
    early = sorted(app for app, row in releases['apps'].items()
                   if not (honours_roots(app, row['version']) and takes_headless(app, row['version'])))
    require(not early, f'{", ".join(early)}: pinned before the release that takes the catalog launch flags (ROOTS_SINCE, HEADLESS_SINCE)')
    checks.append('release-manifest-pins-take-the-launch-flags')
    # A pin past an app's reviewed windowless release would launch an `mcp` that can reach the person's open window.
    past = sorted(app for app, row in releases['apps'].items() if not windowless(app, row['version']))
    require(not past, f'{", ".join(past)}: pinned past the last release reviewed without an open-window route (WINDOWLESS_THROUGH); '
                      'the launch needs --headless in a reviewed catalog change first')
    checks.append('release-manifest-pins-no-open-window-route')
    # The trust root is reviewed code here, not data a refresh pull request could rewrite along with matching signatures.
    identity = r'^https://github\.com/' + re.escape(p['repository']) + r'/\.github/workflows/releases\.yml@refs/heads/main$'
    require(releases['signers']['sigstore_identity_regexp'] == identity and releases['signers']['apple_team_id'] == APPLE_TEAM,
            f'release signers must be this repository\'s release workflow on main and the Apple team {APPLE_TEAM}')
    checks.append('release-signers-pinned-to-this-repository')
    # The probe SDK installs only from this lock with --require-hashes, so every pin must carry a hash.
    lock_text = files['requirements-probe.lock'].decode('utf-8')
    pinned = [b for b in re.split(r'\n(?=[A-Za-z0-9_.-]+==)', lock_text) if re.match(r'[A-Za-z0-9_.-]+==', b)]
    require(pinned and all('--hash=sha256:' in b for b in pinned), 'every pinned probe dependency needs a SHA-256 hash')
    require(any(b.startswith(f'mcp=={SDK_VERSION} ') for b in pinned) and f'mcp=={SDK_VERSION}' in files['requirements-probe.txt'].decode('utf-8'),
            'requirements-probe.txt, requirements-probe.lock and the probe SDK_VERSION must name the same mcp release')
    checks.append('probe-sdk-hash-locked')
    signatures = load_signatures(releases=releases)
    require(files['config/signatures.json'] == encoded(signatures), 'config/signatures.json must be canonical JSON; regenerate it with scripts/sign_releases.py')
    checks.append('signature-store-matches-manifest')
    refresh = files['.github/workflows/releases.yml'].decode('utf-8')
    uses = re.findall(r'uses:\s*(\S+)', refresh)
    require(uses and all(re.fullmatch(r'[a-z-]+/[a-z-]+@[0-9a-f]{40}', x) for x in uses), 'release workflow actions must be full-commit pinned')
    require('persist-credentials: false' in refresh and 'id-token: write' in refresh, 'release workflow must not persist credentials and must request an OIDC token for keyless signing')
    require('pull_request_target' not in refresh and 'write-all' not in refresh and 'secrets.' not in refresh, 'release workflow must stay on github.token with scoped permissions')
    require('cosign-release:' in refresh and 'bot/releases' in refresh, 'release workflow must pin cosign and publish through the bot/releases pull request')
    require('--match-head-commit' in refresh and 'isCrossRepository' in refresh,
            'release workflow must merge only the verified commit of a same-repository pull request')
    verify_section = refresh[refresh.index('verify:'):refresh.index('merge:')]
    require('--trust-upstream-sums' not in verify_section, 'release verification must not fall back to checksum-only trust')
    require(0 <= verify_section.index('scripts/check_bundles.py') < verify_section.index('storytold.py setup'),
            'release verification must assert complete Sigstore bundles before running setup')
    checks.append('release-verification-strict-provenance-after-bundle-check')
    # A job holding the write token runs no repository code: the release files are built read-only from the
    # merged commit, and the one step that creates the release checks and attaches them.
    _, found, body = refresh.partition('\njobs:\n')
    jobs = dict(re.findall(r'^  ([a-z-]+):\n((?:(?:    .*)?\n)*)', body, re.M))
    require(found and {'refresh', 'publish', 'verify', 'merge', 'assets', 'release'} <= set(jobs),
            'release workflow jobs missing (or the file lost its LF line endings, which .gitattributes sets)')
    for name, body in sorted(jobs.items()):
        if 'contents: write' in body:
            require(not re.search(r'\bpython\b|scripts/', body),
                    f'release workflow job {name} holds the write token and must run no repository code')
    require('contents: read' in jobs['assets'] and 'contents: write' not in jobs['assets']
            and all(f'scripts/build.py {kind}' in jobs['assets'] for kind in ('dist', 'source', 'dsh')),
            'release files are built read-only from the merged commit')
    require('actions/checkout' not in jobs['release'] and 'sha256sum -c' in jobs['release'] and '--latest "$@"' in jobs['release'],
            'the release job checks the built files and publishes them with the release')
    checks.append('release-files-built-read-only-and-attached')
    for filename, expected in ORIGINAL_HASHES.items():
        require(digest(files['docs/sources/' + filename]) == expected, 'supplied source modified: ' + filename)
        checks.append('source-sha256:' + filename)
    for path in ('.claude-plugin/marketplace.json', '.agents/plugins/marketplace.json', '.cursor-plugin/marketplace.json'):
        value = parse_json(files[path])
        require(value['name'] == p['marketplace'], 'marketplace identity drift')
        entries = value['plugins']
        require(len(entries) == 1 and entries[0]['name'] == p['name'], 'plugin identity drift')
        source = entries[0]['source']
        require((source if isinstance(source, str) else source['path']) == './plugins/storytold',
                'marketplaces must use the same generated runtime')
        require(entries[0].get('description', p['description']) == p['description'],
                'marketplace plugin description must match packaging/project.json')
        checks.append('marketplace:' + path)
    readme = files['README.md'].decode('utf-8')
    plugin_id = p['name'] + '@' + p['marketplace']
    for command in ('claude plugin marketplace add https://github.com/' + p['repository'],
                    'claude plugin install ' + plugin_id,
                    'codex plugin marketplace add ' + p['repository'],
                    'codex plugin add ' + plugin_id):
        require(command in readme, 'README install command drift: ' + command)
    checks.append('readme-install-commands-plugin@marketplace')
    for name in INSTALL_SECTIONS:
        installation_section(name, files[name].decode('utf-8'), p)
        checks.append('readme-installation-host-order:' + name)
    for script in sorted(set(re.findall(r'\bscripts/[A-Za-z0-9_]+\.py\b', files['Makefile'].decode('utf-8')))):
        require(script in names, 'Makefile references a missing script: ' + script)
    checks.append('makefile-script-references')
    # The release workflow's bump writes each new section right after this preamble and refuses any other head,
    # so a hand edit would surface only in the next refresh run; refuse it here instead.
    require(files['CHANGELOG.md'].decode('utf-8').startswith(CHANGELOG_HEAD),
            'CHANGELOG.md must open with the preamble scripts/bump_release.py writes after (HEAD)')
    checks.append('changelog-preamble')
    require(not any(PurePosixPath(n).name in ('.mcp.json', 'mcp.json', 'mcp_config.json') for n in names),
            'inactive examples only before native proof')
    # VS Code installs the portable plugin; chat.agentSkillsLocations is deprecated and served only the
    # Local harness, so no workspace file (settings, mcp.json) is kept for VS Code.
    require(not any(n.startswith('.vscode/') for n in names), 'no VS Code workspace file; VS Code installs the plugin')
    require(not any('chat.agentSkillsLocations' in json_keys(parse_json(files[n])) for n in names if n.endswith('.json')),
            'chat.agentSkillsLocations is deprecated; do not configure it')
    # Workspace adapters only point a host at the canonical Skill: no server registration, approvals or copied text.
    windsurf = sorted(n for n in names if n.startswith('.windsurf/'))
    require(windsurf == ['.windsurf/rules/craft.md', '.windsurf/workflows/craft.md'],
            'one Windsurf rule and one workflow for the one craft Skill')
    for name, limit in zip(windsurf, (20, 15)):
        text = files[name].decode('utf-8')
        require(text.startswith('---\n') and 'skills/craft/SKILL.md' in text and len(text.splitlines()) <= limit,
                f'{name} must stay a pointer of at most {limit} lines to skills/craft/SKILL.md')
    require(files['.windsurf/rules/craft.md'].startswith(b'---\ntrigger: model_decision\n'),
            'the Windsurf rule loads on model decision, never always')
    checks.append('workspace-adapters-point-at-canonical-skill')
    skills = [n for n in names if n.startswith('skills/') and n.endswith('/SKILL.md')]
    require(skills == ['skills/craft/SKILL.md'], 'one canonical craft Skill required')
    skill = files[skills[0]].decode('utf-8')
    require(skill.startswith('---\nname: craft\n') and '\ndescription: ' in skill, 'Skill metadata drift')
    front = dict(line.partition(': ')[::2] for line in skill.split('\n---\n', 1)[0].splitlines()[1:])
    require(re.fullmatch(SKILL_NAME, front['name']) and front['name'] == PurePosixPath(skills[0]).parent.name
            and 0 < len(front['description']) <= 1024,
            'Skill name must match its folder and the Agent Skills name rule; description 1 to 1024 characters')
    require('allowed-tools:' not in skill and 'hooks:' not in skill, 'Skill must not grant execution privileges')
    require(len(skill) < 10000, 'Skill entry must stay compact; use on-demand references')
    cards = {PurePosixPath(n).stem for n in names if n.startswith('skills/craft/references/apps/') and n.endswith('.md')}
    require(cards == set(APP_IDS), 'one app card per catalog app required')
    checks += ['one-compact-skill-no-auto-grants', 'on-demand-app-cards', 'no-active-native-config']
    scenarios = parse_json(files['tests/native/acceptance.json'])['scenarios']
    require(len(scenarios) == len(APP_IDS) + 2 and len({s['id'] for s in scenarios}) == len(scenarios),
            'one unique native scenario per app and two handoffs required')
    require({s['app'] for s in scenarios if 'app' in s} == set(APP_IDS), 'scenario app coverage incomplete')
    require(all(s['status'] == 'not_run' and len(s['required_evidence']) >= 5 for s in scenarios),
            'scenario definitions are not execution evidence')
    checks.append('native-scenarios-remain-unexecuted-definitions')
    # CI runs locally (make ci, make security, the git hooks); GitHub runs only the release workflow, on demand.
    # Dependabot would open pull requests whose checks no longer run anywhere but here.
    require(not any(n.startswith('.github/') and PurePosixPath(n).stem == 'dependabot' for n in names),
            'no Dependabot configuration: dependency and vulnerability checks run locally (make security)')
    checks.append('ci-runs-locally-no-dependabot')
    # No YAML parser in the standard library: catch the one slip that broke the former ci.yml on GitHub
    # (a plain `run:` value containing ": " is read as a mapping and the whole workflow fails to load).
    for name in sorted(n for n in files if n.startswith('.github/workflows/')):
        bad = [n for n, line in enumerate(files[name].decode('utf-8').splitlines(), 1)
               if (m := re.match(r'\s*(?:-\s+)?run:\s+(\S.*)$', line)) and m.group(1)[0] not in '"\'|>' and re.search(r':(\s|$)', m.group(1))]
        require(not bad, f'{name}: quote the run value on line(s) {bad}; an unquoted ": " makes the workflow unparseable')
    checks.append('workflow-run-values-parse')
    for name in sorted(n for n in files if n.startswith('.github/workflows/')):
        problems = workflow_problems(files[name].decode('utf-8'))
        require(not problems, f'{name}: ' + '; '.join(problems))
    checks.append('every-workflow-pinned-scoped-no-template-injection')
    source_links = local_links(files)
    generated = render()
    plugin_links = local_links(generated)
    require(not any(n.startswith(('tests/', 'scripts/')) for n in generated), 'developer tests/tools must not enter plugin')
    require('storytold_tools/build.py' not in generated, 'maintenance builder is source-only')
    require('LICENSE' in names and 'LICENSE' in generated, 'LICENSE must ship in source and plugin')
    checks.append('license-file-in-source-and-plugin')
    root = parse_json(generated['plugin.json'])
    url = 'https://github.com/' + p['repository']
    require(root['author'] == {'name': 'devsolux'} and root['homepage'] == url and root['repository'] == url,
            'portable manifest author, homepage and repository drift')
    manifests = ('plugin.json', '.claude-plugin/plugin.json', '.cursor-plugin/plugin.json', 'package.json')
    for name in manifests:
        value = parse_json(generated[name])
        require(value['name'] == p['name'] and value['version'] == p['version'] and value['license'] == p['license']
                and value['description'] == p['description'], 'manifest identity/version/license/description drift')
        for field in IDENTITY_FIELDS:
            require(value.get(field, root[field]) == root[field], f'{name}: {field} differs from plugin.json')
        require(not {'mcpServers', 'mcp', 'hooks', 'agents', 'commands', 'rules', 'scripts'} & set(value),
                'no active native registration, hooks, rules, agents, commands or scripts in a default manifest')
        checks.append('generated-manifest:' + name)
    # Default discovery activates these on some host whether or not a manifest names them; a reverse-domain
    # folder (com.github.copilot/, com.google.antigravity/) loads that client's agents, rules, hooks or MCP fields.
    namespace = r'[a-z][a-z0-9-]*(\.[a-z0-9-]+)+'
    require(not any(PurePosixPath(n).name in ('.mcp.json', 'mcp.json', 'mcp_config.json', 'hooks.json')
                    or n.split('/')[0] in ('agents', 'commands', 'hooks', 'rules')
                    or ('/' in n and re.fullmatch(namespace, n.split('/')[0])) for n in generated),
            'no host may discover an MCP server, hook, rule, agent or command in the plugin')
    checks.append('no-default-discovered-servers-hooks-rules')
    # One portable manifest, validated offline against the pinned official schema.
    require(digest(files[PORTABLE_SCHEMA]) == PORTABLE_SCHEMA_SHA256, 'pinned Agent Plugins schema modified: ' + PORTABLE_SCHEMA)
    schema = parse_json(files[PORTABLE_SCHEMA])
    require(schema['$id'] == AGENT_PLUGINS_SCHEMA == schema['properties']['$schema']['const'],
            'the pinned schema must be the one plugin.json declares')
    errors = schema_errors(root, schema)
    require(not errors, 'plugin.json fails the Agent Plugins 1.0.0 schema: ' + '; '.join(errors))
    require(root['$schema'] == AGENT_PLUGINS_SCHEMA, 'plugin.json must declare the Agent Plugins 1.0.0 $schema')
    checks.append('portable-manifest-pinned-schema')
    require(not any(n.split('/')[0] in LEGACY_MANIFEST_DIRS for n in generated),
            'no legacy or overlay manifest (.plugin/, .antigravity-plugin/, .codex-plugin/) may shadow plugin.json')
    checks.append('no-legacy-or-overlay-manifests')
    cursor = parse_json(generated['.cursor-plugin/plugin.json'])
    require(set(cursor) == CURSOR_KEYS, 'Cursor manifest adds only the logo and the shared Skill path')
    cursor_skills = sorted(n for n in generated if n.startswith('skills/') and n.endswith('/SKILL.md'))
    require(cursor['skills'] == './skills/' and cursor_skills == ['skills/craft/SKILL.md'],
            'Cursor manifest must load the one craft Skill')
    checks.append('cursor-manifest-shared-skill-only')
    interface = parse_json(generated['plugin.json'])['extensions']['com.openai']['interface']
    for field, limit in INTERFACE_LIMITS.items():
        require(0 < len(interface[field]) <= limit, f'OpenAI interface {field} must be 1 to {limit} characters')
    require(len(interface.get('capabilities', [])) <= 20 and all(0 < len(c) <= 120 for c in interface.get('capabilities', [])),
            'OpenAI interface capabilities: at most 20 of at most 120 characters')
    checks.append('openai-interface-listing-limits')
    package_json = parse_json(generated['package.json'])
    for icon in (parse_json(generated['.claude-plugin/plugin.json'])['icon'], cursor['logo'],
                 interface['composerIcon'], interface['logo'], package_json['icon']):
        inside(generated, icon, 'manifest icon')
        require(icon.startswith('./assets/') and generated.get(icon[2:], b'').startswith(b'\x89PNG\r\n\x1a\n'),
                'manifest icon must be a PNG the plugin ships: ' + icon)
    inside(generated, cursor['skills'], 'Cursor skills')
    checks.append('manifest-paths-relative-inside-and-shipped')
    # Portable hosts (Antigravity, Copilot CLI, VS Code) load skills only from skills/<name>/SKILL.md, one level deep.
    portable_skills = sorted(n for n in generated if re.fullmatch(r'skills/[^/]+/SKILL\.md', n))
    require(portable_skills == ['skills/craft/SKILL.md'] and re.fullmatch(KEBAB_NAME, root['name']),
            'portable hosts need skills/craft/SKILL.md and a kebab-case plugin name')
    checks.append('portable-route-skills-and-name')
    # DeepSeek Harness: a declarative bundle; its one row mounts skills/ with DSH's in-box provider.
    require(set(package_json) == DSH_PACKAGE_KEYS and package_json['private'] is True,
            'DSH package.json: identity, icon, engines and the bundle only; no code, scripts or dependencies')
    require(package_json['dsh'] == {'bundle': {'patch': './' + DSH_PATCH}} and package_json['engines'] == {'dsh': DSH_COMPATIBILITY},
            'DSH bundle must declare its patch and the reviewed engines.dsh range')
    inside(generated, package_json['dsh']['bundle']['patch'], 'DSH bundle patch')
    patch = generated[DSH_PATCH]
    require(patch == dsh_patch(p['name']), 'DSH patch drift; it is generated from the package name only')
    lines = [line for line in patch.decode('utf-8').splitlines() if line.strip() and not line.lstrip().startswith('#')]
    rows = [line.strip() for line in lines]
    require([line for line in lines if line.startswith('- ')] == ['- insert:']
            and [r for r in rows if r.startswith(('- id:', 'id:'))] == [f"- id: {p['name']}-skills"]
            and [r for r in rows if r.startswith(('- name:', 'name:'))] == [f"name: '{DSH_SKILL_PROVIDER}'"],
            'DSH patch inserts exactly one row and targets none')
    require('includeDefaultRoots: false' in rows and not any(w in r.lower() for r in rows for w in ('mcp', 'hook', 'disabled')),
            'DSH patch must not rescan default roots, add a server or hook, or toggle another row')
    require(f".resolve('{p['name']}/package.json')" in patch.decode('utf-8'), 'DSH patch must resolve its own package')
    checks.append('dsh-bundle-declarative-skill-mount')
    # Root plugin.json's com.openai extension replaces the .codex-plugin compatibility overlay (refused above).
    interface = parse_json(generated['plugin.json'])['extensions']['com.openai']['interface']
    require(interface['displayName'] == 'Storytold' and interface['developerName'] == 'devsolux',
            'OpenAI interface metadata missing from root plugin.json')
    checks.append('openai-extension-in-portable-manifest')
    checks += ['packaged-runtime-boundary', 'source-local-links', 'plugin-local-links']
    return {'schema_version': 1, 'status': 'passed', 'checks_passed': len(checks),
            'checks': checks, 'parsed_files': parsed_counts, 'canonical_files': len(files),
            'plugin_files': len(generated), 'local_links_checked': len(source_links) + len(plugin_links),
            'native_scenario_definitions': len(scenarios), 'native_scenarios_executed': 0,
            'remote_schema_validation': False, 'full_ci_yaml_validation': False}


def main() -> int:
    try:
        sys.stdout.buffer.write(encoded(check()))
        return 0
    except (OSError, ValueError, TypeError, KeyError, SyntaxError) as exc:
        print('storytold check: ' + str(exc), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
