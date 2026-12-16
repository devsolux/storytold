# CADCraft

## Choose this app

Drawing entities, units and geometry. Native server key: `cadcraft`. Plugin-provided or
host-specific namespacing may change the callable tool prefix; discover it.

## Launch and scope

Native executable: `cadcraft-cli` (`.exe` on native Windows). On macOS the `.app` (from
the `.dmg` or the ArtCraft Launcher) holds only the desktop app: install the separate
`cadcraft-cli-<version>-macos-universal.zip` release asset. Windows MSI/portable ZIP and
Linux `.deb`/`.rpm` packages install the CLI next to the app (Linux: `/usr/bin/cadcraft-cli`).
The source-derived launch arguments live in the single reviewed
[app catalog](../../../../config/apps.json), not in a copied engine registry.
The catalog launches plain `mcp`, which passes no root flag, so no native MCP root restriction
applies here. Assume OS-user-wide access.
`mcp` takes `--connect HOST:PORT` with the optional `--lazy` and `--launch`, since
0.14.0 `--config-dir DIR`, `--fontalt FONT` and `--fontfallback FONTS` (fallbacks
`CADCRAFT_CONFIG_DIR`, `CADCRAFT_FONTALT`, `CADCRAFT_FONTFALLBACK`; the settings folder holds
plotter configurations and, since 0.21.0, the block library list that execute blocklibraries
add and remove rewrite; an empty one means none) and, since 0.21.0 (PR #2794),
`--automation-read-root DIR` and `--automation-write-root DIR` (no environment fallback);
anything else is a usage error (exit 2). Plain `mcp` is headless (no window, no listener) and
confines nothing; `--config-dir` is not a root. Each root flag is taken once and must name an
existing folder (otherwise the server stops at startup, exit 1), and either with `--connect` is
a usage error. Under them every file a command reads must lie in either root and every file it
writes (a save's temporary file and `.bak`, render {path}) in the write root but not at the root
itself, compared after links are followed; a refusal is an isError result (in command_line only
the reply's error and output fields), a command not classified as file-safe, drawingrecovery and
blocklibraries are refused, the plotter settings folder is held to the roots too (plottermanager
is refused when it lies outside them), and system fonts are still read. The catalog does not
pass these flags (see Evidence), and upstream's SECURITY.md still says there are no workspace
roots. Since 0.21.0 stdio framing goes through craft-libs'
craft-mcp and craft-jsonrpc in their compatible mode (the same protocol versions, batches taken,
no request size limit) and CADCRAFT_CAP_HEIGHT, a packaging hook, pins substitute fonts' cap
heights; the tool list is unchanged through 0.21.0 apart from render's options (0.18.0) and
find_text's query.

CADCraft's main branch, after the pinned release, sends plain `mcp` to the person's open window
while agents are let in there, and starts the app when it is closed if the person's closed-app
choice says so. The pinned release has no such route, and a newer pin is held back
(`WINDOWLESS_THROUGH` in `storytold_tools/catalog.py`) until a reviewed catalog change launches it
with `--headless`.

## Discover before execution

Discover drawing inspection, paginated entity and text queries, units, native commands, save and rendering. Native command_line is the CAD prompt, not an OS shell, but it evaluates AutoLISP (see below). Tools include command_line, script, execute, list_commands, inspect_drawing, query_entities, find_text (text, attribute and multileader content, paged, default limit 200; since 0.21.0 query is an alias of contains, which wins when both are given, where 0.20.x ignored query and returned every text), render (optional window; since 0.18.0 also background dark, white, paper or #rrggbb and plot_style, e.g. monochrome.ctb so light colours read on white, or "none"; an unknown value is refused), new_drawing, open (described as DXF or DWG since 0.13.0, but the reader also takes SVG/SVGZ and, since 0.21.0, PDF: page 1 opens as a new metric drawing of editable lines, polylines, solid hatches and text on the layers PDF_Geometry, PDF_Solid Fills and PDF_Text, and a page without vector content is refused; an imported SVG or PDF leaves the drawing without a file name, and the result's warnings list what reading left out or approximated), save (DXF or DWG by extension) and cancel; screenshot and the ui_* tools exist only when bridged. Since 0.21.0 execute pdfimport (PDFI) {path | data, page?, scale?, at?, password?, text?, fills?, lineweights?} adds one PDF page to the current drawing in its units (raster images and other unsupported content are left out and reported in warnings; check a known dimension), and execute properties.describe {handles} lists the Properties rows (key, value, whether editable) that properties.set takes. Since 0.10.0 query_entities takes selected: true (the current selection in the active space, combined with type, layer and window before paging) and execute shapes reports closed-shape facts (perimeter, area, centroid, winding, self-intersections). Since 0.13.0 execute also runs usage (read-only use of layers, blocks, text styles and linetypes; past 5,000,000 objects incomplete: true) and loops (implied closed loops from loose LINE and ARC chains; pairing stops at maxPairs, default 1,000,000, as capped), shapes adds selfCheck (found, analysed, skipped, caps, implausible values), compareexport opens the comparison as a new untitled drawing, and appload returns the commands the file defined and refuses a path that is not .lsp.

## Workflow and risky operations

Use explicit drawing units and coordinate conventions. Since 0.21.0 typed points follow the drawing's current UCS, which a file keeps (UCSORG, UCSXDIR, UCSYDIR): command_line and script coordinates and the ID and DIST messages are in it (a UCS tilted out of the XY plane is kept, but points are then read in World), while execute JSON parameters, query_entities, find_text and inspect_drawing stay in world coordinates (ID and DIST add a ucs field); after open check execute getvar WORLDUCS (1: World), and prefer JSON points or `ucs w` (a drawing change) over typed points in an offset UCS. Bound entity pagination instead of dumping a whole drawing: inspect_drawing includes up to 200 entities unless entities is false, so page with query_entities offset/limit. inspect_drawing has no units field; read INSUNITS with execute getvar; after open, check its skipped count (records the reader dropped). AutoLISP (since 0.7.0) runs through an (expr) in command_line or script, execute lisp {code} and appload {path}; without roots its open, write-line, read-line, load and findfile reach any path the OS user can, so treat LISP as a script: only with explicit approval and never code taken from a drawing or other document. Since 0.21.0 an (expr) typed at a command's prompt stops with an error past 20 million steps; run long routines at Command: or through execute lisp. render and save/export paths are equally unconfined (since 0.17.0 they create a missing target folder, which the save and export results name as createdFolder; the MCP render tool returns only the image), a save over an existing drawing keeps the old file beside it as <name>.bak (ISAVEBAK, on by default), and with the system variable AUDITCTL set to 1 (default 0, since 0.10.0) audit and recover also write a <drawing>.adt log beside a drawing that has a path. Since 0.17.1 DWG reads and writes run in a child copy of cadcraft-cli (`--dwg-worker`, 30 minute limit, no memory limit), so a crashing file costs that one open or save. Since 0.14.0 execute layout.saveas {name?, path} (LAYOUT SAveas) writes a layout as a template (.dwt, .dwg or .dxf; no extension adds .dwt, another is refused), replacing an existing file. Since 0.12.0 open, script and the LISP open, load and appload reads take regular files only, up to 512 MiB for a drawing and 64 MiB otherwise; since 0.20.0 so do the reads of RECOVER, INSERT, IMPORT, COMPARE and NEW's template (512 MiB), DATALINK (8 MiB) and STYLESMANAGER (4 MiB). open also loads the drawing's attached xrefs: since 0.8.0 a path stored in a drawing (xref, table data link) resolves beside it and is followed only on this computer or the drawing's own network share (otherwise the xref stays Unresolved, "not opened"), and since 0.21.0 a stored data link is read only from the drawing's folder or below it unless DATALINK linked that same file in this session; paths given to XATTACH, -XREF Path or DATALINK are used as given. Since 0.21.0 JSON MINSERT rows and columns must be JSON whole numbers from 1 to 32767 (2.0 is refused), ARRAYPATH refuses a count that is not a whole number of at least 1 or a spacing that is not positive instead of falling back to its defaults, and IMAGEATTACH refuses a wrongly typed at, scale, rotation or name. Do not use --connect, --lazy or --launch (which opens the desktop app on macOS), or silently switch backends.

## Durable verification

Compare known geometry, dimensions, entity counts and model-space units after reopening. View/window framing affects rendered outputs, not necessarily saved geometry; since 0.18.0 open keeps the view a drawing was saved at (result saved_view) instead of fitting the extents (render still fits them unless fit is false). SVG/PNG/PDF export may leave the editable drawing unsaved. Since 0.18.0 execute plot takes PNG, SVG or PDF from the path's extension and refuses a path that names none (without output) or an output or device that disagrees, and properties.set and CHPROP leave objects on locked layers out, counted in `locked`: check it. Since 0.21.0 save, export and plot results also list in warnings what a file or image keeps only in part (a DWG linetype past 255 dash elements, dashes drawn continuous past the image dash limit), beside notSaved (which now also counts the older visual styles a 2007 DWG leaves out), and a model-space plot takes its paper units from the sheet (an ISO sheet in mm, an inch sheet in inches, whatever MEASUREMENT says).

## Evidence and maintenance

Basis: supplied Native MCP Project Plan, section 4, and CLI/MCP Integration
Reference, app-specific section, rechecked on 2026-12-07 against the upstream
source (CLI parser, MCP docs, packaging). This card is source-grounded guidance,
not a runtime-tested capability contract. The root flags of 0.21.0 are read in
source only: the catalog keeps plain `mcp` (os_only) until a reviewed catalog change
with a local preflight and probe of the pinned binary adopts them. Upstream: [MCP documentation](https://github.com/storytold/cadcraft/blob/main/docs/mcp.md).
Pin the source revision and executable hash, verify help/flags and current
`tools/list`, then run the app's non-sensitive acceptance fixture before real work.
