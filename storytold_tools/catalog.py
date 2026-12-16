"""One reviewed launch catalog, never a duplicate native tool registry."""
from __future__ import annotations
from pathlib import Path
import os
import platform
import re
from .common import ROOT, absolute, acl_writers, directory, within, encoded, digest, keys, load_json, require, sha, snapshot, text

APP_IDS = ('photocraft','vectorcraft','filmcraft','lightcraft','pdfcraft','effectcraft',
           'designcraft','gridcraft','wordcraft','deckcraft','cadcraft','soundcraft','figcraft',
           'materialcraft','texturecraft','anicraft')
ROOTED = {'photocraft','vectorcraft','effectcraft','wordcraft','soundcraft','deckcraft','designcraft','figcraft','pdfcraft',
          'materialcraft','texturecraft','anicraft'}
# Releases before these lack the root flags: SoundCraft's and AniCraft's ignore unknown `mcp` flags and
# would run unconfined, the others refuse them and would not start. Either way the pin must move first.
ROOTS_SINCE = {'soundcraft': (0,7,0), 'deckcraft': (0,8,0), 'designcraft': (0,9,0), 'figcraft': (0,7,0), 'pdfcraft': (0,9,0),
               'anicraft': (0,3,0)}
# Without `--headless` these apps send each tool call to the person's open window, where the app's
# agent folders or the person's own library apply instead of the launch roots, whenever the suite's
# AI-MCP flag and the Launcher (or the app's own setting) let agents in. VectorCraft was launched
# headless from the start; LightCraft's `mcp` has taken the flag since 0.1.0.
HEADLESS = frozenset({'vectorcraft','figcraft','photocraft','texturecraft','wordcraft','materialcraft','lightcraft'})
# The first release whose `mcp` accepts `--headless`; an older one refuses the unknown flag and would not start.
HEADLESS_SINCE = {'figcraft': (0,19,0), 'photocraft': (0,24,0), 'texturecraft': (0,7,0), 'wordcraft': (0,20,2), 'materialcraft': (0,5,0)}
# The newest reviewed release of an app launched without `--headless` whose `mcp`, given the catalog's launch, has no
# open-window route while the app's main branch already sends that launch to the person's open window once agents are
# let in: AniCraft (0.3.0 refuses --headless as unknown), FilmCraft, GridCraft and CadCraft (plain `mcp`), and PdfCraft,
# EffectCraft and DesignCraft (their roots do not keep them out of the window). SoundCraft's and DeckCraft's main keep a
# launch with roots headless, so their pins move as before. A newer pin waits for the reviewed change that adds
# `--headless` (HEADLESS, HEADLESS_SINCE) and drops its entry here: until then it is held back, never launched.
WINDOWLESS_THROUGH = {'anicraft': (0,3,0), 'filmcraft': (0,21,1), 'pdfcraft': (0,23,2), 'effectcraft': (0,26,0),
                      'gridcraft': (0,20,0), 'designcraft': (0,22,0), 'cadcraft': (0,21,0)}

def released_since(label: str, minimum: tuple[int,int,int] | None) -> bool:
    """Whether a lock label names a release at or after `minimum` (always true without one); unreadable labels fail closed."""
    if minimum is None: return True
    m=re.match(r'v?(\d+)\.(\d+)\.(\d+)(?=$|[ (])', label, re.ASCII) if isinstance(label, str) else None
    return m is not None and tuple(map(int,m.groups()))>=minimum

def honours_roots(app: str, label: str) -> bool:
    """Whether a lock label names a release that applies the catalog's root flags (always true outside ROOTS_SINCE)."""
    return released_since(label, ROOTS_SINCE.get(app))

def takes_headless(app: str, label: str) -> bool:
    """Whether a lock label names a release whose `mcp` accepts the catalog's `--headless` (always true outside HEADLESS_SINCE)."""
    return released_since(label, HEADLESS_SINCE.get(app))

def windowless(app: str, label: str) -> bool:
    """Whether a lock label names a release reviewed as having no open-window route (always true outside WINDOWLESS_THROUGH)."""
    newest = WINDOWLESS_THROUGH.get(app)
    if newest is None: return True
    # Fail closed: an unreadable label might name a release with the route; `released_since` reads it the same way.
    return released_since(label, (0,0,0)) and not released_since(label, (*newest[:2], newest[2]+1))

