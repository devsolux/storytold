# MaterialCraft

## Choose this app

Procedural PBR materials as node graphs saved as native SBS: base color, normal, roughness,
metallic, height and ambient-occlusion maps built from atomic primitives (uniform, blend, levels,
warp, gradient map, pixel and value processors, FX-Maps, …), function graphs and the bundled SBS
function library. The older noise, pattern and filter library was removed in 0.2.0. Native server
key: `materialcraft`. Plugin-provided or host-specific namespacing may change the callable tool
prefix; discover it.

## Launch and scope

Native executable: `materialcraft-cli` (`.exe` on native Windows). On macOS install the separate
`materialcraft-cli-<version>-macos-universal.zip` release asset; the `.app` (from the `.dmg` or
the ArtCraft Launcher) held only the desktop app until 0.5.0, which also puts the CLI in it
(`Contents/MacOS/materialcraft-cli`, for the Launcher). The Windows MSI and portable
ZIP and the Linux `.deb`, `.rpm` and tarball carry the CLI next to the app. The source-derived
launch arguments live in the single reviewed [app catalog](../../../../config/apps.json), not
in a copied engine registry.

The catalog launches `mcp` with `--headless`, `--read-root` (the workspace) and `--write-root` (outputs/).
Since 0.2.0 `--automation-read-root` and `--automation-write-root` are aliases of them (the
last root given wins). Both folders must exist at launch, and a root left out denies that kind
of access. The roots are held directory handles, so a request path is relative to its root in
forward slashes: `inputs/wall.sbs` to read, `wall.sbs` to write. Absolute paths, `..`, drive
prefixes and symlink or junction escapes are refused. Reads had no size cap from 0.3.0; since
0.5.0 (PR #240) a read takes one regular file of at most 2 GiB (a FIFO is refused). A
write goes to a temporary file beside the target and renames over it, so it replaces an
existing file without asking (package resources excepted, below): ask before reusing a name.
Over a hard-linked name the rename leaves the other link alone (observed). Since 0.5.0 nothing is
written in MaterialCraft's settings folder, even when a write root holds it. Never add `--bridge`
or `--token`: they drive a running desktop app (`--bridge` is deprecated since 0.5.0 and says so
on stderr). Since 0.5.0 the CLI refuses the desktop launcher's `--launch-profile` and
`--profile-root` anywhere (exit 2); the catalog passes neither.

Open window: since 0.5.0 (PRs #357, #381) plain `mcp` without `--headless`, as the catalog
launched it before it passed the flag, is not always headless. When MaterialCraft's settings folder exists
(`MATERIALCRAFT_DATA_DIR` overrides it, `MATERIALCRAFT_NO_PREFS` turns the lookup off) and agents
are allowed there (Edit › Preferences › AI Agents › Let AI agents use this window, `connectAgents`
in `agents.json`, off by default; with the suite's `AI-MCP` flag in `ArtCraft/flags.toml`,
`CRAFT_FLAGS` or `CRAFT_FLAGS_FILE` the ArtCraft Launcher's switch instead; Allow Agent Control
must stay on, its default), every tool call reads the connection file the app publishes and,
while the app listens on loopback, runs in that window: on the person's open packages, with files
opened and saved only in the app's agent folders (Documents/ArtCraft/Agents/MaterialCraft unless
set there), not in the catalog's roots; view_render is refused there (use view_screenshot) and
command_batch runs its steps one command_run at a time. With agents allowed and the app closed,
`--when-closed launch|headless|error` or the app's When MaterialCraft Is Closed decides, by
default launch: start the desktop app beside the CLI and wait up to 45 s. A CLI installed without
the app beside it, as `setup` installs it, cannot ("MaterialCraft isn't running, and this install
can't start it from here"). The headless choice uses the catalog's roots, and a session that went
headless stays so until the client restarts it. Call agent_folders first: if its `read_folder`
and `write_folder` are not the workspace and outputs/, or a call says MaterialCraft isn't running,
stop and tell the user rather than work in their open window. `--headless` (0.4.1 rejects it)
forces the session without a window, and the catalog passes it; `setup --app materialcraft
--upgrade --replace` rewrites a registration written before that change.

Dependencies: up to 0.4.1 package_open also loaded every other `.sbs` package the opened one
instances (its SBS dependency file names) with plain reads of the user's files, absolute or
resolved against the server's working directory, not the read root; one it could not read only
added a `Could not resolve` warning. Observed on 0.4.1: an instance of a package outside the
workspace cooked that package's own colours, and a missing one's warning named its absolute path,
so the warning also told whether a file exists (reported upstream). Since 0.5.0 (PR #270) a
session with roots resolves each dependency against the opened package and reads it only through
the read root: one outside it, missing or unreadable adds the same `Could not resolve … missing or
inaccessible dependency` warning (source-derived, not yet observed). Before opening a package you
did not make here, still read its `<dependency><filename>` entries (in the `.sbs` XML, or
`package.sbs` inside a `.mcraft`): what they name outside the workspace is now left unresolved
with that warning.
`sbs://` library references
read `MATERIALCRAFT_SBS_DIR`, else an `assets/sbs` folder beside the binary, else the bundled
`functions.sbs`; treat a set `MATERIALCRAFT_SBS_DIR` as a finding.

## Discover before execution

Discover the node library and the session before editing. Tools include session_inspect,
command_list, command_run, command_batch, library_list, graph_new, node_add, node_connect,
node_param, package_open, package_save, bitmap_import, outputs_export, material_export,
view_render and (since 0.5.0, no parameters) agent_folders: 21 tools. view_screenshot and the
`ui_*` tools answer only in the open window (or over the deprecated bridge) and do nothing here.
Every action is an engine command behind command_list; many Library categories (texture
generators, filters, PBR materials) are still empty.

## Workflow and risky operations

Start with graph_new (templates empty, pbr, atomics) or package_open, browse with library_list,
build with node_add, node_connect and node_param, and undo with `command_run edit.undo`.
package_open adds a package beside those already open (session_inspect `documents`, at most 64)
and switches to one whose path is already open instead of rereading it. command_batch stops at
the first error, at most 256 steps. command_run refuses every `file.*` command except `file.new`,
`file.newPackage` and `file.newAtomicSample`, and any command given `path` or `dir` (since 0.5.0
also `view.2d` with a `background` and `material.cook` with image `inputs`). Since 0.5.0
package_open also opens a version 3 `.mcmat` (its source graph). package_save
writes `.sbs` XML with its resources as new files in an adjacent `resources/` folder (a different
file of the same name there is refused), or a self-contained `.mcraft` ZIP (`package.sbs` and
`resources/`) when the path ends in `.mcraft`, and appends `.sbs` without a package extension; a
0.1.x `.mcraft` (`package.json`) no longer opens. Always give it a path: without one it reuses
the path the package was opened from, now relative to the write root, or after a save the last
path it saved to (observed). outputs_export creates its folder and cooks at the graph's size
unless given `size`, which can take a while on a large graph; `outputs` and `colorSpaces` choose
the maps and their encoding. It writes image outputs only: a value output (usage value) gets no
file (observed). Since 0.5.0 (PR #270) outputs_export also takes `size` as `[width, height]`,
`graph` as an index or SBS path, `preset`, `values` (exposed inputs), `inputs` (image inputs by
id, paths below the read root), `normalFormat` (opengl or directx) and `profile`: `maps`
(labelled textures) or `materialx` (`material.mtlx` with baked textures and `displacementScale`);
a named profile chooses its own format and file names. Up to 0.4.1 material_export wrote a
version 2 `.mcmat` (cooked maps and `source.sbs`), which TextureCraft v0.6.1 refuses. Since 0.5.0
it publishes one root graph (`graph`) and its source dependencies as a procedural version 3
`.mcmat` (`source.sbs` and its resources, no cooked maps; `.mcmat` appended, the parent folder
must exist, source assets at most 256 MiB) and refuses `size` and `values` (bake with
outputs_export). TextureCraft 0.7.x reads only version 3 and cooks it with `materialcraft-cli
export --profile maps`, which 0.5.0 has, but that pair is not verified here: check the maps it
reports, or hand it exported maps instead (see its card).

## Durable verification

package_open reports what an SBS file holds that MaterialCraft cannot read in `package.warnings`,
and keeps missing nodes as placeholders: surface those, and do not call an imported package
faithful because it reopened (upstream has not verified reopening in the reference application
or numerical parity with it). Check the saved package by reopening it from the read root
(`outputs/wall.sbs`) and comparing session_inspect (graphs, nodes, cook errors, exposed inputs);
check each map outputs_export returned for size, format and bit depth; look at view_render (3D,
or 2D for one node), which is CPU rendered, at most 2048 px a side and 5 MiB, and in 3D raises
the surface by the height output even without `hq`. JSON replies stop at 8 MiB (since 0.5.0
16 MiB headless; the open window's agent server answers at most 8 MiB), and a refused
oversized reply may follow a completed operation.

## Evidence and maintenance

Basis: upstream MaterialCraft source (CLI parser, control-protocol documentation, MCP tool
definitions, workspace confinement, packaging and release assets), rechecked on 2026-12-14 at
v0.5.0. MaterialCraft postdates the supplied Native MCP Project Plan and CLI/MCP Integration
Reference; it is integrated the same way. This card is source-grounded guidance, not a
runtime-tested capability contract. Upstream:
[control protocol and MCP](https://github.com/storytold/materialcraft/blob/main/docs/control-protocol.md),
[primitive workflow and limits](https://github.com/storytold/materialcraft/blob/main/docs/atomic-workflow.md).
Pin the source revision and executable hash, verify help/flags and current
`tools/list`, then run the app's non-sensitive acceptance fixture before real work.
Notes marked "observed" come from the acceptance run of 0.4.1 (then pinned) on macOS on
2026-11-13 (see the [verification report](../../../../docs/verification.md)); the rest is
source-grounded.
