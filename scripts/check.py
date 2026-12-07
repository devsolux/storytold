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
from storytold_tools.build import (ANTIGRAVITY_SCHEMA, DSH_COMPATIBILITY, DSH_PATCH, DSH_SKILL_PROVIDER, allowlist,
                                   dsh_patch, project, render, source_map)
from storytold_tools.catalog import APP_IDS, load_catalog, templates
from storytold_tools.probe import SDK_VERSION
from storytold_tools.releases import load_releases, load_signatures
from storytold_tools.common import ROOT, StorytoldError, digest, encoded, parse_json, require

APPLE_TEAM = 'DJ6XS33FX8'  # the ArtCraft team that notarizes every Craft macOS CLI (docs/source-ledger.md)
# Top-level properties of the Agent Plugins 1.0.0 plugin schema, which sets additionalProperties: false
# (read 2026-12-07; docs/source-ledger.md). Kept here because checks never fetch remote schemas.
AGENT_PLUGINS_KEYS = {'$schema', 'author', 'description', 'extensions', 'homepage', 'keywords', 'license',
                      'name', 'repository', 'version'}
CURSOR_KEYS = {'author', 'description', 'homepage', 'license', 'logo', 'name', 'repository', 'skills', 'version'}
# Top-level properties of Antigravity's plugin schema (https://antigravity.google/schemas/v1/plugin.json,
# additionalProperties: false, read 2026-12-07; docs/source-ledger.md).
ANTIGRAVITY_KEYS = {'$schema', 'name', 'displayName', 'display_name', 'description', 'version', 'disabled', 'logo',
                    'suggestedPrompts', 'suggested_prompts', 'skills', 'author', 'homepage', 'repository', 'license',
                    'keywords', 'extensions', 'source', 'sourcePath', 'source_path'}
