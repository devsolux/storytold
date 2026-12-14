# TextureCraft

## Choose this app

3D texture painting: PBR layers and masks on a mesh, baked mesh maps, smart materials, and
texture export for an engine. Native server key: `texturecraft`. Plugin-provided or
host-specific namespacing may change the callable tool prefix; discover it.

## Launch and scope

Native executable: `texturecraft-cli` (`.exe` on native Windows). On macOS the `.dmg` app
bundles the CLI since 0.7.0 (PR #965; `TextureCraft.app/Contents/MacOS/texturecraft-cli`, not on
`PATH`); the separate `texturecraft-cli-<version>-macos-universal.zip` release asset is still
published. The Windows MSI and portable ZIP and the Linux `.deb`, `.rpm` and tarball carry the
CLI next to the app. The source-derived launch arguments live in the single reviewed
[app catalog](../../../../config/apps.json), not in a copied engine registry.

The catalog launches `mcp` with `--automation-read-root` (the workspace) and
`--automation-write-root` (outputs/), aliases of `--read-root` and `--write-root`. Both folders
must exist at launch. Since 0.7.0 (clap parser, PR #875) a session without a window refuses to
start without both roots ("mcp needs --read-root and --write-root", exit 2) where a missing root
used to deny that kind of access, and a root flag given twice in any spelling is a usage error
(exit 2) where the last one used to win. The roots are held directory handles, so a request path
is relative to its root in forward slashes: `inputs/crate.glb` to read, `crate.tcraft` to write.
Absolute paths, `..`, drive prefixes, device names and symlink or junction escapes are refused;
since 0.7.0 so is a file a mesh references outside the mesh's folder once links are followed
(PR #255), and TextureCraft's settings folder stays out of reach even inside a root. A write
replaces an existing file without asking, so ask before reusing a name; over a hard-linked name
it writes a new file and leaves the other link alone (observed on 0.6.1). Never add `--bridge`
(deprecated since 0.7.0) or `--token`: they drive a running desktop app.

Open window: since 0.7.0 (PR #964) plain `mcp` without `--headless` is not always headless. When
TextureCraft's settings folder exists and agents are allowed there (the suite's `AI-MCP` flag in
`ArtCraft/flags.toml`, `CRAFT_FLAGS` or `CRAFT_FLAGS_FILE` with the ArtCraft Launcher's switch,
or since 0.7.1 (PR #1008) the app's own Edit › Settings › AI Agents › Let AI agents use this
window, `connectAgents` in `agents.json`), every tool call looks for the connection file the app
publishes and, while the app listens on loopback, runs in that window: on the person's open
project, with files opened and saved in the app's agent folders (Documents/ArtCraft/Agents/
TextureCraft unless set in those settings), not in the catalog's roots; viewport_render is
refused there (use viewport_screenshot) and command_batch runs its steps one command_run at a
time. With agents allowed and the app closed, `--when-closed launch|headless|error` or the app's
saved choice decides, by default launch: start the desktop app beside the CLI and wait up to
45 s. A CLI installed without the app beside it, as `setup` installs it, cannot: "TextureCraft
isn't running, and this install can't start it from here". The headless choice uses the
catalog's roots, and a session that went headless stays so until the client restarts it. Call
agent_folders first: if its `read_folder` and `write_folder` are not the workspace and outputs/,
or a call says TextureCraft isn't running, stop and tell the user rather than work in their open
window. `--headless` forces the session without a window, and the catalog passes it: only a
registration written before that change takes the route above, until `setup --app texturecraft
--upgrade --replace` rewrites it.

Not confined: material_load of a `.mcraft` or, since 0.7.0, of any `.mcmat`, and the
`material.link.*` commands that re-cook a linked MaterialCraft layer (`material.link.set` does by
default), run `materialcraft-cli export … --profile maps` as a child process with this user's
full access, under a memory cap and a 300 s deadline (through `/bin/bash` on macOS and `prlimit`
from PATH on Linux), with its files in the system temp folder (or under the cache folder the
desktop settings name). It is taken from `MATERIALCRAFT_CLI`, then beside this binary, then a
sibling `MaterialCraft` folder (since 0.7.0, PR #206), then PATH; `setup` installs every Craft
CLI into one folder, so with MaterialCraft installed it is found beside this binary. Load a
`.mcraft` or `.mcmat` only from a trusted source, and treat a set `MATERIALCRAFT_CLI` as a
finding. A `.tcmat` needs no child process to load. Also outside the roots: `resource.text`
reads the system font folders; since 0.7.0 a session reads TextureCraft's settings folder
(`agents.json`, and the desktop `ui.json` for undo steps, memory, thread and cache limits and the
viewport background unless `--no-prefs` or `TEXTURECRAFT_NO_PREFS` is set; `TEXTURECRAFT_DATA_DIR`
moves the folder) and `ArtCraft/flags.toml`; since 0.7.1 (PR #1004) on a Vulkan GPU renders and
GPU bakes keep a shader pipeline cache in the user cache folder (`texturecraft/shaders/`). The
only network use is loopback, to the open window. A confined session does not load the data
folder's libraries, templates, export presets or brushes, and its brush presets last only for
the session.

The MaterialCraft link still does not work at the pinned pair, for new reasons since 0.7.0:
TextureCraft reads only version 3 `.mcmat` files and cooks with `materialcraft-cli export
--profile maps`, while MaterialCraft v0.4.1 writes version 2 and its `export` has no `--profile`.
material_load refuses MaterialCraft's `.mcmat` before any process starts ("unsupported .mcmat
version 2 (expected 3)"), and its `.mcraft` (holding `package.sbs`, now recognised) starts a cook
that fails ("MaterialCraft cook failed (exit status: 1, …)"); both messages are source-derived.
The 0.6.1 refusals observed on 2026-11-13 ("MaterialCraft material version 2 (this version reads
up to 1)", "malformed project file: specified file not found in archive") no longer occur. Bring
MaterialCraft's outputs_export maps in with resource_import instead: an imported height map used
as a height layer survived save and reopen byte-identical (observed on 0.6.1). MaterialCraft 0.5.0
writes version 3 `.mcmat` files and its `export` takes `--profile maps --size NxN`, so these reasons
no longer hold in source once 0.5.0 is the pin; the pair has not been exercised, so keep handing
over exported maps until it is.

## Discover before execution

Discover the commands and the session before editing. The 23 tools (22 at 0.6.1) include
session_inspect, agent_folders (since 0.7.0, no parameters: `read_folder`, `write_folder` and
`confined`), command_list, command_run, command_batch, project_new, project_open, project_save,
mesh_import, mesh_reimport, mesh_export, bake, bake_mesh_add, resource_import, material_save,
material_load, textures_export, paint_stroke and viewport_render. viewport_screenshot and the
`ui_*` tools answer only in the open window or over a bridge and do nothing here.

## Workflow and risky operations

Start with project_new (a built-in mesh) or project_open/mesh_import, add layers with command_run
(`layer.add.fill`, `mask.add.black`, `effect.add.generator`), bake before mesh-driven generators
and smart materials, and undo with `command_run edit.undo`. command_batch stops at the first
error, at most 256 steps, and reports `completed`, `results` and `failed`. command_run refuses
every `file.*` command but `file.close`, `file.removeUnused` and `file.reimportMesh` without a
path, and any command given `path` or `dir`, at the top level or in a `files` entry: use the
workspace tools (for
`textureSet.meshMap.import`, resource_import each baked map file and set it with
`textureSet.meshMap.set`). Since 0.7.0 (PR #829) it also refuses `resource.status`,
`resource.update` and `resource.relink`, which read the image files a project names: re-import a
changed file with resource_import. Since 0.7.0 `file.close` leaves no project open, and project
commands refuse until project_new or project_open (it used to open an untitled material ball).
Since 0.7.0 texture sets share bake settings in sync groups, at first all of them for Common and
for each map: `bake.settings` on one set changes every set in its group; `bake.sync {group, ts}`
sets which sets share a group (`group` "common" or a map id), `bake.copy` copies settings once,
and a `patch` holding `sync` is refused. Since 0.7.3 a new texture set pads from UV island
edges (`uvPadding` "2d") instead of across seams ("3d"): set `textureSet.settings {ts,
uvPadding: "3d"}` for across-seam padding; a set saved with "3d" keeps it. Since 0.7.0, without
`layer`, `layer.remove`,
`layer.duplicate`, `layer.group` and `layer.visible` act on every selected layer; the `warp`
filter takes a normalized intensity and `warpDirectional` and `slopeBlur` are unknown (use `warp`
with `warpMode`, and `blurSlope`); a colour given as "#rrggbb" is sRGB and as an array linear,
and an unparseable colour or a hex value with a sign or extra digits is refused (PRs #339, #390).
paint_stroke points are viewport pixels; the default render size is the session viewport
(1280×800), so they can be read straight off a viewport_render image. bake uses the GPU when
there is one (`cpu: true` forces the CPU), and viewport_render with `samples` (1 to 16384 since
0.7.0) path traces, which is costly. mesh_import opens a new project: save the current one first.
Always give project_save a path: without one it reuses the path the project was opened from, now
relative to the write root. Since 0.7.0 mesh_export takes `recomputeNormals` (PR #850), and
textures_export takes `bitDepth`, `dithering`, `dilation`, per-map `maps` entries ({map,
enabled?, format?, bitDepth?, dithering?, size?}) and `shaderParameters` (a
`<project>_shaders.json` beside the textures, listed in `files`), with padding also "diffusion";
export names that collide across texture sets, ignoring case, keep the first file and warn, psd
maps become layers of one `<mesh>_<texture set>.psd`, and the default preset is now "Document
channels + Normal + AO (No Alpha)" (the old name still selects it).

## Durable verification

Check the saved `.tcraft` by reopening it and comparing session_inspect (texture sets,
resolution, layers, masks, baked maps); check every texture textures_export returned for size,
format and channel packing against the preset; reimport a mesh_export rather than trusting the
returned path; look at viewport_render, since 0.7.0 at least 16 px and at most the GPU's largest
texture side (any size on the CPU path tracer; it was 2048 px), still at most 5 MiB of PNG here;
view "uv" is the 2D view. JSON replies stop at 8 MiB. A project with UV tiles saved before 0.4
keeps its baked pixels unconverted: rebake it.

## Evidence and maintenance

Basis: upstream TextureCraft source (CLI parser, control-protocol documentation, MCP tool
definitions, the open-window agents mode, workspace confinement, the MaterialCraft link,
packaging and release assets), rechecked on 2026-12-14 at v0.7.3. TextureCraft postdates the
supplied Native MCP Project Plan and CLI/MCP Integration Reference; it is integrated the same way.
This card is source-grounded guidance, not a runtime-tested capability contract. Upstream:
[control protocol and MCP](https://github.com/storytold/texturecraft/blob/main/docs/control-protocol.md),
[features](https://github.com/storytold/texturecraft/blob/main/docs/features.md).
Pin the source revision and executable hash, verify help/flags and current
`tools/list`, then run the app's non-sensitive acceptance fixture before real work.
Notes marked "observed" come from the acceptance run of the pinned 0.6.1 on macOS on
2026-11-13 (see the [verification report](../../../../docs/verification.md)); 0.7.0 rewrote the
MaterialCraft link code those link notes describe, and no acceptance run has covered 0.7.x yet.
The rest is source-grounded.