def launchable(app: str, label: str) -> bool:
    """Whether the catalog's launch flags all work with the release a lock label names; preflight refuses the rest."""
    return honours_roots(app, label) and takes_headless(app, label) and windowless(app, label)

def load_catalog(root: Path = ROOT) -> dict[str, dict]:
    raw = keys(load_json(root/'config/apps.json'), {'schema_version','basis','apps'}, label='catalog')
    require(type(raw['schema_version']) is int and raw['schema_version']==1, 'unsupported catalog version')
    require(isinstance(raw['apps'], list), 'catalog apps must be a list')
    result = {}
    for row in raw['apps']:
        keys(row, {'id','name','purpose','executable','confinement','args','repository','documentation'}, label='app')
        app = row['id']; require(app in APP_IDS and app not in result, 'unknown/duplicate app')
        require(row['executable']==app+'-cli', 'unexpected native executable')
        require(row['repository']=='https://github.com/storytold/'+app, 'unexpected upstream repository')
        for field in ('name','purpose','documentation'): text(row[field], field, 2048)
        require(row['confinement']==('read_write' if app in ROOTED else 'os_only'), 'unexpected root policy')
        # Integration flags, not engine commands. Keep the authorized native mode exact.
        expected = ['mcp']
        if app in HEADLESS: expected += ['--headless']
        # MaterialCraft keeps the short spelling it was reviewed with (the --automation-* aliases exist since 0.2.0);
        # TextureCraft takes both and uses the suite's. Switching spelling is a reviewed catalog change.
        if app=='materialcraft': expected += ['--read-root','{work}','--write-root','{outputs}']
        elif app in ROOTED: expected += ['--automation-read-root','{work}','--automation-write-root','{outputs}']
        if app=='pdfcraft': expected += ['--root','{work}','--compact']  # both apply: inside --root and the matching automation root
        if app=='lightcraft': expected += ['--compact']
        require(row['args']==expected, f'{app}: launch flags need a reviewed code/catalog change')
        result[app]=row
    require(set(result)==set(APP_IDS), 'catalog must contain every app')
    return result

def selected(apps: list[str] | None) -> list[str]:
    result = list(APP_IDS) if not apps else list(apps)
    require(len(result)==len(set(result)) and bool(result), 'duplicate/empty app selection')
    require(all(a in APP_IDS for a in result), 'unknown app selected')
    return [a for a in APP_IDS if a in result]

def platform_id() -> dict[str,str]:
    return {'system':platform.system(), 'machine':platform.machine()}

def load_lock(path: Path, apps: list[str]) -> dict:
    data = keys(load_json(path), {'schema_version','platform','apps'}, label='installation lock')
    require(type(data['schema_version']) is int and data['schema_version']==1, 'unsupported lock version')
    keys(data['platform'], {'system','machine'}, label='platform')
    require(data['platform']==platform_id(), 'lock platform does not match this machine')
    require(isinstance(data['apps'],dict) and set(data['apps'])<=set(APP_IDS), 'unknown lock app')
    require(set(apps)<=set(data['apps']), 'selected app is missing from lock')
    # Validate ALL supplied entries so malformed unused entries cannot pass unnoticed.
    for app, row in data['apps'].items():
        keys(row, {'revision','version','sha256'}, label=f'pin {app}')
        require(isinstance(row['revision'],str) and re.fullmatch('[0-9a-f]{40}|[0-9a-f]{64}',row['revision']), 'source revision must be an immutable full commit hash')
        require(len(set(row['revision']))>1, 'placeholder revision is not a source pin')
        text(row['version'], 'reviewed release/build version')
        require(row['version'].lower() not in {'unknown','latest','main','todo','unverified'}, 'unverified version label')
        sha(row['sha256'])
    return data

def executable(bin_dir: Path, app: str) -> Path:
    suffix = '.exe' if os.name=='nt' else ''
    p = absolute(bin_dir / (app+'-cli'+suffix))
    require(p.is_file() and os.access(p,os.X_OK), f'{app}: missing/non-executable native binary')
    require(p.stat().st_nlink==1, f'{app}: hard-linked binary requires a standalone trusted copy')
    if os.name!='nt':
        require(p.stat().st_mode & 0o022 == 0, f'{app}: binary is writable by group/others')
    return p