ANTIGRAVITY_OVERLAY_KEYS = {'$schema', 'author', 'description', 'displayName', 'homepage', 'keywords', 'license', 'logo',
                            'name', 'repository', 'version'}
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
            and all(f'scripts/build.py {kind}' in jobs['assets'] for kind in ('plugin', 'source', 'dsh')),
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
    require(not any(PurePosixPath(n).name in ('.mcp.json', 'mcp.json', 'mcp_config.json') for n in names),
            'inactive examples only before native proof')
    # Workspace adapters only point a host at the canonical Skill: no server registration, approvals or copied text.
    require(parse_json(files['.vscode/settings.json']) == {'chat.agentSkillsLocations': {'skills': True}},
            '.vscode/settings.json may only map the canonical skills/ folder')
    require(not any(n.startswith('.vscode/') for n in names - {'.vscode/settings.json'}),
            'no other VS Code workspace file (no .vscode/mcp.json) before native proof')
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
    workflow = files['.github/workflows/ci.yml'].decode('utf-8')
    uses = re.findall(r'uses:\s*(\S+)', workflow)
    require(len(uses) == 4 and all(re.fullmatch(r'actions/[a-z-]+@[0-9a-f]{40}', x) for x in uses),
            'CI actions must be full-commit pinned')
    require('contents: read' in workflow and 'persist-credentials: false' in workflow,
            'CI must retain read-only repository authority')
    require('pull_request_target' not in workflow and 'write-all' not in workflow and 'secrets.' not in workflow,
            'CI must not acquire publishing/secrets authority')
    checks.append('ci-policy-subset-pinned-read-only-no-secrets')
    # No YAML parser in the standard library: catch the one slip that broke ci.yml on GitHub
    # (a plain `run:` value containing ": " is read as a mapping and the whole workflow fails to load).
    for name in ('.github/workflows/ci.yml', '.github/workflows/releases.yml'):
        bad = [n for n, line in enumerate(files[name].decode('utf-8').splitlines(), 1)
               if (m := re.match(r'\s*(?:-\s+)?run:\s+(\S.*)$', line)) and m.group(1)[0] not in '"\'|>' and re.search(r':(\s|$)', m.group(1))]
        require(not bad, f'{name}: quote the run value on line(s) {bad}; an unquoted ": " makes the workflow unparseable')
    checks.append('workflow-run-values-parse')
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
    manifests = ('plugin.json', '.plugin/plugin.json', '.claude-plugin/plugin.json', '.cursor-plugin/plugin.json',
                 '.antigravity-plugin/plugin.json', 'package.json')
    for name in manifests:
        value = parse_json(generated[name])
        require(value['name'] == p['name'] and value['version'] == p['version'] and value['license'] == p['license']
                and value['description'] == p['description'], 'manifest identity/version/license/description drift')
        for field in IDENTITY_FIELDS:
            require(value.get(field, root[field]) == root[field], f'{name}: {field} differs from plugin.json')
        require(not {'mcpServers', 'mcp', 'hooks', 'agents', 'commands', 'rules', 'scripts'} & set(value),
                'no active native registration, hooks, rules, agents, commands or scripts in a default manifest')
        checks.append('generated-manifest:' + name)
    # Default discovery activates these on some host whether or not a manifest names them.
    require(not any(PurePosixPath(n).name in ('.mcp.json', 'mcp.json', 'mcp_config.json', 'hooks.json')
                    or n.split('/')[0] in ('agents', 'commands', 'hooks', 'rules') for n in generated),
            'no host may discover an MCP server, hook, rule, agent or command in the plugin')
    checks.append('no-default-discovered-servers-hooks-rules')
    require(set(parse_json(generated['plugin.json'])) <= AGENT_PLUGINS_KEYS,
            'plugin.json has a top-level key the Agent Plugins 1.0.0 schema refuses')
    require(generated['.plugin/plugin.json'] == generated['plugin.json'],
            '.plugin/plugin.json must be the portable manifest byte for byte')
    checks.append('portable-manifest-at-both-locations')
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
    antigravity = parse_json(generated['.antigravity-plugin/plugin.json'])
    package_json = parse_json(generated['package.json'])
    for icon in (parse_json(generated['.claude-plugin/plugin.json'])['icon'], cursor['logo'],
                 interface['composerIcon'], interface['logo'], antigravity['logo'], package_json['icon']):
        inside(generated, icon, 'manifest icon')
        require(icon.startswith('./assets/') and generated.get(icon[2:], b'').startswith(b'\x89PNG\r\n\x1a\n'),
                'manifest icon must be a PNG the plugin ships: ' + icon)
    inside(generated, cursor['skills'], 'Cursor skills')
    checks.append('manifest-paths-relative-inside-and-shipped')
    # Antigravity: its own schema, documented precedence over plugin.json, shared components at the root.
    require([n for n in generated if n.startswith('.antigravity-plugin/')] == ['.antigravity-plugin/plugin.json'],
            'the Antigravity overlay is one manifest; skills and other components stay at the plugin root')
    require(set(antigravity) == ANTIGRAVITY_OVERLAY_KEYS and antigravity['$schema'] == ANTIGRAVITY_SCHEMA,
            'Antigravity overlay: its own schema URL and only identity, displayName and logo')
    require(set(root) <= ANTIGRAVITY_KEYS, 'plugin.json, the Antigravity fallback, has a key its schema refuses')
    require(re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', antigravity['name']) and antigravity['displayName'] == interface['displayName'],
            'Antigravity name must be kebab-case and displayName the shared display name')
    require(any(n.startswith('skills/') and n.endswith('/SKILL.md') for n in generated), 'Antigravity loads skills/ by default')
    checks.append('antigravity-overlay-own-schema-shared-skills')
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
    # Root plugin.json's com.openai extension replaces the .codex-plugin compatibility overlay.
    require(not any(n.startswith('.codex-plugin/') for n in generated), 'legacy .codex-plugin overlay must not ship')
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
