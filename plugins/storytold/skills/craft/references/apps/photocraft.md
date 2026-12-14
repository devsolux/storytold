# PhotoCraft

## Choose this app

Raster images, layers, masks and PSD. Native server key: `photocraft`. Plugin-provided or
host-specific namespacing may change the callable tool prefix; discover it.

## Launch and scope

Native executable: `photocraft-cli` (`.exe` on native Windows). On macOS the app bundles the CLI
since 0.18.0 (`PhotoCraft.app/Contents/MacOS/photocraft-cli`, not on `PATH`); the separate
`photocraft-cli-<version>-macos-universal.zip` release asset is still published. Windows MSI/portable ZIP and
Linux `.deb`/`.rpm` packages install the CLI next to the app (Linux: `/usr/bin/photocraft-cli`).
The source-derived launch arguments live in the single reviewed
[app catalog](../../../../config/apps.json), not in a copied engine registry.
Native source documents distinct read/write roots; still test the pinned binary and OS boundary.
Since 0.23 `--automation-read-root` may repeat (ordered roots: a relative read tries them in
launch order and only a missing file falls through); the single write root grants no reads.
Request paths are relative to a root; an absolute path is accepted only inside a root and `..`
never (observed).
Any other repeated launch option, an empty root value or a stray argument is a usage error
(exit 2). A non-empty `PHOTOCRAFT_CONTROL_PORT` inherited by the server switches `mcp` to the desktop
bridge, which next to the root flags stops the launch (exit 2): unset it or leave it empty.
Since 0.21 an inherited `PHOTOCRAFT_GPU=1` (or `--gpu`) opts headless `mcp` into GPU composition
for flat exports and full-size previews, falling back to CPU; empty or `0` is the CPU default,
and any other value stops the launch (exit 2). Each of these exits was observed on 0.23.1; a
launch that passes them starts the server. Since 0.20 a glibc
Linux CLI re-executes itself once with `MALLOC_TRIM_THRESHOLD_=131072` (same PID, arguments and stdio) unless a malloc
variable is set, and the Linux AppImage runs the CLI as `--cli mcp`. Under memory pressure a
session spills tiles to its scratch disk, by default the system temp folder; since 0.24.4 on Linux,
when that folder is memory-backed (`tmpfs`), to `/var/tmp`, else `$XDG_CACHE_HOME/photocraft/scratch`
(`~/.cache/photocraft/scratch`), both outside the roots.
Since 0.24.1 `mcp` also takes `--headless` (always a headless session with only the launch
roots; `--bridge` or a token flag beside it is a usage error, and an exported
`PHOTOCRAFT_CONTROL_PORT` is then ignored) and `--when-closed launch|headless|error` (refused
with `--headless` or `--bridge`), and `--launch-profile` or `--profile-root` before `--` stops any
command (exit 2). The catalog passes `--headless`, so its launch never takes the route below; a
registration written before that change does until `setup --app photocraft --upgrade --replace`
rewrites it. Plain `mcp` stays headless with the launch roots unless the suite's experimental `AI-MCP` flag is on (off by default; set in
`ArtCraft/flags.toml` in the per-user configuration folder, by `CRAFT_FLAGS_FILE`, or by an
inherited `CRAFT_FLAGS=AI-MCP`): then, before every tool call, it looks in PhotoCraft's settings
folder (`PHOTOCRAFT_CONFIG_DIR` overrides it) for an open window that the ArtCraft Launcher's
*Let AI agents use Craft apps* switch admits and sends the call there, where the app's agent
folders (default `Documents/ArtCraft/Agents/PhotoCraft`) apply instead of `{work}` and
`{outputs}`; with the switch on and the app closed, When PhotoCraft Is Closed (default launch)
starts the desktop app and waits up to 45 s. agent_folders names the folders the current route
uses: if they are not the catalog's, stop and ask before reading or writing files.

## Discover before execution