def inventory(bin_dir: Path, apps: list[str], catalog: dict[str,dict]) -> dict:
    directory(bin_dir)
    rows = []
    for app in apps:
        try:
            p=executable(bin_dir,app); h,n,_=snapshot(p)
            rows.append({'app':app,'path':str(p),'sha256':h,'bytes':n,'present':True})
        except (OSError,ValueError) as exc:
            rows.append({'app':app,'present':False,'error':str(exc)})
    return {'schema_version':1,'platform':platform_id(),'apps':rows,
            'all_present':all(r['present'] for r in rows),
            'version_and_provenance_verified':False,'executed_binaries':False}

def preflight(bin_dir: Path, work: Path, outputs: Path, lock_path: Path,
              apps: list[str], catalog: dict[str,dict], acknowledge_unconfined: bool=False) -> dict:
    from .workspace import open_workspace
    bin_dir=directory(bin_dir); work=directory(work); outputs=directory(outputs)
    ws=open_workspace(work)
    require(outputs==work/'outputs', 'CRAFT_OUTPUT_ROOT must be exactly CRAFT_WORK_ROOT/outputs')
    require(not within(bin_dir, work) and not within(work, bin_dir), 'binary directory and workspace must not overlap')
    if os.name!='nt':
        require(bin_dir.stat().st_mode & 0o022 == 0, 'binary directory is writable by group/others')
        require(not acl_writers(bin_dir), 'binary directory has an access control list that lets another account write there (chmod -N)')
    lock_path=absolute(lock_path)
    require(not within(lock_path, work), 'installation lock must be outside the native workspace')
    lock=load_lock(lock_path,apps)
    rows=[]
    for app in apps:
        row=catalog[app]; pin=lock['apps'][app]; p=executable(bin_dir,app)
        h,_,_=snapshot(p); require(h==pin['sha256'], f'{app}: executable hash mismatch; stop and review the installed binary')
        # Fail closed: an unreadable or older version label could be a binary that silently drops the roots.
        require(honours_roots(app, pin['version']),
                f'{app}: the pinned binary ({pin["version"].split(" ")[0][:40]}) predates its root flags '
                f'({".".join(map(str,ROOTS_SINCE.get(app,())))}+), so it would ignore or refuse them; run setup --app {app} --upgrade --replace')
        require(takes_headless(app, pin['version']),
                f'{app}: the pinned binary ({pin["version"].split(" ")[0][:40]}) predates `mcp --headless` '
                f'({".".join(map(str,HEADLESS_SINCE.get(app,())))}+), so it would refuse the launch; run setup --app {app} --upgrade --replace')
        require(windowless(app, pin['version']),
                f'{app}: the pinned binary ({pin["version"].split(" ")[0][:40]}) is newer than '
                f'{".".join(map(str,WINDOWLESS_THROUGH.get(app,())))}, the last release reviewed without an open-window route, '
                'and the catalog does not launch it with --headless; keep the reviewed release until that catalog change lands')
        if row['confinement']=='os_only':
            require(acknowledge_unconfined, f'{app}: no verified native root flags; use tested OS isolation or explicitly acknowledge non-sensitive local testing')
        args=[{'{work}':str(work),'{outputs}':str(outputs)}.get(x,x) for x in row['args']]
        launch={'app':app,'command':str(p),'args':args,'binary_sha256':h,'source_revision':pin['revision'],
                'version':pin['version'],'platform':platform_id(),'workspace_id':ws['id'],
                'catalog_entry_sha256':digest(encoded(row)),'working_directory':str(work)}
        launch['fingerprint']=digest(encoded(launch))
        rows.append(launch)
    return {'schema_version':1,'ready_to_probe':True,'native_runtime_verified':False,
            'os_isolation_verified':False,'launches':rows,
            'warnings':['Root flags are not an OS sandbox; approvals remain with the host and operator.',
                        'Pins attest local equality, not publisher authenticity. Recheck before every session.']}

def templates(catalog: dict[str,dict]) -> dict[str,bytes]:
    defs={a:{'command':'${CRAFT_BIN_DIR}/'+r['executable'],
             'args':[{'{work}':'${CRAFT_WORK_ROOT}','{outputs}':'${CRAFT_OUTPUT_ROOT}'}.get(x,x) for x in r['args']]}
          for a,r in catalog.items()}
    return {'claude.mcp.example.json':encoded({'mcpServers':defs}),
            'portable.mcp.example.json':encoded({'$schema':'https://agent-plugins.org/schemas/1.0.0/mcp.schema.json',
                                                'mcpServers':{a:{'type':'stdio',**v} for a,v in defs.items()}})}