Discover document inspection, registry search and save/export tools. Tools include doc_inspect, doc_new, doc_open, doc_place, doc_replace_smart_object, doc_save, doc_export, doc_export_layers, doc_export_data_sets, doc_import_data_sets, render_preview (since 0.24.5 the only preview tool listed; a call to the old name doc_render_preview still works), command_list, command_run, command_batch and (since 0.24.1, read-only) agent_folders (read_folder, write_folder, and read_folders when there are several). Since 0.24.1 a headless session lists 21 tools (20 since 0.24.5): the five ui_* tools and control_call are left out (calling one is a protocol error); a bridge or open window instead hides and refuses the headless-only doc_place, doc_replace_smart_object, doc_import_data_sets, doc_export_layers and doc_export_data_sets, and under the AI-MCP flag the list follows the route (tools/list_changed). Since 0.24.1 command_list leaves out the commands command_run refuses (file.open among them); since 0.24.2 it takes compact (rows of id, label and enabled only) and id (one exact command's full row with params and disabledReason; [] when none matches). doc_inspect reports hasMask, hasVectorMask and vectorMaskEnabled per layer, an adjustment {kind, params} on adjustment layers and historySource (the History Brush source: a state row or a snapshot, null when unset). doc_save and doc_export take dpxBits (8, 10, 12 or 16) for DPX and ddsCompression (none, bc1, bc2 or bc3; DXT1/3/5 spellings accepted) and ddsMipmaps for DDS; a quality outside 1..100 is refused instead of clamped. An index on doc_place, doc_export_layers, doc_export_data_sets or doc_import_data_sets targets that one call without making that document active. Since 0.16 doc_replace_smart_object replaces a Smart Object's contents (layer: id or name, default the active layer; index headless only) with a read-root file, keeping its transform and filters, and doc_export_layers also returns skipped (hidden layers under visible_only, adjustments without pixels). Since 0.24.1 doc_export_layers walks groups (a file per layer, none for the group, named `<prefix>_<group index>s_<index>_<name>`; visible_only skips a hidden group's layers), PNG and JPEG export a top-level adjustment layer whose mask hides nothing like an empty layer, and a document holding only a Background, as a fresh doc_new does, is refused ("Layers to Files needs a document with multiple layers."). Since 0.24.1 doc_export_data_sets writes each data set as a layered PSD unless `format` names another (it used to flatten to PNG), takes `extension` (.psd or .PSD) and adds warnings, skipped and stopped (a missing replacement image) to its result. .kra and .krz open import-only; a GIF opens in Indexed Color with its colour table, so a PNG export of it is an 8-bit palette PNG (warned). Since 0.20 doc_open and doc_place take `approve_high_memory` (default false): a PSD/PSB whose estimated pixel memory is above the soft budget but within the hard one is refused with `required`, `soft`, `hard` and `available` byte fields until retried with it; one above the hard budget is always refused. doc_save and doc_export take `tiffCompression` (none, lzw, zip), `tiffTransparency`, `tiffPyramid` and `pcraftFullComposite` (writes `composite/full.png` for other apps, may be omitted: check the manifest's `full_composite`); since 0.22 they and doc_export_layers take `maximizeCompatibility` (PSD/PSB: false writes Photoshop's white placeholder instead of the merged image; unset on doc_save/doc_export writes the real image), and since 0.23 `pdfSpotPlates` (PDF spot channels as Separation plates, default on). Resolve the actual tool names and schemas, never guess a command id.

## Workflow and risky operations

Inspect layer tree, dimensions, masks and colour mode/depth (doc_inspect has no ICC profile field); keep open/save warnings, including missing fonts. Work on a copy: image.duplicate or history.newDocument creates a new active document and leaves the source unchanged; image.duplicate with mergedOnly: true and image.trim refuse a document over 2^30 pixels as too large to flatten. command_run refuses every file.* command except file.new, file.newFromClipboard, the file.close commands, file.fileInfo, file.export.exportPreferences and a few in-document file.automate/file.scripts helpers ("uses ambient filesystem paths"), so file.open, file.saveACopy and file.automate.batch are desktop-only: open, save and export with doc_open, doc_save and doc_export, which stay inside the roots. Since 0.17 doc_save and doc_export replace an existing write-root file only when it is a regular file of a format PhotoCraft writes (by extension or image header; since 0.24.1 the read-only PCX, XPM, DICOM and HEIF no longer count; since 0.24.3 neither does JPEG 2000, and a file named with the extension of a format PhotoCraft only reads, a camera raw such as `.dng` included, is refused whatever its bytes); anything else is refused, so save to a new name; an existing image there is replaced without asking, so ask before reusing a name, and over a hard-linked name the save writes a new file and leaves the other link alone (observed). Since 0.23 a document opened from a read root that is not the very same configured directory as the write root (the catalog's `{work}` and `{outputs}` are not; aliases and nested roots count as different) has no implicit save target: give doc_save a `path` beneath the write root; a layered save there establishes one, a flat export does not. Observed: doc_inspect shows `path: null` for such a document, and a path-less doc_save fails with "document has no path; pass `path`". While confined, a path on layer.layerStyle.contours.load/save (new in 0.13) or style.presets.importAsl/exportAsl (0.16) is refused (pass or take base64 data), and so is file.new with a profile path or a working-space alias other than working (0.13); since 0.24.1 so is a path on actions.replace or curves.presets.load/save, filter.lensCorrection's profilePath and a preferences change to integrations.readRoot or writeRoot, and since 0.24.2 edit.importProfile, while measurementLog.export without a path returns its CSV (0.24.1) and the layer.smartObjects.stackMode.* commands run (0.24.2); since 0.14 a PSD/PSB or layered TIFF save writes a Linked smart object as pixels instead of embedding its file. command_batch stops at the first error by default (stop_on_error) and never rolls back: completed and the per-step results list what applied; recover with edit.undo once per history entry while inspecting history, and undo does not roll back files written to disk. Since 0.21 a waited long command (filters, Content-Aware Fill/Scale, Photomerge) runs as a job that reports MCP progress while other calls are served; cancelling the request cancels it with the document unchanged (a job that already finished stays applied), and a cancelled batch runs no further step. history.stepBackward, history.stepForward and history.clear (undoable; refused while a job runs) move along or prune the history and history.setSource picks the History Brush source; edit.fill with contents: history takes a History panel row as state (redo rows last) or a snapshot and defaults to that source, no longer the oldest state. Since 0.17 history.options sets allowNonLinearHistory (default off: an edit after stepping back drops the later states) and makeLayerVisibilityChangesUndoable (default on). Save the editable project separately from the delivery raster.

## Durable verification

Confirm pixel dimensions, layers where relevant, colour/profile expectations and visual appearance after reopening. PSD/interchange need not retain every native feature. A successful tool call is not a durable save: a flat PNG/JPEG/DPX/DDS export (a block-compressed DDS is lossy and BC1 keeps alpha only on or off) leaves the document unsaved; only a PSD, PSB or .pcraft save marks it saved. Since 0.20 a .pcraft save fails rather than write previews rendered from unreadable scratch tiles. An ORA save counts only when OpenRaster loses nothing: with masks, styles, adjustment, text, shape or smart layers, clipping, alpha channels, metadata or a non-sRGB profile it writes a copy, the document stays unsaved and a path-less doc_save refuses.

## Evidence and maintenance

Basis: supplied Native MCP Project Plan, section 4, and CLI/MCP Integration
Reference, app-specific section, rechecked on 2026-12-14 against the upstream
source (CLI parser, MCP docs, packaging). This card is source-grounded guidance,
not a runtime-tested capability contract. Upstream: [MCP documentation](https://github.com/storytold/photocraft/blob/main/docs/mcp.md).
Notes marked "observed" come from the acceptance run of 0.23.1 on macOS on 2026-11-13 (see
[verification](../../../../docs/verification.md)). 0.24.6 keeps the code they describe for the
catalog launch, but its `mcp` parser gained `--headless` and the AI-MCP route and its PSD
reader and writer moved to craft-libs, so repeat the run before relying on them.
Pin the source revision and executable hash, verify help/flags and current
`tools/list`, then run the app's non-sensitive acceptance fixture before real work.
