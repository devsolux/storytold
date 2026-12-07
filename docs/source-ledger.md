# Source ledger and verification scope

Review dates: **2026-10-12 to 2026-11-27** (each section names its own). The integration uses the attached project plan as its
architecture authority. Fresh public-document checks supplement its implementation
mechanics; they do not silently replace its decisions or prove native behavior.

## Supplied material, retained unchanged

| Document | SHA-256 | Use |
|---|---|---|
| [Native MCP Project Plan](sources/Claude_Code_Craft_Native_MCP_Project_Plan.md) | `fabea9691589f563c6f9f7a8df89d2d8b835ea933315ad4d6c1ad5b8dfd0cbc1` | Architecture authority: twelve direct, local headless stdio servers; one craft Skill; deterministic checks. |
| [CLI/MCP Integration Reference](sources/Crafting_Apps_CLI_MCP_Integration_Reference.md) | `3f0ec5724b801db503d10947c2e06c5a0c79e68f0996cb7684f10a77ef92f45c` | App facts and pitfalls only. Its proposed gateway/remote architecture is superseded by the Native MCP plan. |

Engineer **1.91.0 source** was inspected for AGENTS, Makefile, canonical build,
verification, cleanup and isolated-test patterns. Storytold adopts the useful
patterns, not Engineer's domain commands, server code, license or agents.

## Fresh primary-source checks

| Source | Checked topic | Important limit |
|---|---|---|
| [MCP schema 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/schema), [tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools), [changelog](https://modelcontextprotocol.io/specification/2026-07-28/changelog) | `Tool`: `type: "object"` required at the `inputSchema` root, `outputSchema` any JSON Schema, optional `title`, `icons` and `annotations`; `ttlMs` and `cacheScope` on `tools/list`; `initialize` replaced by `server/discover`. | The probe stays on the SDK's `legacy` mode because the Craft apps answer `initialize`; 2026-07-28 itself is not negotiated. Storytold ships no server, so no tool of its own exists to define. |
| [Claude plugin reference](https://code.claude.com/docs/en/plugins-reference), [marketplaces](https://code.claude.com/docs/en/plugins/create-marketplace) | Plugin metadata, skill layout, marketplace identity and plugin@marketplace installation. | Claude Code 2.1.282: strict validation, local-marketplace install and `plugin details` executed in an isolated config directory. |
| [Claude MCP](https://code.claude.com/docs/en/mcp) | Direct stdio, project scope, environment expansion, approval boundaries. | Concrete paths avoid unresolved placeholders. No undocumented Claude `cwd` field is generated; test actual host working directory. |
| [OpenAI plugin packaging](https://developers.openai.com/plugins/build/plugins) | Portable root `plugin.json` with OpenAI settings under `extensions.com.openai`; repo marketplace at `.agents/plugins/marketplace.json`. The `.codex-plugin/plugin.json` overlay is only a compatibility fallback, replaced by that extension, so it is not shipped. | This package distributes guidance and templates, not a remote MCP app. The ChatGPT desktop app was not tested. |
| [Codex CLI reference](https://learn.chatgpt.com/docs/developer-commands?surface=cli) | `codex plugin add <plugin[@marketplace]>`, marketplace source commands and local plugin inspection. | Codex CLI 0.162.0-alpha.17.2: local-marketplace install and Skill discovery executed in an isolated `CODEX_HOME`. |
| [Local Codex MCP](https://learn.chatgpt.com/docs/extend/mcp?surface=cli) | `[mcp_servers]` command/args/cwd TOML for local stdio. | The generator writes a new fragment; operator review/merge and runtime validation remain necessary. |
| [Portable plugin schema](https://agent-plugins.org/schemas/1.0.0/plugin.schema.json), [MCP schema](https://agent-plugins.org/schemas/1.0.0/mcp.schema.json) | Supported portable manifest fields and stdio descriptor shape. | Static checks cover the fields this project emits, not every possible host schema or feature. |
| [MCP SDK on PyPI](https://pypi.org/project/mcp/), [Client documentation](https://py.sdk.modelcontextprotocol.io/client/), [transports](https://py.sdk.modelcontextprotocol.io/client/transports/) | Current SDK 2.3.0; `Client`, `StdioServerParameters`, typed results and client lifecycle. | Installed and exercised by `make test-sdk` against the synthetic stdio fixture only, not against Craft binaries. |
| [Pinned SDK Client source](https://github.com/modelcontextprotocol/python-sdk/blob/v2.3.0/src/mcp/client/client.py) | `mode="legacy"` is the SDK's name for the initialize handshake; the official SDK drives it instead of a hand-written transport. | Deliberate for the plan's native initialize negotiation. In that mode the SDK's automatic input-required and header-mismatch resends do not apply. |
| [PhotoCraft development](https://github.com/storytold/photocraft/blob/main/docs/development.md) | Native roots and discovery hints, including `doc_render_preview` in current docs. | This differs from older `render_preview` references: discover live names, never substitute a hard-coded command. |
| [VectorCraft CLI source](https://github.com/storytold/vectorcraft/blob/main/apps/vectorcraft-cli/src/main.rs) | Explicit headless launch and native mode/flag context. | Source review is not proof of no GUI attach in an installed binary. |
| [PdfCraft README](https://github.com/storytold/pdfcraft/blob/main/README.md) | Single root, compact mode and explicit save/build considerations. | Optional MCP feature and actual flags must be tested on the installed build. |
| [EffectCraft MCP](https://github.com/storytold/effectcraft/blob/main/docs/mcp.md) | Native root restrictions, scripts and headless operation. | Actual denial behavior is an M3 test, not an assertion from a tool description. |
| [LightCraft MCP](https://github.com/storytold/lightcraft/blob/main/docs/mcp.md) | Compact discovery, library and import risks. | No persistent library, live connection or denoise service is enabled by default. |
| [FigCraft MCP](https://github.com/storytold/figcraft/blob/main/docs/mcp.md), [CLI](https://github.com/storytold/figcraft/blob/main/docs/cli.md), [CLI source](https://github.com/storytold/figcraft/blob/main/apps/figcraft-cli/src/main.rs) | Headless `mcp` with no file-root flag (only `--attach PORT` and the global `--no-system-fonts`), 18 tools, `inspect_document` without required parameters, page-unit coordinates, `.figcraft` save and PNG/JPG/SVG/WebP/PDF/`.fig` export. | Source review on 2026-10-14; the binary was not executed. The AppImage `cli` subcommand is documented but `setup` uses the tarball. |
| [WordCraft MCP](https://github.com/storytold/wordcraft/blob/main/docs/mcp.md) | `mcp --automation-read-root` / `--automation-write-root` (since 0.6.1): separate read and write roots covering every path a command opens or writes, existing folders required, links resolved before the check, `--connect` refused with them, the desktop app unconfined, path-less commands still edit the open document. | Source review plus a local probe of the pinned 0.6.1 binary with the flags and the operator's `setup --upgrade --replace` to 0.7.0 (see [verification](verification.md)); denial of a path outside a root is an M3 test, not asserted here. |

## Release-tag review of all twelve apps — 2026-10-12

Every app card was rechecked against that app's latest release tag, not `main`:
PhotoCraft v0.7.0, VectorCraft v0.9.0, FilmCraft v0.6.0, LightCraft v0.6.0,
PdfCraft v0.6.0, EffectCraft v0.8.0, DesignCraft v0.6.0, GridCraft v0.5.0,
WordCraft v0.5.0, DeckCraft v0.5.0, CADCraft v0.5.0 and SoundCraft v0.5.0. The
review read each CLI's `mcp` argument parser, MCP/agent docs, MCP tool
definitions, Windows/Linux/macOS packaging and release assets:

- Every catalog launch flag is accepted by the released CLI. WordCraft 0.5.0
  rejects the root flags that its `main` branch added after release, and
  FilmCraft 0.6.0 rejects them by test, so both stay `os_only`.
- Only macOS separates the CLI from the desktop app (`.app` plus a
  `<app>-cli-<version>-macos-universal.zip` asset listed in `SHA256SUMS.txt`).
  Windows MSI/portable ZIP and Linux `.deb`/`.rpm` packaging install the CLI.
  The ArtCraft Launcher is not documented in these repositories; its macOS
  behavior was observed locally (installed `.app` bundles contain no CLI).
- Card links are pinned to those tags. The catalog's `documentation` links still
  point at mutable `main`; changing them would invalidate existing probe
  fingerprints, so they change only with a reviewed catalog update.
  Superseded on 2026-10-13: card links point at `main` too, as AGENTS.md now
  requires.

This is source review, not binary testing; only PhotoCraft 0.7.0 was executed
(see [verification](verification.md)).

## FigCraft added — 2026-10-14

FigCraft postdates both supplied documents, which enumerate twelve apps. Its
catalog entry, card, acceptance scenario and release pin were derived from the
upstream `main` branch and the v0.5.1 release (tag commit
`c5830e4683408a16f0e9b7d8b246c805190e7e6a`): the CLI parser accepts `mcp
[--attach PORT]` and the global `--no-system-fonts` only, so the app is
`os_only` like the other eight unconfined apps, and the smoke tool is
`inspect_document`, whose parameters are all optional. The three pinned
archives (`figcraft-cli-0.5.1-macos-universal.zip`,
`figcraft-0.5.1-linux-x86_64.tar.gz`, `figcraft-0.5.1-windows-x64-portable.zip`)
were downloaded, matched the release's `SHA256SUMS.txt`, and each contains
exactly one `figcraft-cli` (159 MB universal on macOS); the macOS CLI is signed
and notarized by the same Apple team `DJ6XS33FX8` as the other apps
(`codesign` and `spctl` inspection only; the binary was not run). The daily
workflow's run 38583930461 later that day moved the pin to v0.6.0 (the CLI
parser and both docs files are unchanged between the two tags), signed its
three archives and ran `setup` for it on the Linux, Windows and macOS runners;
see [verification](verification.md).

`config/releases.json` is the reviewed pin set for `storytold.py setup`: tag and
tag commit from the GitHub API, the macOS CLI zip name/size from the release
assets, its SHA-256 copied from the release's `SHA256SUMS.txt`, the smoke tool
from the tag's MCP source, and the Apple team `DJ6XS33FX8` observed on the
notarized PhotoCraft CLI and `PhotoCraft.app`. At install time `setup` re-reads
the published sums and the binary's signature, so the manifest is a consistency
gate, not the sole authenticity root. The local installation lock must use full
immutable revisions and trusted executable hashes; this repository deliberately
does not invent binary pins.

## Release-tag recheck of the eight moved apps — 2026-10-14

Pull request #2 moved eight pins. Each card was rechecked against the new tag
the same way as on 2026-10-12 (CLI `mcp` parser, MCP docs and tool
definitions, packaging and release assets), with the tool counts from that
run's macOS probe:

- No app changed its `mcp` launch flags, so every catalog entry still matches
  the released CLI, and no tool was renamed or removed. Tool counts are
  unchanged except PhotoCraft (21 to 25).
- DeckCraft v0.6.1: packaging and CI only (upstream now signs its Windows
  builds; `setup` still verifies the Sigstore bundle). Card unchanged.
- DesignCraft v0.8.0: item-creating commands take `spread` (a body spread
  index or a parent-spread object); `script --help`; atomic image writes.
- EffectCraft v0.9.2: string ids, `list_fonts {variable}`, `inDelta` and
  `outDelta`, per-comp viewer resolution saved without an undo step, Linux
  font folders.
- FilmCraft v0.7.2: export results, jobs and queue items carry `offlineMedia`;
  the standalone CLI `export` and `render` exit 1 on offline media unless
  `--allow-offline`; `durationFrames`; clips snap to the frame grid. Still no
  root flag (`mcp` takes only `--bridge`, `--project`, `--demo`, `--data-dir`).
- LightCraft v0.7.1: `export` gains `.jxl`, flat `.psd`, `addToPhotos` and
  `photosAlbum` (Apple Events into the user's Photos library after a one-time
  macOS consent); import `onDeleted` defaults to `restore` instead of `skip`;
  a new `lightcraft-cli denoise-serve` network listener (not used); headless
  sessions load the SAM 3 model folder. `mcp` flags unchanged.
- PhotoCraft v0.8.2: four new document tools (`doc_place`, `doc_export_layers`,
  `doc_export_data_sets`, `doc_import_data_sets`); `command_batch`
  `stop_on_error` default and no-rollback recovery documented; `doc_inspect`
  mask fields; `image.duplicate` and `history.newDocument` for experiments;
  `--tga-bits` and Actions sets in the standalone CLI.
- WordCraft v0.7.0: `docs/mcp.md` documents CharProps/ParaProps (unknown
  field names are ignored); `convert --format wordml2003|flatopc`. The CLI has
  accepted `mcp --automation-read-root DIR --automation-write-root DIR` since
  v0.6.1 (confining the headless server only), which the 2026-10-12 review
  found absent at v0.5.0. Storytold 1.5.0 adds the two flags to WordCraft's
  catalog launch (`read_write`, like PhotoCraft, VectorCraft and EffectCraft);
  because that changes the registration `setup` writes, existing installs
  re-register with `setup --app wordcraft --upgrade --replace`.

Source review plus the run's probes; no card claim was verified by editing a
document on a developer machine.

## Release-tag recheck of the three apps moved by pull request #3 — 2026-10-14

The hand-triggered run 38588658915 (the first with WordCraft's root-flag
launch) moved DeckCraft to v0.7.0, PdfCraft to v0.8.0 and VectorCraft to
v0.11.0, signed their nine archives, verified on the three runners and merged
as `6fee7db`. Same recheck as above; no `mcp` launch flag changed:

- DeckCraft v0.7.0: a standalone `render-transition` subcommand; MCP docs and
  tools unchanged. Card unchanged.
- PdfCraft v0.8.0: a standalone `batch` subcommand and a password hint;
  `--root` and `--compact` unchanged; MCP docs unchanged. The release now
  publishes `pdfcraft-cli-0.8.0-linux-x86_64.tar.gz`, the manifest's preferred
  Linux asset name, which the Linux runner installed.
- VectorCraft v0.11.0: `command_run` and batch steps refuse unknown parameter
  keys (naming the nearest key); `command_batch` is capped at 256 steps and
  8 MiB of kept results, `atomic: true` makes a batch one undo step and a
  failing atomic batch restores documents but not files already written; one
  request line at most 16 MiB; `add_text` and the text commands report
  `overflow`; `links.list` notes images too large to decode; an older native
  file opens as `[Converted]` and a path-less save answers with a suggested
  name; `script.check` and `shortcutSet.read` read files under the read root
  without running them; new resources and 3D effect parameters. Launch flags
  unchanged (`--headless`, both roots).

## Release-tag recheck of the seven apps moved by pull request #4 — 2026-10-16

The scheduled run 38717981671 moved CADCraft to v0.7.0, EffectCraft to v0.10.0,
FilmCraft to v0.8.0, GridCraft to v0.7.0, LightCraft to v0.8.0, PhotoCraft to
v0.9.0 and SoundCraft to v0.7.0, verified on the three runners and merged as
`f49ce1e`; run 38883983466 changed only the review date (`5fc911a`). Same
recheck as above. Every catalog launch is still accepted, every smoke tool
still exists without required parameters, no tool was removed or renamed, and
every release keeps the three asset names the manifest expects:

- CADCraft v0.7.0: `mcp` adds `--lazy` and `--launch`, both only with
  `--connect` (`--launch` opens the desktop app on macOS); still no root flag.
  New `find_text` tool, `render` takes a `window`, and `inspect_drawing`
  reports `skipped` records. New AutoLISP: `(expr)` in `command_line` or
  `script`, `execute lisp` and `appload` run code whose `open`, `write-line`,
  `load` and `findfile` use the file system without a root check, so the card
  and the safety list treat it as a script.
- EffectCraft v0.10.0: CLI parser, MCP tools and `docs/mcp.md` unchanged; new
  engine commands only. Card unchanged except its recheck date.
- FilmCraft v0.8.0: CLI parser, MCP tools and `docs/agents.md` unchanged; one
  new engine command (`edit.rippleDeleteHead`). Card unchanged except its date.
- GridCraft v0.7.0: `mcp` still takes only `--connect`, `--in` and `--sample`;
  tools unchanged; `set_cell` accepts numbers and booleans and malformed
  `oneOf` arguments return -32602. Save now refuses an unknown extension,
  sheet names XLSX cannot hold, CSV/TSV over 512 MiB and HTML over 100,001
  rows. The card's "legacy .xls is refused" was wrong at both tags: BIFF8
  imports partially, and XLS, XLSB and ODS are all import-only.
- LightCraft v0.8.0: `mcp` flags and helper tools unchanged; `export` gains
  `rendereddng`, a linear 16-bit float DNG with the edit baked in.
- PhotoCraft v0.9.0: `mcp` parser and root semantics unchanged; the same 25
  tools. `doc_save`/`doc_export` take `dpxBits`, `doc_inspect` reports an
  adjustment layer's `{kind, params}`, `.kra`/`.krz` open import-only, and an
  `.ora` save that would lose content writes a copy and leaves the document
  unsaved (a path-less save refuses).
- SoundCraft v0.7.0: `mcp` adds `--automation-read-root DIR` and
  `--automation-write-root DIR` (existing folders, refused with `--connect`;
  the open session, plug-in loading and a `--connect` app are not covered).
  Other unknown `mcp` flags are still ignored, and `bounce_mix` has no
  replace guard. Tools unchanged. The catalog now launches SoundCraft with
  both roots (`read_write`), as 1.5.0 did for WordCraft, after local binary
  acceptance of the pinned 0.7.0 (see [verification](verification.md));
  because 0.6.1 ignored the root flags, `preflight` refuses a SoundCraft pin
  below 0.7.0.

Source review only; the seven new binaries ran only in the workflow's verify
jobs, not on a developer machine.

## Release-tag recheck of VectorCraft, moved by pull request #6 — 2026-10-16

The hand-triggered run 38932488545, the first with the split release workflow,
moved VectorCraft to v0.12.0 (tag commit `8bc6532`), verified it on the three
runners with the confined launch and merged #6 as `b7e243f`. Same recheck:

- The `mcp` parser and `crates/engine/src/file_access.rs` are unchanged:
  `--headless` and both roots keep their semantics; no new attach or listener
  flag. The same 32 tools; `doc_inspect` still needs no argument. The three
  manifest assets are published and match `SHA256SUMS.txt`.
- New: `list_commands`/`command_list` take `query`, `menu` and `brief`;
  `draw_path`/`draw_shape` take `dash`, `cap`, `join`, `opacity`, `name` and
  `effects` and may be `command_batch` steps (the reply adds `created`);
  `add_text` takes `vertical`; `export` adds `ai` (legacy per-artboard with
  `options.aiVersion: "7"`).
- Correction: the 2026-10-14 entry above and the card said a failing
  `atomic` `command_batch` restores the documents. The v0.12.0 docs describe
  the tool as an undo group only (`edit.undoGroup.begin`/`end`) whose steps
  that ran stay applied; the rollback that keeps the disk as written belongs
  to the engine command `command.batch` run through `command_run`. The card
  now says so.

## No pin moved for 1.5.3 — 2026-10-17

`config/releases.json` and `config/signatures.json` are unchanged since 1.5.2
(no release-workflow merge in between), so no card was due for a recheck and
every card is unchanged. 1.5.3 changes only Storytold's own `setup` and
`doctor` logic, which reads the host CLIs' documented `mcp add`/`get`/`remove`
behaviour already cited above.

## Release-tag recheck of all thirteen apps, moved by pull request #7 — 2026-10-18

The scheduled run 39116490412 found new releases of all thirteen apps and
failed while signing (a transient Rekor `409`, fixed in `e1e0781`); the
hand-triggered run 39167465003 signed all 39 archives, verified them on the
three runners and merged #7 as `37889e2`. Same recheck as above, between the
old and the new tag of each repository. Every catalog launch is still
accepted, every smoke tool still exists without required parameters, no tool
was removed or renamed, and every release keeps the three asset names the
manifest expects plus `SHA256SUMS.txt`:

- CADCraft v0.8.0 (`714111d`): `mcp` parser, MCP tools and `docs/mcp.md`
  unchanged (only `--connect` with `--lazy`/`--launch`, no root flag, unknown
  arguments refused; the same 12 headless tools). New
  `crates/engine/src/doc_path.rs`: a path stored in a drawing (xrefs loaded on
  `open` or reload, data links on `DATALINKUPDATE`) resolves beside it and is
  followed only on this computer or the drawing's own share, otherwise the
  xref stays Unresolved ("not opened"); paths given to `XATTACH`, `-XREF Path`
  or `DATALINK` are used as given; xref reads are capped at 1 GiB in total.
  Card adds the stored-path rule.
- DeckCraft v0.8.0 (`22db926`): `mcp` adds `--automation-read-root DIR` and
  `--automation-write-root DIR` (`apps/deckcraft-cli/src/automation_args.rs`;
  existing folders, each once, refused with `--connect`, the whole process
  confined; not covered: path-less commands, the font scan, the recovery
  folder and the desktop app). Plain `mcp` still starts unconfined and other
  unknown options are still refused. The same 25 tools; every tool refuses an
  argument outside its schema; `export` adds `gif` (`width`,
  `secondsPerSlide`, `loop`) and PDF `paper`/`orientation` for notes and
  handouts; `pointer` adds `tripleclick`/`contextclick`. Card corrected: the
  roots exist, but the catalog does not pass them.
- DesignCraft v0.9.0 (`7cb8b12`): the same two root flags with the same rules
  (`docs/mcp.md`, "Confining file access"; linked files a document names are
  checked too); plain `mcp` unchanged and unconfined. New `ime` tool (25 to
  26); an unknown tool argument or `execute`/`batch` params key is JSON-RPC
  -32602, and `batch` checks every step before the first runs; `new_document`
  adds `intent`, `units`, `startPage`, `slug` and `primaryTextFrame`; new
  engine command `file.exportPptx`. Paths stored in documents (links, data
  sources, book chapters, IDML package links) are followed only on this
  computer or the document's share, otherwise missing with the reason in
  `links.list`/Preflight; images inside SVGs are read only from `data:` URLs.
  Card corrected like DeckCraft's and adds the stored-path rule, PowerPoint
  export and the -32602 refusal.
- EffectCraft v0.11.1 (`2a01226`; there is no v0.11.0 tag): `mcp` parser and
  `crates/automation/src/confine.rs`, `tools.rs` and `backend.rs` unchanged, so
  both root flags keep their semantics (scripts, `control`, `ui_*` and
  `script_ui` still refused while confined); the same 36 tools and 382 engine
  command ids; `docs/mcp.md` unchanged. New: a footage path stored in a
  project resolves beside it and is followed only on this computer or the
  project's own share, otherwise it is marked missing unread
  (`file.findMissing`); a non-Unicode argument is a usage error; the bridge
  (not used here) no longer replays a mutation whose reply was lost. Card adds
  the stored-path rule.
- FigCraft v0.7.0 (`47438dd`): `mcp` adds `--automation-read-root DIR` and
  `--automation-write-root DIR` (repeatable, existing folders, refused with
  `--attach`; `crates/engine/src/file_access.rs` checks every engine file
  access, the app's own preference, recovery, plug-in and font folders
  excepted); plain `mcp` unchanged and unconfined. The same 18 tools; `batch`
  steps reference earlier results with `{"$step": n}`; `save_file` to a `.fig`
  path writes an export copy and leaves the document unsaved; `set_properties`
  returns `warnings`; `.fig` export now writes variables and shared styles,
  and the example documents were opened in other software. The release also
  ships `figcraft-server-*` tarballs, not used here. Card corrected (roots
  exist but are not passed; the `.fig` claim) and adds `$step`, the `.fig`
  copy and `warnings`. The 2026-10-14 rows above that say FigCraft has no
  file-root flag describe v0.5.1/v0.6.0.
- FilmCraft v0.9.0 (`4a69a03`): CLI parser, the 17 MCP tools
  (`crates/automation` identical) and `docs/agents.md` unchanged; `mcp` still
  takes only `--bridge`, `--project`, `--demo` and `--data-dir`. New
  (`docs/project-files.md`): media and proxy paths stored in a project,
  template or interchange file are followed only on this computer or the
  document's own share, otherwise they count as missing and render the
  offline slate; scratch folders named in a project are used only inside its
  folder or when chosen locally; Edit Original opens only media files. Card
  adds the stored-path rule.
- GridCraft v0.8.0 (`823c565`): `apps/gridcraft-cli`, `crates/mcp`,
  `docs/mcp.md` and `docs/cli.md` unchanged (`--connect`, `--in`, `--sample`;
  21 tools). Formulas over Excel's 8,192 characters or past 256 postfix
  nesting levels are now parse errors (an opened cell keeps its formula text
  and cached value); the `--connect` control channel closes on a malformed
  line. Card adds the formula limit.
- LightCraft v0.9.1 (`4f0b110`; 0.9.1 only fixes 0.9.0's web build): `mcp`
  flags unchanged (`--compact` accepted, unknown options refused; stdio now
  shuts down on an output failure); the same 17 compact tools. `export` gains
  `destinationMode` (`sameAsOriginal`) and lossy DNG; new `slideshow.*`,
  `print.*` (`print.exportPdf`) and `merge.hdrBatch` commands are reachable
  through `command_run`; merges write beside the first source photo. Card
  adds the writes into photo folders, settings-folder slideshow templates,
  the background `slideshow.export` and the overwriting `print.exportPdf`.
- PdfCraft v0.9.0 (`645016a`): `--root` (once, with a value) and `--compact`
  unchanged, `resolve_in_root` the same logic with clearer messages, unknown
  options refused, no connect flag. New `--automation-read-root` and
  `--automation-write-root` (`apps/pdfcraft-cli/src/automation_args.rs`) set
  separate read and write folders on top of `--root`; neither covers a
  `doc_print` printer job or a Keychain/Windows-store `sign_document`
  identity. Tools 163 to 170 (`text_word_count`, `page_transition_set`,
  `xfa_to_static`, four accessibility tools), nothing removed; the compact
  core and `doc_inspect` unchanged; `doc_flatten` of XFA fields removes the
  XFA. Card records the new flags (not passed), the XFA-removing edits and
  what roots do not cover.
- PhotoCraft v0.10.0 (`8407d9c`): `mcp` parser and root semantics unchanged
  (unknown flags still refused; roots apply only without `--bridge`);
  `crates/automation/src/workspace.rs` only tightens: `edit.keyboardShortcuts`
  and `brush.presets.importImage` paths are refused, stored Displace and Color
  Lookup smart-filter paths are re-checked at render time, and paths stored in
  a document are followed only locally or on its own share. The same 25 tools
  (`command_list` `filter` also matches keywords); `docs/mcp.md` unchanged.
  Card unchanged except its recheck date.
- SoundCraft v0.8.0 (`2578ea6`): no diff under `apps/`, `crates/automation/`
  or `docs/`; `crates/engine/src/file_access.rs` changed only in a test. Roots
  must exist, each flag once, refused with `--connect`; other unknown `mcp`
  flags are still ignored; still not covered: the open session, plug-in
  loading and a `--connect` app. New (`crates/engine/src/io.rs`): stored
  source and movie paths resolve through `craft-docpath`, so ones on another
  computer, a device or a URL are reported missing ("not opened"). The same
  17 tools; `bounce_mix` still has no replace guard. Card adds the stored-path
  refusal.
- VectorCraft v0.13.1 (`904f0fe`): the `mcp` parser and
  `crates/engine/src/file_access.rs` byte-identical; only unconfined headless
  sessions now keep PDF presets, ICC profiles and plug-ins beside the
  preferences. The same 32 tools; `doc_inspect`/`inspect_document` gain
  `ids`, `kind`, `limit` and `offset`; `command_batch` code and schema
  unchanged. The stdio server now honours `notifications/cancelled` (a queued
  call is dropped; a running export, flatten, bake or render stops at its
  next checkpoint and writes nothing), sends progress, and refuses other
  engine requests behind a call that has run 2 s with -32003. Card adds
  scoped inspection, the busy and cancel behaviour and that a confined server
  keeps no stores; "may not support active cancellation" is gone from the
  card and from the acceptance scenario.
- WordCraft v0.8.0 (`f2e15cf`): the `mcp` branch, `automation_args.rs` and the
  root checks unchanged (`file_access.rs` only exempts the desktop-only
  recovery store in a test); new reads go through `check_read`. The same 16
  tools; `get_text` now omits tracked deletions; new `file.rename` checks the
  file against both roots and the new name against the write root. Card adds
  both.

Four apps now ship root flags the catalog does not pass: DeckCraft 0.8.0,
DesignCraft 0.9.0 and FigCraft 0.7.0 (`--automation-read-root` and
`--automation-write-root`) and PdfCraft 0.9.0 (the same two on top of
`--root`). Their catalog launches are unchanged (plain `mcp`, `os_only`;
PdfCraft `single_root`); adopting the flags is a reviewed catalog change with
a local `preflight` and `probe`, as it was for SoundCraft and WordCraft. The
README legend, the `setup` messages and the safety list now say these apps
are launched without root flags rather than that they have none. Six releases
also follow paths stored in documents only on this computer or the
document's own share (CADCraft xrefs, DesignCraft links, EffectCraft footage,
FilmCraft media, PhotoCraft smart filters, SoundCraft sources). Source review
only; the thirteen new binaries ran only in the workflow's verify jobs, not on
a developer machine.

## DeckCraft, DesignCraft, FigCraft and PdfCraft launched with their root flags — 2026-10-18

A reviewed catalog change after the recheck above. Source, at the pinned tags:

- DeckCraft v0.8.0 and DesignCraft v0.9.0 add
  `apps/<app>-cli/src/automation_args.rs` in that tag (no earlier tag has
  it). Each flag is given once (`--flag DIR` or `--flag=DIR`), the folders
  must exist, `--connect` with them is an error and the whole server process
  is confined. Their `docs/mcp.md` ("Confining file access") lists every
  read and write command; DesignCraft also checks the files a document
  names. Not covered: path-less commands, the system font scan, the recovery
  folder and, for DesignCraft, `file.print` to the system spooler.
- FigCraft v0.7.0 adds the flags (commit `ac4b98d`, first in that tag): each
  repeatable, existing folders, refused with `--attach`. Every engine file
  access goes through `crates/engine/src/file_access.rs` (enforced for the
  engine by `clippy.toml`); the app's own preference, recovery, plug-in and
  font folders are excepted.
- PdfCraft v0.9.0 takes the root flags out of the `mcp` arguments before
  `validate_options` sees the rest (`apps/pdfcraft-cli/src/main.rs`,
  `automation_roots`), so their order next to `--root` and `--compact` does
  not matter. With `--root` both apply: a path must be inside `--root` and
  inside the matching automation root (`docs/mcp.md`). Without `directories`,
  `text_font_files` then searches the read root instead of the installed
  fonts.
- Older releases of all four refuse unknown `mcp` options (DeckCraft v0.7.0
  `unknown mcp option`, FigCraft v0.6.0 `unknown option`, and the same for
  DesignCraft v0.8.0 and PdfCraft v0.8.0), so an older pin would fail to start
  rather than run unconfined.

Decision: DeckCraft, DesignCraft and FigCraft move from `os_only` to
`read_write` with the same two flags as WordCraft and SoundCraft. PdfCraft
moves from `single_root` to `read_write`: it keeps `--root {work}` as an
extra fence and adds `--automation-read-root {work}` and
`--automation-write-root {outputs}`, so it reads the workspace and writes
only `outputs/`, no longer `inputs/` or `receipts/`. `single_root` is gone
from the catalog. `ROOTS_SINCE` in `storytold_tools/catalog.py` now names
DeckCraft 0.8.0, DesignCraft 0.9.0, FigCraft 0.7.0 and PdfCraft 0.9.0, so
`preflight` refuses an older pin before anything starts and `setup`
upgrades it. Local acceptance, including a denial outside the read root for
all four and outside the write root for PdfCraft, is in
[verification](verification.md). Nine apps now run with roots; FilmCraft,
LightCraft, GridCraft and CADCraft remain user-wide.

## Release-tag recheck of all thirteen apps, moved by pull request #8 — 2026-10-21

Upstream published new releases of all thirteen apps between 2026-10-20 14:34
and 2026-10-21 07:46 UTC. The hand-triggered run 39574679446 on `656515b` (the
first with the refresh retries and the run summaries) pinned, signed and
verified them on the three runners and merged #8 as `658e26f`. Same
recheck as above, between the old and the new tag of each repository, by `git
diff` and `git show` on blob-less clones; nothing from upstream was built or
run. Every catalog launch is still accepted with unchanged meaning, every smoke
tool still exists without a required parameter, no tool was removed or
renamed, and every release keeps the three asset names the manifest expects
plus `SHA256SUMS.txt`. Five ranges span a version that was never tagged or
released (CADCraft 0.9.0, EffectCraft 0.12.x, PdfCraft 0.10.0, PhotoCraft
0.11.0, SoundCraft 0.9.x), so each is one move. The releases also ship Arch
`linux-{x86_64,aarch64}.pkg.tar.zst` packages and, for DesignCraft, FigCraft,
GridCraft, PhotoCraft and SoundCraft, a new `freebsd-aarch64.tar.gz`; none is
used here.

- CADCraft v0.10.0 (`e86eacf`; no v0.9.0 tag or release, `b23d362` "Release
  0.9.0" only bumps the version inside the range): `mcp` parser unchanged
  (`parse_mcp_args`: only `--connect HOST:PORT`, once, with `--lazy`/`--launch`
  that need it; anything else `mcp: unknown argument`; plain `mcp` headless,
  no root flag); `crates/engine/src/doc_path.rs`, the AutoLISP file
  functions, `crates/mcp/src/server.rs` and `backend.rs` unchanged. The same
  12 headless tools (15 definitions with the bridged `screenshot`,
  `ui_inspect`, `ui_click`); the one schema change is `query_entities`
  `selected?: boolean` (the current selection in the active space, combined
  with `type`/`layer`/`window` before paging; an empty selection returns no
  entities; `"true"` or `1` is -32602). New engine commands through
  `execute`: `shapes` (closed polylines, circles, full ellipses and closed
  splines: perimeter, area, centroid, winding, first self-intersection,
  `tolerance?`), BURST, TXT2MTXT, BREAKLINE, MOCORO, ALIASEDIT (reads a
  `.pgp`), HATCHEDIT add/remove; `dist`/`id`/`list` report Z. `docs/mcp.md`
  adds the `shapes` and `selected` rows, `docs/customization.md` is new. New
  write: system variable `AUDITCTL` (default 0) at 1 makes `audit` and
  `recover` write `<drawing>.adt` beside a drawing that has a path (an
  unsaved drawing writes nothing). `open` is described as DXF, but at both
  tags the reader takes DXF (ASCII or binary) and DWG by content and
  SVG/SVGZ by name; an imported SVG leaves the drawing without a file name,
  and the result's `warnings` now name what the import left out. Card
  corrects `open`'s formats and adds `selected`, `shapes` and the `.adt` log.
- DeckCraft v0.9.0 (`fe510bd`): the `mcp` branch of
  `apps/deckcraft-cli/src/main.rs`, `automation_args.rs` and
  `crates/engine/src/file_access.rs` unchanged (`--connect`, `--sample`, both
  root flags once, existing folders, refused with `--connect`, the whole
  process confined; other options `unknown mcp option`); `crates/mcp`
  byte-identical, so the same 25 tools and schemas; `docs/mcp.md` unchanged.
  Engine: `file.open`/`file.openBytes`, and so `open_presentation`, return
  `lostSlides` next to `damagedMedia` (an unreadable `.pptx` slide is left out
  and the title gets "(Repaired)"); `file.export` and `file.render` take
  `transparentBackground` (PNG only), which the MCP `export` and
  `render_slide` schemas do not, so a transparent PNG goes through
  `run_command file.export`; `shape.move`, `shape.resize` and
  `shape.setBounds` clamp sizes to 0..15,840 pt and positions to ±100,000 pt;
  `comment.delete` refuses an `index` that is not a non-negative integer
  (0.8.0 cleared the slide's comments instead); `shape.editPoints` is
  undoable; native saves keep imported chart parts. Card adds `lostSlides`,
  the transparent-PNG route, `comment.delete` and the geometry limits.
- DesignCraft v0.10.0 (`15a2f3c`): the `mcp` branch of `main.rs`,
  `automation_args.rs`, `crates/engine/src/file_access.rs` and `io.rs`
  unchanged (`--connect PORT`, `--sample`, both root flags; unknown options
  refused); `crates/mcp` byte-identical, the same 26 tools. `docs/mcp.md`
  adds that `story.replaceRange` refuses an offset inside a character, an
  `end` past the story or `start` after `end`, with the story length in bytes
  and the story unchanged (0.9.0 snapped and clamped; `cmd/text.rs`);
  `docs/agents.md` adds `\u000b` as a forced line break in text parameters
  and a "Parent pages" section. New commands `layout.parents.delete {id}`
  (the parent's shared artwork and its assignments go in one undo step, local
  overrides stay as ordinary items) and `font.reload {}` (rescans the
  installed font folders, fixed paths the roots do not check, without an
  undo step). `file.package` writes the packaged `.designcraft` and IDML
  links relative to the package (`Links/<name>`), resolved beside the
  document on open through the same `io` checks; `links.copyTo` keeps full
  paths. `links.list` lists anchored and inline images; `object.stroke`
  refuses malformed `type` objects; the IDML, DOCX, RTF, Tagged Text and ASE
  importers clamp non-finite values. Card adds the `replaceRange` refusal,
  `\u000b`, the relative package links, `layout.parents.delete` and
  `font.reload`.
- EffectCraft v0.13.0 (`de3fec2`; no v0.12.x tag): the `mcp` branch of
  `apps/effectcraft-cli/src/main.rs` unchanged (`--autosave | --bridge PORT`,
  both root flags repeatable, unknown options refused); the only parser
  change is the render-only `--progress` flag, which `mcp` accepts and
  ignores like `--gpu`. `crates/automation` tree-identical (`tools.rs`,
  `confine.rs`, `backend.rs`): the same 36 tools and 382 engine command ids,
  scripts, `control`, `ui_*` and `script_ui` still refused while confined;
  `docs/mcp.md` unchanged. `docs/agents.md` adds variable-font named
  instances and `render --template --values` filling a Media Replacement
  control. Behaviour: a saved project records each comp's current time
  (`compTimes`, editor state older versions ignore) and reopens there;
  `anim.applyPreset` and the property and link paste commands resolve
  `effects/<match name>[#n]/<property>` paths; `keys.delete` returns the
  number of keys removed; a pasted mask or shape path on Position becomes a
  2 s motion path; the Linux/BSD font scan honours `FONTCONFIG_PATH`, still
  outside the roots. Card adds the saved comp times, the `keys.delete` count
  and the match-name effect paths.
- FigCraft v0.8.0 (`594dc8c`): `apps/figcraft-cli/src/args.rs`
  byte-identical; the `mcp` branch keeps `[--attach PORT]` and the two
  repeatable root flags, refuses positionals and `--attach` with roots, and
  builds the same `file_access::Roots`. New: `info`, `export`, `convert`,
  `render` and `run` take the same two flags (`docs/cli.md`, "Confining a
  run"; not used by the catalog). `crates/engine/src/file_access.rs` changes
  only a refusal's wording: a path whose existing prefix resolves into a
  root gets the OS reason (`automation path rejected: <path>: <why>`) and a
  link leading out of a root is outside; the roots' meaning and the
  uncovered folders are unchanged. `crates/mcp` identical except one
  `create_node` description: the same 18 tools, the 32 MiB line limit and
  -32600. New engine commands behind `run_command`: `text.missingFonts`,
  `text.rescanFonts`, `text.loadFont {path | data}` (read through
  `file_access::read_capped`, so confined), `text.refit`, `pref.uiScale`,
  `pref.startOnHome`. Behaviour: an effect object with a key the effect does
  not read is refused naming the keys it takes (#851); an explicit edit of a
  variable-bound field detaches that field's variable; `get_node` and
  `inspect_document` carry `pluginData`; `vector.create` and `create_node
  {type: vector}` scale the path to `width`/`height` and refuse an empty path
  or a size of 0; `variable.import` also reads top-level `variables` and
  `variableCollections`. The release ships the `figcraft-server-*` tarballs
  again. Card adds the CLI-subcommand roots, the font commands, the
  effect-key refusal, the variable detaching, `pluginData` and the vector
  sizing rule.
- FilmCraft v0.10.0 (`cdf43fd`): the `mcp` branch of
  `apps/filmcraft-cli/src/main.rs` unchanged, still refusing every option but
  `--bridge`, `--project`, `--demo` and `--data-dir` (exit 2), so a root flag
  is still rejected; the CLI's `exec` refuses dotted params past 64 nesting
  levels and `render` a non-finite `--seconds`/`--scale`. `crates/automation`:
  the same 17 tools; the one code change is `doc_inspect`, which now inspects
  the sequence `project.activeSequence` names, so its pair is consistent in
  bridge mode too (#1477). The same 413 engine command ids. `file.exportMedia`
  without `wait` returns `{job, path, poll: "jobs.list", cancel:
  "jobs.cancel"}` (`docs/agents.md`: `export.queue.list` lists the Export
  Queue only); `timeline.setTrack` takes `label` and `sequence.inspect` tracks
  report it; `effects.toggleAnimation` creates a missing parameter from its
  default; a `.3dl` LUT with an input mesh outside 2-256 values is refused.
  `docs/project-files.md` unchanged, so the stored-path rule stands. Card
  adds the export-without-wait result and the consistent `doc_inspect` pair.
- GridCraft v0.9.0 (`a2cc4b4`): `apps/gridcraft-cli`, `crates/mcp`,
  `docs/mcp.md` and `docs/cli.md` byte-identical (`--connect`, `--in`,
  `--sample`, each with a value; no root flag; the same 21 tools,
  `inspect_workbook` with an empty schema). Engine: `execute_command
  file.open {csvAsText: true}` keeps every CSV/TSV/TXT field as text
  (`open_workbook` has no such parameter); signed and doubly-`$`
  whole-row/column ranges (`+1:+3`, `$$A:$$C`) are refused; defined and table
  names are at most 255 characters; `insert.pivotTable` refuses an unknown
  value-field `func`; custom numeric filters match numbers only, hiding
  blank and text rows; `range.fill` gives each cell the number format typing
  there would; `.xls` import skips dialog sheets and reads WINDOW2.
  Pre-existing and missing from the card: `save_workbook`/`file.save` with a
  `.pdf` path is a print of the active sheet (Page Setup applies) that
  leaves the workbook's own file and unsaved state untouched, while the
  unknown-extension error names only .xlsx/.csv/.tsv/.json/.html. Card
  corrects the save sentence and adds the CSV-as-text open, the new refusals
  and the filter rule.
- LightCraft v0.10.0 (`a2a4138`): `apps/lightcraft-cli`, `crates/mcp` and
  `docs/mcp.md` byte-identical (`mcp [--connect [ADDR]] [--demo] [--library
  DIR] [--compact] [--headless] [FILES…]`, other options refused; no root
  flag); the same 17 compact tools. Behaviour: opaque 8-bit PNG, TIFF and
  WebP exports are written without an alpha channel, real transparency is
  kept (#1670); `photo.rename` refuses a `start` out of range; `print.set
  page` gains `pageNumbers`, `pageInfo` and `cropMarks`; slideshow and print
  colour strings must be six hex digits; model downloads honour the connect
  timeout and Cancel; the denoise cap rises to 110 MP; a catalog snapshot
  with an out-of-range `seq` is refused as corrupt; the new "last merge
  settings" in prefs.json are written only by the desktop merge dialog. Card
  adds the alpha-free exports; otherwise unchanged except its recheck date.
- PdfCraft v0.10.1 (`b77d570`; no v0.10.0 tag): `automation_args.rs`,
  `crates/automation/src/file_access.rs` and `mcp.rs` byte-identical; in
  `main.rs` the `mcp` function, `automation_roots`, `validate_options` and
  `MCP_OPTIONS` are untouched (`--root` once with a value, `--compact`, both
  root flags, unknown options refused before any file is read; `--root`
  applies on top of both roots), and `resolve`, `resolve_in_root` and
  `check_roots` in `crates/automation/src/lib.rs` are outside every hunk.
  Tools 170 to 171: `page_reverse`, nothing removed or renamed;
  `page_duplicate` takes `at`; `doc_set_info` also sets custom properties,
  listed by `doc_info` under `custom`; `form_fields` and `form_set_props`
  handle push-button captions; `doc_export_office` reports `truncated`. The
  compact core is the same fifteen tools plus `tool_search` and `tool_call`;
  `doc_inspect` still has no required parameter. Saving
  (`crates/platform/src/staging.rs`, every tool write): a read-only target is
  refused before anything is written, a replaced file keeps its Unix mode
  and macOS/Windows creation date; a file whose cross-reference index had to
  be rebuilt on open is written in full even without edits (#1937);
  `doc_close` refuses a new or recovered document with unsaved state even
  after undo unless `discard_changes` (#2346). Redaction: `redact_apply`
  removes the replies of the annotations it removes (#2659), clears image
  pixels under the marks (#3368), walks the structure tree from the parent
  and ID trees too and refuses, with the document unchanged, a tagged PDF
  whose tree it cannot clean (#2447, #3302); `text_edit` refuses a rewrite
  that would remove text drawn as a clipping path (#3447); in AES-256 files
  `/Perms` limits an edited `/P`. `docs/mcp.md` adds "Install and register".
  Card completes the compact-core list, corrects the save sentence (full
  rewrites, read-only refusal, `doc_close`) and adds the redaction and
  `text_edit` refusals.
- PhotoCraft v0.11.1 (`46e538b`; no v0.11.0 tag, `cd79a5a` "Release 0.11.0"
  is only a commit, and 0.11.1 adds the FreeBSD build fix):
  `apps/photocraft-cli` byte-identical (`mcp` takes `--bridge`,
  `--control-token`, `--control-token-file` and the two root flags, any other
  flag `unknown flag` with exit 2; roots apply only without `--bridge`);
  `crates/automation/src/server.rs` identical, the same 25 tools;
  `workspace.rs` changes only how a file inside the write root is replaced
  (the old file's extended attributes are copied through the two open
  descriptors, nothing reaches outside the root); `files.rs` reports open
  warnings for a `.pcraft` as for imports; `docs/mcp.md` adds "Install and
  register", its tool and cancellation sections unchanged. Engine, through
  `command_run`: `file.saveACopy` whose `path` is the document's own file is
  refused unless `overwrite: true` (#7437); a `.pcraft` with out-of-range
  numbers is refused on open (#6862); `edit.presets.exportImportPresets`
  moves tool presets as in-memory `data`, no path; `filter.cameraRaw`
  exposure is clamped to -5..5. Card adds the `file.saveACopy` guard.
- SoundCraft v0.10.0 (`e894076`; no v0.9.x tag or release):
  `apps/soundcraft-cli` (`main.rs`, `automation_args.rs`),
  `crates/engine/src/file_access.rs` and the confinement section of
  `docs/mcp.md` unchanged (`--connect`, `--demo`, both roots once, existing
  folders, refused with `--connect`; other unknown `mcp` flags still ignored).
  The same 17 tools; `batch` takes at most 1000 `calls` (`maxItems`) and
  refuses a longer list as `isError` before any call runs (0.8.0 ran the
  first 1000 and dropped the rest silently). `crates/engine/src/io.rs`: a
  session backup (`Backups/<name> backup <n>`) is checked against the write
  root and never replaces an existing entry or follows a link
  (`create_new`); a `.scraftz` bundle whose sources share one file loads them
  all; `automation.clear` with an unknown `param` is refused instead of
  clearing every lane. The 0.8.0 stored-path rule is unchanged; `bounce_mix`
  still has no replace guard. Card adds the batch limit and the backup rule.
- VectorCraft v0.14.0 (`ad05669`): the `mcp` parser,
  `crates/engine/src/file_access.rs` and `crates/mcp/src/server.rs` (the
  -32003 busy refusal after 2 s, `notifications/cancelled`, the 256-step,
  8 MiB and 16 MiB limits) byte-identical; a confined server still keeps no
  preset, profile or plug-in store. The same 32 tools; `export` passes
  `scale` to `document.export` only for a raster format
  (`named_export_params`), so it no longer resizes a DXF; `open_file` also
  reads Targa. `crates/mcp/src/intake.rs`: a parse error or overlong line now
  waits for room in the 64-line queue instead of being answered at once.
  `docs/mcp.md` (+352 lines): `document.export`, `serialize`,
  `exportSelection` and `exportForScreens` refuse a `.ait` path or `format:
  "ait"` naming `file.saveAsTemplate` (which refuses `aiVersion: "7"`);
  `edit.clearHistory` removes every undo and redo step; `SOURCE_DATE_EPOCH`
  pins the time PNG, PDF, EPS, `.ai`, zip and `.vectorcraft` output records,
  an encrypted PDF still differs (`crates/doc/src/metadata.rs`); a PDF
  export, `.ai` save or `file.print` leaves out an undecodable image and
  warns once; a document on a Windows mapped drive finds its links on the
  share behind it (`document_path_with`/`share_path`); numbers given as text
  are refused by the Object-menu, blend, envelope, mesh and `path.*`
  commands; `object.objectsOnPath.*`, `object.path.simplify`, library groups
  and exporter plug-ins (`format: "plugin.<id>"`, unreachable confined) are
  new. Card adds the raster-only `scale`, the `.ait` refusal, Targa,
  `SOURCE_DATE_EPOCH`, `edit.clearHistory`, the undecodable-image warning and
  the stored-link rule.
- WordCraft v0.9.0 (`2e6db0b`): the `mcp` branch of
  `apps/wordcraft-cli/src/main.rs` (`--connect`, `--author`, both roots
  through `automation_args.rs`; roots or `--author` with `--connect` refused;
  other options refused by `validate_options`), `automation_args.rs`,
  `crates/engine/src/file_access.rs` and `crates/mcp/src/server.rs`
  unchanged. The other CLI subcommands gain `--password`, `--password-file`,
  `WORDCRAFT_PASSWORD` and `run --script FILE|-` (a JSON job file, at most
  4 MiB; `docs/mcp.md` "Scripts from the command line"); neither reaches
  `mcp`. The same 16 tools; `open_document` gains an optional `password`
  forwarded to `file.open` and says a protected file without it fails asking
  for one; `file.open`, `file.save`, `file.saveAs` and `file.encrypt` take
  `password` at this tag, and a document opened with one is saved with it
  again (`file.encrypt` with null or "" saves it plain).
  `crates/engine/src/io/safe_save.rs`: where the folder refuses the temporary
  file a safe save needs (macOS privacy-protected or read-only folders), a
  new file is written directly (removed again on failure) and an existing
  file is left unchanged with an error saying so; the write-root check
  happens before either. Card adds the password and the save fallback.

No catalog launch, smoke tool or `ROOTS_SINCE` minimum changes: DeckCraft
0.9.0, DesignCraft 0.10.0, FigCraft 0.8.0 and PdfCraft 0.10.1 are above their
root-flag minimums, SoundCraft still ignores unknown `mcp` flags, and
FilmCraft, LightCraft, GridCraft and CADCraft still ship no root flag. Neither
`skills/craft/SKILL.md`, the workflow references nor
`tests/native/acceptance.json` names a tool these releases changed.
Release-note claims that were not confirmed in source stayed out of the
cards. Source review only; the thirteen new binaries ran only in the
workflow's verify jobs, not on a developer machine.

## Release-tag recheck of the eight apps moved by pull request #9 — 2026-10-23

Upstream published new releases of eight apps between 2026-10-21 18:12 and
19:57 UTC, after that day's scheduled run. The scheduled run 39762354104 on
`44fea38` pinned, signed (24 archives, no retry) and verified them on the three
runners and merged #9 as `9e54271`; 1.5.5 shipped them with this recheck still
pending. Same recheck as above, between the old and the new tag of each
repository, by `git diff` and `git show` on blob-less clones; nothing from
upstream was built or run. Every catalog launch is still accepted with
unchanged meaning, every smoke tool still exists without a required parameter,
no tool was removed or renamed, no root flag appeared for GridCraft or
LightCraft, no range spans an untagged version, and every release keeps the
three asset names the manifest expects, at the manifest's byte sizes, plus
`SHA256SUMS.txt`. EffectCraft, GridCraft and SoundCraft are version-only
releases (the version bump, a `.coderabbit.yaml`, CI moved to shared
`craft-common-actions` workflows); DesignCraft and PdfCraft carry one engine
change each; FigCraft, LightCraft and PhotoCraft several. Several release
notes record that `freebsd-aarch64.tar.gz` was dropped (the emulated build ran
past the shared workflow's 5-hour limit, craft-common-actions#39); nothing
here uses it. All eight repositories have since tagged newer versions
(DesignCraft v0.12.0, EffectCraft v0.15.0 and v0.16.0, FigCraft v0.10.0,
GridCraft v0.11.1, LightCraft v0.12.0 and v0.13.0, PdfCraft v0.12.0 and
v0.13.0, PhotoCraft v0.13.0 and v0.14.0, SoundCraft v0.12.1), which the next
daily run pins; each will need this recheck again.

- DesignCraft v0.11.0 (`4d62a50`): the `mcp` branch of `main.rs`,
  `automation_args.rs`, `crates/engine/src/file_access.rs`, `io.rs`,
  `crates/mcp`, `docs/mcp.md`, `docs/agents.md`, `release.yml` and
  `packaging/` byte-identical to v0.10.0 (`--connect PORT`, `--sample`, both
  root flags; unknown options refused; the same 26 tools, `inspect_document`
  without parameters). Twelve commits, almost all CI (SonarCloud, CodeRabbit,
  `cargo xtask ci`, the shared nix workflow) and licence notices for the PDF
  reader. The one engine change (#876) moves placed-PDF reading from the
  pdfcraft-vendored hayro crates to craft-libs `craft-pdf`
  (`89dcbb3`), with a 512 MiB input bound (`docs/pdf-backend.md`):
  `file.place` (`cmd/file.rs`) and `links.relink`, `links.relinkFolder` and
  `links.update` (`cmd/links.rs`, `reload`) refuse a larger PDF before
  parsing it, as an ordinary error naming the command or the path.
  `file.exportPdf` (`cmd/export.rs`, `rasterize_layered`) now fails, naming
  the placed file and the reason (`PdfRasterError` in `crates/render`:
  missing page, layers not hidden, image decode, unsupported font, truncated
  content), when a placed PDF with hidden layers cannot be rasterized, where
  0.10.0 skipped the item and exported the page as stored; the "exported as
  images" warning is unchanged, and `book.exportPdf` and `file.print` do not
  take that path. No new command (`pdf_page_box` is test-only). No untagged
  version in the range; a v0.12.0 tag already exists upstream. The release
  drops `freebsd-aarch64.tar.gz` (5-hour CI limit, craft-common-actions#39)
  and keeps the three manifest assets plus `SHA256SUMS.txt`. Card adds the
  512 MiB PDF bound on `file.place`/`links.*` and the `file.exportPdf`
  failure on unrasterizable layered PDFs.
- EffectCraft v0.14.0 (`26b4019`; no v0.13.x tag between): ten commits, six
  files, none under `apps/`, `crates/`, `docs/` or `.github/` (all four
  subtrees identical to v0.13.0). The `mcp` branch of
  `apps/effectcraft-cli/src/main.rs` is byte-identical (`--autosave | --bridge
  PORT`, both root flags repeatable, unknown options refused before anything
  runs, `--autosave` with `--bridge` refused); `crates/automation` unchanged
  (`tools.rs`, `confine.rs`, `backend.rs`): the same 36 tools, `doc_inspect`
  with an empty schema, the same 382 engine command ids, scripts, `control`,
  `ui_*` and `script_ui` still refused while confined; `docs/mcp.md` and
  `docs/agents.md` byte-identical. The diff is the version bump (36 workspace
  crates in `Cargo.lock`, no dependency moved), a README that drops its After
  Effects/Adobe comparisons and trademark footnote (306 "built-in" effects;
  parity figures now cite `docs/target-app-parity.md`), a `.coderabbit.yaml`
  that skips Dependabot PRs, a `sonar-project.properties` (its projectKey
  still names craft-launcher) and `packaging/freebsd/package.sh` building
  aarch64 with 16 codegen units and no LTO after the emulated VM ran past its
  5-hour limit; the release nevertheless carries `freebsd-x86_64.tar.gz`
  only. `release.yml` still delegates to `craft-common-actions` at `@main`.
  Card unchanged except its recheck date.
- FigCraft v0.9.0 (`28de91d`): `apps/figcraft-cli` byte-identical (`args.rs`,
  `main.rs`, `files.rs`); the `mcp` branch keeps `[--attach PORT]` and the two
  repeatable root flags, refuses positionals, unknown options and `--attach`
  with roots, and builds the same `file_access::Roots`;
  `crates/engine/src/file_access.rs`, `crates/mcp` (the same 18 tools, the
  32 MiB line limit, -32600, `$step`), `docs/mcp.md`, `docs/cli.md` and
  `.github/workflows/release.yml` are identical too. No version in the range
  went untagged (0.8.0 → 0.9.0 in the release commit). Engine changes behind
  `run_command`: `component.combineVariants` dedupes its ids and refuses,
  naming the reason, variants already in a set (it used to nest a set in a
  set), library copies, components inside an instance and a component with
  one inside it, names the set from the first variant's path before its last
  `/` (else "Component N") and renames bare variants "Property 1=Default",
  "Property 1=VariantN"; `component.addVariant` on a lone main component
  makes it a set of itself and adds the variant in one undo step (#903).
  `file.save`/`file.saveAs` to a new path give an untitled document, or one
  still titled as its old file stem, the new file's stem before writing, and
  `file.open` replaces a stored "Untitled" with the stem (#935).
  `Color::parse_css` refuses `rgb()`/`hsl()` forms with a malformed alpha or
  more than four arguments (#911); `trim_num` prints huge whole numbers
  exactly; SVG export keeps Title Case across styled runs; `ellipse` rings
  keep open subpaths open. Linux window decorations move to the shared
  `craft-window` crate (desktop app only). The release drops
  `freebsd-aarch64` and keeps the three catalog assets plus `SHA256SUMS.txt`.
  Card adds the `combineVariants` refusals and naming, `addVariant` on a lone
  component, the CSS-colour refusal and the save-adopts-filename rule.
- GridCraft v0.10.0 (`2ebdf16`): a CI-only release. Between v0.9.0 and
  v0.10.0 the diff is four files: `.coderabbit.yaml` (new; skips CodeRabbit
  on Dependabot pull requests), `.github/workflows/nix.yml` (the flake check
  now comes from `storytold/craft-common-actions/.github/workflows/nix.yml@main`)
  and the 0.9.0 → 0.10.0 bump in `Cargo.toml` and `Cargo.lock`, made in the
  release commit itself (no untagged version in the range). `apps/gridcraft-cli`,
  `crates/*`, `docs/`, `packaging/` and `.github/workflows/release.yml` are
  byte-identical: `mcp` still takes only `--connect`, `--in` and `--sample`,
  each with a value, no switches, unknown options and extra positionals
  refused (`main.rs:497-499`, `:126`); plain `mcp` opens a blank headless
  session (`main.rs:516`); no root flag. The same 21 tools in the same
  `tools/list` order, `inspect_workbook` with an empty schema
  (`tools.rs:137-143`); nothing added, removed or renamed, no schema change,
  no new command, no new disk write. `file.save`/`file.saveAs` with a `.pdf`
  path is still a print of the active sheet (`cmd/file.rs:107-109`), the
  unknown-extension error still names only .xlsx/.csv/.tsv/.json/.html
  (`io.rs:199`), HTML export still stops at 100,001 rows (`io.rs:409`) and
  CSV/TSV at 512 MiB. Release v0.10.0 (2026-10-21) carries
  `gridcraft-0.10.0-linux-x86_64.tar.gz`, `gridcraft-cli-0.10.0-macos-universal.zip`,
  `gridcraft-0.10.0-windows-x64-portable.zip` and `SHA256SUMS.txt`; its notes
  drop the FreeBSD aarch64 build, which Storytold does not pin. Card
  unchanged but for the date.
- LightCraft v0.11.0 (`ec0cda9`): the `mcp` parser in `apps/lightcraft-cli/src/
  main.rs` is outside every hunk (`mcp [--connect [ADDR]] [--demo] [--library
  DIR] [--compact] [--headless] [FILES…]`, other options refused; no root
  flag); the same 17 compact tools, `doc_inspect` still without a required
  parameter, no property changes. `crates/mcp/src/tools.rs` marks `export`,
  `render_photo` and the bridged `screenshot` `destructiveHint: true` and says
  that `path` replaces an existing file while a catalogued original or its XMP
  sidecar is refused with nothing written (#2152); `docs/mcp.md` calls the
  annotations client hints, not a sandbox. Headless `export` still writes PNG
  for a `path` naming no format, but `bitDepth` is checked against the format
  written (#1966), and `app.export` refuses a depth its format lacks (#1952).
  Engine: `photo.reload` is split into plan/probe/apply (`cmd/reload.rs`; in
  the app `{background: true, count}` unless `wait: true`);
  `metadata.reverseGeocode` takes `maxDistance` and reports `nearestCity`
  (#2242); `crop.aspect` keeps the crop's orientation and takes `orientation`
  (#2253); Constrain Crop tightens the stored crop (#1927); `index`,
  `component` and mask `id`/`ids` must be non-negative integers, refused
  before any change (#2100, #2101); a brush stroke lays at most 2,000,000 dabs
  (#1520); Lightroom import reads `.lrcat` pages on demand up to 16 GiB and
  skips images with missing records under `skipped` (#842, #2230); an
  arriving JPEG/TIFF never reads its raw's shared stem sidecar (#1905);
  downscaling at 2:1 or more uses Lanczos3 (#2012). No new disk write. The
  macOS bundle drops the `.pcraft`/PSB/QOI types (#1951); the same 28 asset
  names. Card adds the destructive annotations, the path replace/refusal,
  the `bitDepth` refusal, `photo.reload`, the Lightroom limits, `maxDistance`,
  the stem-sidecar rule, the index refusals, the dab cap, `crop.aspect`,
  Constrain Crop and the Lanczos change.
- PdfCraft v0.11.0 (`3e30645`; six commits, Cargo.toml 0.10.1 to 0.11.0 in
  the release commit alone, no untagged version; v0.12.0 and v0.13.0 already
  exist upstream): `apps/pdfcraft-cli` byte-identical (`main.rs`
  `MCP_OPTIONS`, `mcp`, `automation_roots` and `validate_options`: both root
  flags taken out first, `--root` once with a value, `--compact`, unknown
  options refused, `--root` on top of both roots), as are `crates/automation`
  (`mcp.rs` compact core of fifteen plus `tool_search` and `tool_call`,
  `tools.rs` 171 tools, `doc_inspect` without a required parameter,
  `file_access.rs`), `crates/platform/src/staging.rs`, `crates/engine`,
  `docs/mcp.md`, `crates/automation/README.md`, `release.yml` and
  `packaging/`; nothing added, removed or renamed, no schema, write or
  confinement change. The one behaviour change is #3522 (fixes #3499) in
  `crates/redact/src/{interp.rs,sanitize.rs}`: sanitizing `hidden-layers`
  (`doc_remove_hidden`, `doc_optimize` `discard`) evaluates an OCMD's `/P`
  policy (AnyOn, AllOn, AnyOff, AllOff, indirect names resolved, an invalid
  one hidden when any group is off) and bounded `/VE` expression (depth 64,
  4096 nodes) against the default configuration, so AllOff and Not content
  goes with every group on, an unevaluable expression counts as hidden unless
  it names only on groups, and off groups that surviving content refers to
  stay in `/OCProperties`; the pass always runs and `doc_hidden_info` counts
  hidden image and form XObjects, undecodable forms and forms at `MAX_DEPTH`
  12. The rest is a raster watchdog test, `xtask` moving the workspace
  crates' pins with the version, the shared nix workflow and
  `.coderabbit.yaml`. Release 2026-10-21 19:57 UTC with the three assets and
  `SHA256SUMS.txt`. Card adds the 0.11.0 sanitizing sentence to "Durable
  verification" and moves the date.
- PhotoCraft v0.12.0 (`6a2d027`; one version commit, "Release: version
  0.12.0", no untagged version): `apps/photocraft-cli/src/lib.rs` changes
  only `convert`, `run` and `batch` (DDS flags; `batch` drops recorded Save
  and view steps from played action sets, #6860); the `mcp` entry is
  identical (`--bridge`, `--control-token`, `--control-token-file` and the
  two root flags, any other flag `unknown flag` with exit 2);
  `workspace.rs`, `files.rs` and `docs/mcp.md` unchanged. `server.rs`: the
  same 25 tools, `doc_inspect` still `{index?}`; `doc_save`/`doc_export`
  take `ddsCompression` and `ddsMipmaps`, forwarded to `app.save` over the
  bridge, and refuse a `quality` outside 1..100 instead of clamping it
  (#7023); `headless.rs` `on_doc`: an `index` on `doc_place`,
  `doc_export_layers`, `doc_export_data_sets` or `doc_import_data_sets`
  leaves the active document alone, on error too (#7025). Engine, through
  `command_run`: 668 to 674 ids, nothing removed or renamed; new
  `history.stepForward`, `history.stepBackward`, `history.clear` (undoable,
  refused while a job runs), `history.setSource` (`state` row or
  `snapshot`), `brush.mixer.load` and `brush.mixer.clean`; `doc_inspect`
  adds `historySource`; `edit.fill` contents=history takes a panel row or
  `snapshot`, default the brush source; DDS is writable wherever a save
  takes `dpxBits` (BC1–BC3 lossy); `image.trim` and `image.duplicate
  {mergedOnly}` refuse over 2^30 px (#7223); batch Format "same" saves raws
  and import-only inputs as PSD (#5799); a GIF opens in Indexed Color
  (#7886). The three catalog assets and SHA256SUMS.txt are in the release.
  Card adds the DDS options and quality refusal, the index rule,
  `historySource`, the six commands, the `edit.fill` change, the flatten
  limit, the batch "same" rule and the GIF mode.
- SoundCraft v0.11.0 (`b74fca0`; two commits above v0.10.0, `7b339fe` "Skip
  CodeRabbit reviews on Dependabot PRs (#821)" and the release bump, no
  untagged version inside the range): the whole diff is a new six-line
  `.coderabbit.yaml` (no reviews on `dependabot[bot]`), `Cargo.toml` and the
  18 workspace-crate version lines of `Cargo.lock`; no dependency moved.
  `apps/soundcraft-cli` (`main.rs` `parse_mcp_args`: `--connect`, `--demo`,
  both roots once through `automation_args.rs`, a misspelled
  `--automation-…` flag is `unknown mcp option`, any other unknown flag still
  falls through `_ => {}` and is ignored, roots with `--connect` refused),
  `crates/engine/src/file_access.rs`, `io.rs`, `crates/automation/src/mcp.rs`,
  `docs/mcp.md`, the packaging scripts and `release.yml` (reusable
  `craft-common-actions` workflow at `@main`) byte-identical. The same 17
  tools (`tool_definitions`): `inspect_session` with optional `detail`
  (`summary`|`full`) and no required parameter, `batch` `calls` `maxItems`
  `MAX_BATCH_CALLS = 1000` refused before any call runs, seven APP_ONLY
  tools; no new command, no new write, the 0.10.0 backup rule and the 0.8.0
  stored-path rule unchanged, `bounce_mix` still without a replace guard.
  The release (2026-10-21 18:12 UTC) carries the three expected assets at the
  manifest's byte sizes plus `SHA256SUMS.txt`; its note drops
  `freebsd-aarch64` (CI time limit, craft-common-actions#39), never used here.
  Card unchanged but for the date.

## Release-tag recheck of all thirteen apps, moved by pull requests #10, #11 and #12 — 2026-10-29

Pull request #10 (run 39937835313, `8678dea`, release 1.5.6) moved all
thirteen pins on 2026-10-23, #11 (run 40082757472, `d376480`, release 1.5.7)
PhotoCraft from 0.14.0 to 0.15.1 on 2026-10-24, and #12 (run 40945242370,
`bb3fe62`, release 1.5.8) all thirteen again on 2026-10-29, after the signing
fix `6b61878`. None of those moves was rechecked when it merged, so each
repository is reviewed here from the tag last rechecked above (the pull
request #8 or #9 section) to its 1.5.8 pin, by `git log`, `git diff` and
`git show` on blob-less clones; nothing from upstream was built or run and no
asset was downloaded. The release workflow had already checked every archive
against the manifest and the release's `SHA256SUMS.txt` when it pinned and
signed it; here GitHub's release metadata confirmed that each release still
carries the three manifest assets at the manifest's byte sizes plus
`SHA256SUMS.txt`. Every catalog launch is still accepted with unchanged
meaning, every smoke tool still exists without a required parameter
(GridCraft's `inspect_workbook` and FigCraft's and WordCraft's
`inspect_document` gained optional ones), and no tool was removed or renamed;
GridCraft (`list_windows`), PdfCraft (eight), PhotoCraft
(`doc_replace_smart_object`), VectorCraft (the desktop-only `answer_dialog`)
and WordCraft (`list_documents`) added tools. CADCraft 0.14.0, PhotoCraft
0.16.0 and SoundCraft 0.14.0 parse with clap, so an unknown option or a stray
argument is a usage error (exit 2): SoundCraft no longer ignores unknown `mcp`
flags as the pull request #8 entry says, and since PhotoCraft 0.16.0 a
non-empty `PHOTOCRAFT_CONTROL_PORT` in the environment the host gives the
server stops its confined launch (exit 2). DesignCraft 0.13.0, SoundCraft
0.13.1 and VectorCraft 0.15.0 let each root flag repeat (one use of each, as
the catalog gives, means what it did); no root flag appeared for CADCraft,
FilmCraft, GridCraft or LightCraft. Several version bumps were never tagged
or released (DeckCraft 0.11.0; FigCraft 0.11.0, 0.11.1 and 0.12.0; GridCraft
0.11.0 and 0.12.0; PhotoCraft 0.15.0; SoundCraft 0.12.0 and 0.13.0), each
followed by a release that mainly fixes release packaging, as each bullet
details. The October 28 releases share a per-user Windows MSI default (the CLI
still beside the app), a desktop-only self-updater (`craft-update`) that no
CLI links, hash-pinned AppImage tooling and macOS stapling retries; the
CADCraft, PhotoCraft and SoundCraft tarballs add shell completions, one named
like the CLI (handled since `6b61878`). CADCraft, FilmCraft and GridCraft now
authenticate their desktop control connection with a token; Storytold uses
none of those bridges. Every card's recheck date is now 2026-10-29.

- CADCraft v0.14.0 (`fbd97d4`; 311 commits over four tags, v0.11.0, v0.12.0,
  v0.13.0 and v0.14.0, each version bump made in its own release commit, so
  none went untagged): `mcp` moved from `parse_mcp_args` in `main.rs` to clap
  (#2268, RFC-0012; `apps/cadcraft-cli/src/args.rs` `McpArgs`, `mcp.rs`,
  `lib.rs` `run`). It still takes `--connect HOST:PORT` (once, trimmed, a host
  and a `u16` port, `[::1]:7979` accepted) with `--lazy`/`--launch` that
  require it, plus the flattened `Settings` flags `--config-dir DIR`,
  `--fontalt FONT` and `--fontfallback FONTS` with the fallbacks
  `CADCRAFT_CONFIG_DIR` (empty means no settings folder; its `plotters` folder
  holds plotter configurations), `CADCRAFT_FONTALT` and
  `CADCRAFT_FONTFALLBACK`, variables the engine already read at v0.10.0;
  unknown, repeated or positional arguments are clap usage errors with exit 2
  (1 before); plain `mcp` is still the headless session with no root or
  confinement flag, so the catalog launch keeps its meaning.
  `crates/mcp/src/server.rs` unchanged; `tools.rs` changes only `open`'s
  description to "Open a DXF or DWG file." (#1887): the same 12 headless tools
  (15 with the bridged `screenshot`, `ui_inspect`, `ui_click`),
  `inspect_drawing` `{entities?, limit?}` with no required parameter, 200
  entities by default. `backend.rs` changes only `Remote`, the `--connect`
  bridge: it sends the per-session token the app writes to an owner-only
  `cadcraft-control-<port>.token` (#1844, `control_token.rs`) and resends once
  on an `unauthorized` not-run reply (#2098); `Headless` unchanged.
  `docs/mcp.md` adds the `usage` and `loops` rows and `shapes`' `selfCheck`;
  `docs/cli.md` is new (exit codes, the variable table, deliberately no
  variable for `--connect`); `docs/control-protocol.md` documents the token;
  there is no `docs/agents.md`. Engine through `execute`: 13 new command ids,
  none removed or renamed (`attdisp.normal|on|off`, `blockreplace`,
  `blocks.description`, `compareexport`, which opens the comparison as a new
  untitled drawing, `cutbase`, `layout.saveas`, `loops`, `thickness`, `usage`,
  read-only with a 5,000,000-object scan cap, `volume.measure`,
  `vports.named`); `appload {path}` refuses a non-`.lsp` path and returns
  `commands` (#1903). One new disk write: `layout.saveas {name?, path}`
  (#2177, `cmd/layout/saveas.rs`) writes a `.dwt`, `.dwg` or `.dxf` template
  (no extension adds `.dwt`, another is refused), replacing the target. The
  0.12.0 security batch (#1840 to #1852): save, export, plot, autosave and the
  `.adt` log go through `atomic_write.rs` (an exclusive
  `.cadcraft-tmp-<pid>-…` beside the target, then rename); `capped_read.rs`
  makes open (512 MiB), `script` and LISP `open`/`load`/`appload` (64 MiB)
  take regular files only; LISP callbacks, `wcmatch`/`equal` and `setvar`
  conversion get step and size budgets; import, render, document-model,
  constraint and geometry work is budgeted; a DXF over 1 GiB is not converted
  to DWG. Stored xref and data-link paths now go through craft-docpath
  `resolve_absolute` (#1750; craft-docpath `82a24b0` to `92d392c` changes
  nothing under `crates/docpath/src`), so the 0.8.0 rule holds. No network or
  process reach: the `craft-update` self-updater (#2141) links only into the
  desktop app (`apps/cadcraft`, `crates/ui-egui`), and `cadcraft-cli` depends
  on engine, io, mcp, render, clap, same-file, serde_json and thiserror.
  Packaging: the Linux packages and tarball now ship `cadcraft-cli` man pages
  and bash/zsh/fish completions (the bash one is named `cadcraft-cli`, which
  Storytold's `6b61878` already handles); the MSI installs per-user by default
  under `Programs\ArtCraft\CADCraft`, `cadcraft-cli.exe` still beside the app;
  `release.yml` adds a git-sources job and defaults to `contents: read`, still
  delegating to `craft-common-actions` at `@main`; macOS stapling retries.
  Release v0.14.0 (2026-10-28 16:34 UTC) carries the three manifest assets at
  the pinned byte sizes plus `SHA256SUMS.txt` (no `freebsd-aarch64`). Card
  corrects `mcp`'s argument list and `open`'s description and adds the
  settings flags, `usage`, `loops`, `selfCheck`, `compareexport`, `appload`'s
  refusal and `commands`, `layout.saveas` and the read limits.
- DeckCraft v0.12.0 (`29f0f77`; from v0.9.0 through v0.10.0 `b47195f` and
  v0.11.1 `9ec3926`, 564 commits, 522 files): 0.11.0 was bumped in `1330ce4`
  and never tagged or released, and v0.11.1 adds only a macOS signing fix
  (`79bf9a6`) ten minutes later, so no untagged version ships alone. The `mcp`
  branch of `apps/deckcraft-cli/src/main.rs` (`:606-654`),
  `automation_args.rs`, `help.rs`, `crates/mcp/src/server.rs`, `headless.rs`
  and `backend.rs` are unchanged (`--connect`, `--sample`, both root flags
  once, existing folders, refused with `--connect`, the whole process
  confined; other options `unknown mcp option`);
  `crates/engine/src/file_access.rs` changes only its test scan.
  `crates/mcp/src/tools.rs` keeps the same 25 tools, `list_commands` still
  `{filter?}` with no required parameter (`:67-73`); its one change adds `rtf`
  to `export`'s `format` enum (`:122`). `docs/mcp.md` adds only `chart.options
  {textColor}`; there is no `docs/agents.md` at either tag. Engine: nine new
  command ids, none removed or renamed (321 → 330 by source count):
  `slide.reuseList` (reads a path or data, lists the slides), `review.reject`,
  `format.languageAll`, `shape.openPath`, `closePath`, `deleteSegment` and
  `segmentType` (0.11.1), `slide.selectRange` and `text.deleteSurrounding`
  (0.12.0). Since 0.11.1 `file.export` and `file.save` write an RTF outline
  for `rtf` or a `.rtf` path and `file.open` reads RTF (by content) as an
  outline deck (`cmd/file.rs`, `crates/format/src/rtf.rs`); `io::read_file`
  refuses a non-regular file or one over 2 GiB and `write_file` keeps an
  existing file's permissions and writes through a link to its root-checked
  target (`io.rs:9-20`, `:33-67`); `design.browseTheme` with a `.pptx` or
  `.potx` replaces the current master and its layouts and moves slides to
  matching layouts; PDF slide rasters are capped at 64M pixels (dpi lowered).
  An `ids` entry or a slide, table row/column, animation or layout index that
  is negative or fractional is refused instead of acting on the selection
  (slide commands 0.10.0 and 0.11.1, the rest 0.12.0; `cmd.rs:357-372`). Since
  0.12.0 PDF export writes only http, https and mailto links besides slide
  links (`crates/pdf/src/lib.rs:623`). Also `chart.options {textColor}`, fill
  and line on a group reach its members, `arrange.group` nests at most 32
  deep, `.potx`/`.ppsx` keep their content types, and pptx import gains
  resource budgets. The startup self-update (`craft-update`) is in the desktop
  app only, not the CLI. Not new but missing from the card:
  `review.addToDictionary` appends to a user dictionary file and
  `review.spelling` reads system Hunspell folders outside the roots
  (`spell.rs`, allowed by the `file_access` scan). Packaging: the macOS `.app`
  still holds only the desktop app beside the separate CLI zip, Linux installs
  `/usr/bin/deckcraft-cli`, the Windows MSI now defaults to a per-user
  `Programs\ArtCraft\DeckCraft` folder with the CLI still beside the app,
  appimagetool and its runtime are pinned by hash; `release.yml` still calls
  `craft-common-actions` at `@main` (craft-fonts pin moved). Release v0.12.0
  carries the three manifest assets at the manifest's byte sizes, with GitHub
  digests equal to the pinned sha256, plus `SHA256SUMS.txt`; no
  `freebsd-aarch64`. Card adds the RTF outline route, the 2 GiB regular-file
  read rule, the `ids` and index refusals, `design.browseTheme`'s master
  replacement, the PDF link rule and the dictionary paths the roots do not
  cover.
- DesignCraft v0.14.0 (`7da69c1`; v0.12.0 `5e8ef67` and v0.13.0 `dcce40f`
  between, each version bumped in its release commit alone, no untagged
  version, no newer tag yet): 685 commits (464 non-merge), 561 files. The
  `mcp` branch of `apps/designcraft-cli/src/main.rs` keeps `--connect PORT`,
  `--sample` and both root flags, unknown options refused, roots with
  `--connect` an error; since 0.13.0 (#1552, `automation_args.rs`,
  `crates/engine/src/file_access.rs`) each root flag may be repeated, every
  use adding a folder of its kind (one given twice counts once; a path must
  lie inside one of them, never their common parent; read and write stay
  separate). One use of each, as the catalog gives, keeps its meaning and its
  error text (`outside the read root X`; several give `outside the read roots
  A, B`). `crates/mcp/src/tools.rs`, `headless.rs` and `backend.rs`
  byte-identical: the same 26 tools, `inspect_document` with an empty schema;
  `server.rs` (#1803, 0.14.0) answers a non-UTF-8 line with -32700 instead of
  ending the stream. `docs/mcp.md` documents the repeated roots, the per-user
  MSI path and table-cell find matches; `docs/agents.md` adds the CLI-only
  `validate-pdf` checks (`--standard x4|x1a` in 0.14.0). Engine: 521 to 542
  command ids, 21 added, none removed or renamed. Since 0.13.0
  `find.find`/`find.change` reach table cells in document scope (`cell`,
  cell-relative offsets); `links.update`, `links.relink` and
  `links.relinkFolder` read a linked file under a 256 MiB cap and refuse a
  larger one by name (#1751, `cmd/links.rs` `reload_capped`; the 512 MiB PDF
  bound on `file.place` is unchanged), and `links.relinkFolder` takes only a
  file directly in the chosen folder (#1399); a type size outside 0.1 to 1296
  pt and an Insert Pages count outside 1 to 9999 are refused; `file.exportPdf`
  keeps Object Layer Options choices as vector optional content (#1241,
  `crates/pdf/src/optional_content.rs`), failing with a file-named error when
  a choice cannot be preserved or names a layer the file lacks, and only `a2b`
  still rasterizes them (`rasterize_layered`, same error path);
  `object.layerOptions` takes `useDefaults` and checks every selected PDF
  before changing any; `file.exportIdml` with `embedImages: false` refuses a
  layer choice; native files holding one are format 4. Since 0.14.0
  `file.exportPdf` takes `standard: x1a` (craft-prepress flattening),
  `file.print` spools exactly the `file.exportPdf` PDF and returns its
  warnings, and `ink.separations` (query) and `file.info` are new; the startup
  self-updater (`craft-update`) is linked into the desktop app only, not
  `designcraft-cli` or `crates/mcp`. A scan of added `std::fs` calls and of
  the engine's file-I/O call sites found no new write path (sites only moved
  in the `cmd/export/` and `cmd/file/` splits). `release.yml` adds a
  `git-sources` job (git dependencies only from github.com/storytold,
  `Cargo.lock` current, no cargo source replacement), moves `contents: write`
  to the release job and still delegates to `craft-common-actions` at `@main`;
  packaging ships `NOTICE`, the MSI installs per user or per machine under
  `ArtCraft\DesignCraft` with the CLI beside the app, and macOS stapling
  retries. Release v0.14.0 (28 assets, FreeBSD x86_64 only) keeps the three
  manifest assets at the manifest's byte sizes plus `SHA256SUMS.txt`. Card
  adds the repeatable root flags (dropping "each flag is given once"),
  table-cell find, the type-size and page-count refusals, the 256 MiB link cap
  and the folder-relink rule, vector layer export with its failures and the
  a2b-only rasterization, the `file.exportIdml` refusal, `x1a`, `file.print`
  printing the `file.exportPdf` PDF and `ink.separations`.
- EffectCraft v0.18.0 (`c3600f9`; v0.15.0, v0.16.0 and v0.17.0 between, each
  bump in its own tagged release commit, no untagged version; 351 non-merge
  commits, 870 files): the `mcp` branch of `apps/effectcraft-cli/src/main.rs`
  is unchanged (`--autosave | --bridge PORT`, both root flags repeatable,
  unknown options refused before anything runs, `--autosave` with `--bridge`
  refused); the one parser change is `run --args-file F` (one argument per
  line, for Windows' command-line limit), a valued option `mcp` accepts and
  ignores. `crates/automation/src` (`tools.rs`, `confine.rs`, `backend.rs`)
  and `docs/mcp.md` are byte-identical: the same 36 tools, `doc_inspect` with
  an empty schema, the same refused/read/write tables (scripts, `control`,
  `ui_*` and `script_ui` still refused while confined), and `engine.batch`
  still takes steps as `command|id` plus `params`, so the per-step check
  holds. Engine command ids 669 to 673 counted by `cmd!`/`query!` literal (669
  at v0.13.0 too; the 382 of earlier entries is not that count), none removed
  or renamed, none of the four new ones taking a path: `layer.replaceSource`,
  `effect.pickCryptomatte`, `effect.cryptomatteAt`, `text.deleteSurrounding`;
  `file.projectSettings` adds `frameStart`, `layer.revealSource` takes
  `layers`. `docs/agents.md` adds the per-user Windows MSI path, a Cryptomatte
  recipe and `text.deleteSurrounding`. Engine, all 0.17.0: `prop_ref` resolves
  `effects/<match name>[#n]/<property>`, so `prop.get`, `prop.set` and
  `prop.addKey` take it (#2064); deleting a layer clears the layer-reference
  properties and keys that named it in the same undo step (#2153);
  `general.createSplitLayersAbove` defaults on (#2083); a key on the out point
  no longer warns (#2084); Reload Footage reads a numbered still as its own
  file (#2074); stored paths go through craft-docpath `resolve_absolute`, so
  an imported 3D model's side files are read only locally or from its own
  share (the probe used to join any URI) and a `C:\` path is invalid off
  Windows (#1975); input bounds for SVG CSS and raster surfaces (512 MiB), PDF
  images (64 Mi pixels) and craft-pdf, text layout (over 1 MiB lays out
  empty), roto mattes, expressions (4 MiB rewrite) and segmentation
  checkpoints (1 GiB); eleven colour and key effects recalibrated to After
  Effects (#1872), so older projects can render differently. 0.18.0 is egui
  0.37, craft-ui docking, a desktop-only `craft-update` self-update
  (`ui-egui`'s frame loop, not reached by `mcp`), the `commands/` to `cmd/`
  split, Clippy refactors and movie encoding beside rendering (bytes pinned).
  No new MCP-reachable disk write found. Packaging: a per-user Windows MSI
  default with an install-policy check, `NOTICE` shipped, appimagetool and
  AppImage runtime hash-pinned, a macOS `stapler` retry; the CLI still sits
  next to the app, at `/usr/bin/effectcraft-cli` and in the separate macOS
  zip; `release.yml` moves `contents: write` to the job, still
  `craft-common-actions` at `@main`. Release 2026-10-28 17:38 UTC: the same 28
  asset names as v0.14.0 (no `freebsd-aarch64`), the three manifest assets at
  the manifest's byte sizes and SHA-256 (API digests), plus `SHA256SUMS.txt`.
  Card adds the 0.17.0 path form for the prop.* tools, the delete and split
  rules, `layer.replaceSource`, the Cryptomatte pick and the model side-file
  rule.
- FigCraft v0.12.1 (`ef9721c`; 886 commits above v0.9.0, tagged v0.10.0,
  v0.11.2 and v0.12.1; the release commits of 0.11.0 (`32b836f`), 0.11.1
  (`22c15e3`) and 0.12.0 (`08204fd`) were never tagged or released: their
  release runs were cancelled or failed, and the follow-ups fix macOS signing
  and the web build's wasm size gate, 0.12.1 also carrying the strict-clippy
  refactor #1403 (225 files changed since 0.12.0; its refactor commits were
  not read line by line) and the Flatpak network grant #1471; v0.10.0 is CI,
  SonarCloud, a README icon and chrono dates only): the `mcp` branch of
  `apps/figcraft-cli/src/main.rs` (`:189`) keeps `[--attach PORT]` and the two
  repeatable root flags (`ROOT_FLAGS`, `roots_of`, the same
  `file_access::Roots::new`), refuses positionals, unknown options (exit 2)
  and `--attach` with roots, and `fn mcp` (`:271`) is unchanged. Since 0.11.2
  (#1161) `--help` or `-h` anywhere but as a value prints the usage and exits
  0, ahead of a bad option (`args.rs:40`); since 0.12.1 (#954) `--` ends the
  options (`args.rs:23`; positionals stay refused for `mcp`) and
  `--no-system-fonts` is a parsed flag instead of being stripped anywhere in
  argv. `crates/mcp/src/tools.rs`: the same 18 tools, nothing added, removed
  or renamed; `inspect_document` still has no required parameter (`:174-185`)
  and since 0.11.2 takes `maxBytes` (#915: default 8 MiB of the whole JSON-RPC
  message, below 1024 refused; a larger tree is bisected to a shallower depth
  with a `truncated` object, `:592`, `:641`), `get_node` `offset` and
  `maxBytes` (a window of children with `children.nextOffset`; an error when
  the layer alone passes the limit); since 0.12.1 `batch` steps take `as` and
  `{"$ref": name, field}` with slash paths (#1003, `$ref` reserved like
  `$step`, duplicate names refused before any step), `export` takes `xml`
  (Android Vector Drawable, #840) with `vdCompat`, and `open_file` reads
  `.sketch` (Sketch 48 and newer, #1021). `server.rs` changes one clippy line
  (32 MiB line limit, -32600 kept); `headless.rs`, `resources.rs`,
  `prompts.rs` and `backend.rs` are identical. `docs/mcp.md` and `docs/cli.md`
  (+402/-69) add the headless-only scope of the roots (#905), `$ref`, xml,
  boards, `data.fill`, `--help` and `--`, but document neither `maxBytes` nor
  `offset`, and the batch row still says the clipboard is not rolled back
  although `session/exec.rs:49,82` restores it after any failed command since
  0.11.2 (#1167), a failed batch included. Confinement: `file_access.rs` moved
  to `crates/engine/src/automation/` (98% similar, adds `same_file`),
  `crates/engine/clippy.toml` and its four `disallowed_methods` exceptions
  unchanged; new writes go through it (`data.fill {dir}` via `file.export`, up
  to 500 rows; `variable.export` dart and tailwind with `path`), `file.saveAs
  {data: true}` and `file.exportLayers {zip}` return base64 instead, and a
  plugin's API 4 `saveFile` only queues a UI request headless sessions drop.
  On macOS the system font scan, unconfined as before, also reads fonts that
  font managers (#1309) or Adobe Fonts (#661) activate outside the font
  folders. Engine, through `run_command`: 569 to 615 command ids, none removed
  or renamed (boards, `data.fill`, `text.fit`, Dev Mode measurements,
  Selection colors variables, board templates, tables, timer and vote, widget
  fields, paint copy and paste, `file.markSaved`). Since 0.12.1 `file.save`
  without a path refuses when the file changed on disk since it was opened or
  saved unless `overwrite: true` (#1374, `cmd/file/save.rs:98`), and a save
  over a native file opened without the images past the 4 GiB or 20,000-image
  budget is refused (#1314, `:87`; auto-save skips it, `convert` and `run --in
  X --out X` refuse); since 0.11.2 style links in a call apply after its
  values (#1042), `node.reparent` `index` is the final position (#1005),
  `node.set {path}` replaces a vector's geometry (#1004) and fills and strokes
  take `"none"`; images over 16384 px a side draw scaled down (#1337) and PDF
  is written with craft-libs' krilla (#1240). The desktop app's new update
  check and self-update (craft-update, #1328) do not reach `figcraft-cli`,
  whose dependencies are unchanged. `release.yml` only re-pins craft-fonts;
  appimagetool and the AppImage runtime are pinned by hash (#950), Windows
  gains an MSI install policy (#1399), and the tarball (`bin/figcraft-cli`),
  the portable ZIP (`figcraft-cli.exe`) and AppRun's `cli` are unchanged.
  Release v0.12.1 (2026-10-28 17:58 UTC, 30 assets, still no
  `freebsd-aarch64`) holds the three manifest assets at the manifest's byte
  sizes plus `SHA256SUMS.txt`. Card adds `mcp --help`, the clipboard restore,
  `$ref`, `.sketch`, the font-manager fonts, the style-link, `node.reparent`,
  board and `data.fill` rules, xml export, the two save refusals and the
  `maxBytes` truncation.
- FilmCraft v0.14.0 (`a2d8e9c`; v0.11.0, v0.12.0 and v0.13.0 between, 458
  commits, each bump in its own "Release" commit, no untagged version): the
  `mcp` branch of `apps/filmcraft-cli/src/main.rs` moved into `cli_mcp`
  (Clippy refactor) with the same logic; `unknown_opt` (`args.rs`, unchanged)
  still refuses every option but `--bridge`, `--project`, `--demo` and
  `--data-dir` (exit 2), so a root flag is still rejected and no native root
  or confinement flag appeared. The CLI's own `exec`/`run` now make
  `file.exportMedia` wait unless `"wait": false` (#2342; not MCP).
  `crates/automation`: the same 17 tools, `doc_inspect` and `document()`
  untouched, still without parameters; only bridge code changed: it sends
  `FILMCRAFT_CONTROL_TOKEN` on every request (#2764), reads screenshots from
  an owner-only temp dir (#2919) and documents `ui_click` `count` 0-10 and
  `ui_drag` `steps` 0-1024. Since 0.13.0 the desktop `--control` listener
  stays closed without a 64-hex-digit token (`control_server.rs`), as
  `docs/agents.md` and `docs/control-protocol.md` now say ("The port has no
  authentication" is gone); `docs/agents.md` also documents the
  `effects.setParam` reply and the per-user Windows MSI folder
  (`%LOCALAPPDATA%\Programs\ArtCraft\FilmCraft`). Engine, through
  `command_run`, by a source extraction of the registry (the 0.10.0 total of
  413 not recounted): nine new ids, none removed or renamed (`history.clear`,
  `history.deleteRedoable`, `sequence.workAreaBar`, `sequence.setWorkArea`,
  `.setWorkAreaIn`, `.setWorkAreaOut`, `sequence.showDuplicateFrameMarkers`,
  `sequence.duplicateFrames`, `captions.duplicate`). `effects.setParam`
  refuses a float outside its range (0.13.0, #2679) and returns `{keyframes,
  param, value}` (0.14.0, #3281); `effects.apply` returns `{applied: [{clip,
  index, effect}]}` (#1545); `file.exportMedia` takes `maxThreads` (#1216); a
  parameterless `sequence.closeGap` with no gap selected closes every gap
  between In and Out instead of failing (#1986); Lift and Extract fill the
  clipboard. Disk and paths: `media.status`, `media.makeOffline {deleteFiles}`
  and `file.projectManager` (which now fails) act only on paths the
  stored-path rule follows (#2869, #2609 with `resolve_absolute`); relink
  skips symlinked folders; an ingest destination stored in a project is used
  only once `project.ingestSettings` chose it or it lies in the project folder
  (#3083); AAF/OMF embedded audio goes to a numbered name instead of over an
  existing file (0.11.0, #2023) in a one-component `<name> Media` folder
  (#2956); project-derived export names stay one component (#2903); proxy
  outputs are reserved atomically (#2922); saving creates the previews folder
  only when there are previews (#2343). New bounds: AAF/OMF export decodes at
  most 64 Mi samples per media range, Remix at most 10 minutes, `lut.import` 8
  MiB, audio 384 kHz and 64 channels, generator frames 2^25 pixels, and
  imported sequence settings are validated. Desktop only: self-update prompt
  (#3298), egui 0.37, craft-ui docking, auto-save names with Unix seconds
  (`docs/project-files.md`, the stored-path rule unchanged). The model
  downloads (`transcript.downloadModel`, `tts.downloadVoices`) stay off: every
  packaging script builds `-p filmcraft -p filmcraft-cli` without features
  (the shared workflow itself not read). `release.yml` still calls
  `craft-common-actions` at `@main` (only `craft-fonts-ref` moved); Linux
  packaging pins appimagetool 1.9.1 and its runtime by SHA-256, macOS retries
  the stapler. The release (2026-10-28 16:40 UTC, lightweight tag on
  `a2d8e9c`) carries the three manifest assets at the manifest's byte sizes
  plus `SHA256SUMS.txt`; no `freebsd-aarch64`. Card adds the token-gated
  listener (replacing "unauthenticated"), the `effects.setParam` and
  `effects.apply` results, `makeOffline` file deletion, the history commands,
  the parameterless `closeGap`, the AAF/OMF audio write, and the stored-path
  rule's reach to `media.status`, `makeOffline` and Project Manager plus the
  ingest destination.
- GridCraft v0.13.0 (`4328437`; 582 commits without merges, 612 files over
  v0.10.0; v0.11.1 and v0.12.1 tagged between, while the 0.11.0 (`73af8c6`)
  and 0.12.0 (`4995ecc`) bumps were never tagged or released: within the
  hour a macOS packaging fix, stapler retry `10fb7d5` and keychain lifetime
  `bca6794`, made each a `.1`): the `mcp` function of
  `apps/gridcraft-cli/src/main.rs` (`:527-555`) and `Args::parse` are
  outside every hunk (`--connect`, `--in` and `--sample`, each with a value,
  unknown options refused at `:128`, extra positionals at `:530`, plain
  `mcp` a blank headless session at `:547`; no root flag). Elsewhere in the
  CLI `convert` writes `.pdf`, `run --script` refuses a JSON line with an
  unknown key (#2256) and `check` fails an incomplete or empty scan.
  `crates/mcp/src/tools.rs` goes from 21 to 22 tools, nothing removed or
  renamed: 0.13.0 adds `list_windows` (`window.list`) second, and every
  tool but `list_commands`, `list_functions`, `list_windows`,
  `new_workbook`, `open_workbook` and `screenshot` gains optional integer
  `window` and `doc` ids (`:110-125`, routed through `engine.execute`; an
  unknown id is "no open window has id N"), so `inspect_workbook` has those
  two and still no required parameter; `server.rs` is byte-identical.
  `--connect` and `send` now authenticate to the app's control port with
  `GRIDCRAFT_CONTROL_TOKEN` or the app's token file (`control_auth.rs`,
  #777, 0.13.0); headless is untouched. `docs/mcp.md` adds the
  `list_windows` row, the `window`/`doc` rule and the token; no
  `docs/agents.md` exists at either tag. File access stays unconfined;
  since 0.12.1 `read_file` refuses anything but a regular file and stops
  reading at 2 GB, and `write_file` creates `<path>.sctmp` exclusively with
  the target's permissions before the rename (`io.rs:613-673`, #2418). The
  `cmd!` registry grows from 340 to 354 ids, none removed:
  `automate.trustScripts`, `formulas.convertToNumber`,
  `formulas.selectPrecedents`/`selectDependents` and `view.showObjects`
  (0.11.1); `automate.stopAction`, `data.outlineSettings`,
  `formulas.pasteName`, `pivot.options`, `pivot.showDetails` (source
  records onto a new sheet), `view.showOutlineSymbols` and `view.statusBar`
  (0.12.1); `window.list` and `window.close` (0.13.0).
  `automate.runScript` refuses a file's stored scripts until trusted and
  any `file.*`, `link.*` or `path` step, inside an `io.rs` `ScriptSandbox`
  (#2178, 0.11.1), and from 0.12.1 window steps too, with
  `document.inspect` reporting `trust` (`cmd/extra/scripts.rs`).
  `formulas.evaluate` refuses what cell entry refuses (0.11.1);
  `range.setValues` takes `parse: false` (#2267, 0.12.1); HTML export also
  stops at 4,000,000 cells (`io.rs:454`, #2416) beside the 100,001-row cap
  (`:449`); the unknown-extension error (`io.rs:230`) and `.pdf` as a print
  (`cmd/file.rs:117-121`) are unchanged. `DocState::from_saved` (#2512) is
  added but never called, so opening still recalculates. `release.yml` only
  moves `craft-fonts-ref`; packages add `NOTICE` and `ATTRIBUTION.md`, the
  MSI installs per user by default with the CLI still beside the app, and
  the desktop app's new self-updater (`craft-update`, #2566) is not a
  dependency of `gridcraft-cli`. Release v0.13.0 (2026-10-28 16:10 UTC)
  carries the three manifest assets at its byte sizes, GitHub digests equal
  to the pinned SHA-256, plus `SHA256SUMS.txt`; `freebsd-aarch64` is still
  absent. Card adds `list_windows` and the `window`/`doc` ids, the
  `parse: false` route, the `evaluate_formula` refusal, the script trust
  gate and `trust`, the regular-file rule and the 4,000,000-cell HTML cap.
- LightCraft v0.15.0 (`e381c1a`; v0.12.0, v0.13.0 and v0.14.0 between, each
  workspace version bump made in its tagged release commit, no untagged
  version; 943 commits, 800 files, v0.13.0 a single dev-tool path-validation
  PR): the `mcp` branch of `apps/lightcraft-cli/src/main.rs` (`fn mcp`,
  `:298-370`) is outside both hunks (`snapshot` gains `write_new`, `commands`
  sorts by id): `--connect [ADDR]`, `--headless`, `--demo`, `--compact`,
  `--library DIR` and FILES, any other `--` option refused, `--compact` still
  `with_command_tools(!compact)` (`:368`); no root flag. `crates/mcp`: the
  same 17 compact tools, `doc_inspect` with an empty schema
  (`tools.rs:108-114`), annotations unchanged; the one schema change is
  `export` `fit: dimensions|widthHeight` (#1861, `tools.rs:248`, `:734`, and
  `app.export`'s doc in `headless.rs`); `backend.rs` and `headless.rs` add
  tests only (one for the `--connect` client reconnecting after the app's new
  five-minute idle close, #2027). `docs/mcp.md` changes the MSI path, `fit`, a
  `%B` organize template and test paths; there is no `docs/agents.md`, and
  `AGENTS.md`/`CLAUDE.md` change contributor rules only. The engine `cmd!`
  registry goes from 370 to 375 ids, none removed or renamed:
  `keyword.nextSet`, `keyword.previousSet`, `library.toggleFilters`,
  `print.template.export` (a `.lcprint` file through `check_write_target`,
  replacing an ordinary file) and `print.template.import` (at most 256 KB,
  into the library's prefs) (#2778). New refusals: a photo `id`/`ids` that is
  not a whole number no longer falls back to the selection, nor mask-effect
  ids, spot `index` or colour-range `component` (#2456), as is `photo.label`
  without a label; a fractional `photo.rate` (#2755); a `crop.set` rect under
  2 % of the short side (#1968); `keyword.export` over an original or into a
  missing folder (#2015); an original export with `removeLocation` of a
  PSD/PSB with GPS or malformed metadata (#2546). Colour-range samples are
  capped at 64 (#2670) and hostile files meet allocation bounds (#2769, #2770,
  #2780). A rating, flag or label without `ids` makes the next photo active
  when the photo leaves a filtered view (#2327); merge warps sample Lanczos-3
  and a photo named twice merges once (#2481, #1959); faster 8-bit export
  encoding is byte-identical (#3168). On Windows `same_file` compares the file
  index, so a hard link to an original counts as it (#3020); create-new
  pinning of screenshot targets is app-side only, and the self-update prompt
  (#2933) lives in the desktop app, not in `mcp`. `release.yml` adds a
  git-sources job before the shared `craft-common-actions` release at `@main`;
  AppImage tools are hash-pinned; the MSI installs per user into
  `%LOCALAPPDATA%\Programs\ArtCraft\LightCraft` by default (#3104). Release
  v0.15.0 (2026-10-28 17:36 UTC) keeps v0.11.0's 28 asset names and carries
  the three manifest assets at the manifest's byte sizes (GitHub's asset
  digests equal the pinned SHA-256) plus `SHA256SUMS.txt`. Card adds the MSI
  path, `fit`, the PSD/PSB `removeLocation` refusal, `print.template.export`
  and `keyword.export`, the photo id, label and rating refusals, the
  colour-range cap, the active photo moving on, the crop minimum and the merge
  changes.
- PdfCraft v0.15.0 (`75360d1`; from v0.11.0 through v0.12.0, v0.13.0 and
  v0.14.0, 1,891 commits, 215 first-parent, 922 files; each version moves in
  Cargo.toml and Cargo.lock only in its own "Release 0.x.0" commit, so no
  version went untagged; v0.13.0 is one macOS file-association fix):
  `apps/pdfcraft-cli/src/main.rs` is split into `options.rs`, `run.rs`,
  `commands.rs`, `check.rs` and `ui.rs` (0.15.0), but `MCP_OPTIONS` (`--root`
  with a value, `--compact`), `automation_roots` (both root flags taken out
  first; `automation_args.rs` byte-identical), the `mcp` body and its usage
  text are unchanged, and `validate_options` still refuses unknown options and
  a second or valueless `--root`; since 0.14.0 it also refuses any path option
  whose value starts with `--` (photocraft#7071), and a non-UTF-8 argument is
  a usage error instead of a panic. `crates/automation/src/mcp.rs` keeps
  `COMPACT_CORE_TOOLS` (fifteen plus `tool_search` and `tool_call`) and the
  protocol versions; since 0.14.0 (#3924) a request line over 16 MiB gets
  -32600 and the server reads on, a non-UTF-8 line -32700, and a panic outside
  `tools/call` -32603. `tools.rs` goes from 171 to 179 tools, none removed or
  renamed: 0.12.0 adds `form_add_field_table`, `form_calculation_order`,
  `layer_set` (a view setting `page_render` follows) and
  `standards_remove_id`, 0.14.0 `attachment_add`, `attachment_delete`
  (destructive), `bookmark_set_style` and `content_copy`. `doc_inspect` is
  byte-identical (`{doc?}`, read-only, same handler). Schema changes add
  optional properties only (`bookmark_add` top/left, `stamp_custom` rect with
  `at` no longer required, `measure_scale` page_distance/page_unit,
  `doc_print` duplex `printer`, `char_spacing`, `content_update` crop to 0.95,
  `comment_edit` points, `doc_header_footer` font/shrink, accessibility
  summary/scope, `image_edit` rotate_by, `doc_optimize`
  compatibility/object_streams/lzw_to_flate); `redact_mark` takes page or
  pages, not both, and a comment id several comments share is refused.
  `docs/mcp.md` changes only its Windows paragraph and
  `crates/automation/README.md` adds the same, a `content_update.rotate` note
  and the per-user MSI path. Confinement: `file_access.rs` refuses a path on
  another share or device namespace than the root's by name before resolving
  it (#4003, 0.14.0); `resolve_in_root`, `resolve_for` and `check_roots` move
  to `paths.rs` unchanged; every tool read goes through `read_input`, capped
  at 512 MiB (0.14.0); `attachment_add` reads through the read root and embeds
  the file; no new write path. `crates/platform/src/staging.rs` keeps a
  replaced file's Unix group (0.12.0), its macOS extended attributes (#2658,
  0.12.0; bounded, and a failed copy refuses the save and keeps the file) and
  its Windows hidden and system attributes (#4647, 0.15.0). Engine changes an
  agent sees: Password-field values are never written by save, extract, split
  or combine (#3926, 0.14.0); removing an XFA form forces a full save (#4568,
  0.14.0); a copy-restricted document's text is kept from `text_lines`
  (0.12.0), `ocr_recognize` results, `content_copy`, `doc_compare` and the
  audit's covered text, and `pdfa_convert` needs the owner's permission
  (#3921); `redact_apply` refuses a mark with no readable area (#3728) and
  hidden-information removal strips metadata, private data, `/AF` files and
  actions from every owning object and decodes content strictly, refusing what
  it cannot read (0.12.0); since 0.15.0 a vector path a mark overlaps is
  removed whole instead of clipped (F-008, #4577) and unused Type 3 glyph
  programs and fonts are unlinked, failing closed on a Type 3 font it cannot
  clean (F-011). The desktop self-updater (#4654) and Windows install policy
  touch the app only; `pdfcraft-cli` does not depend on `ui-egui`.
  `release.yml` still delegates to `craft-common-actions` at `@main` (only
  `craft-fonts-ref` moved); packaging pins appimagetool and its runtime by
  hash, retries stapling and keeps the CLI artifact names. Release v0.15.0
  (2026-10-28 17:38 UTC, target `75360d1`) carries the three manifest assets
  at the manifest's byte sizes and SHA-256 digests plus `SHA256SUMS.txt`;
  FreeBSD aarch64 is still absent. Card adds the 179-tool count and the eight
  new tools, the 16 MiB line limit, the 512 MiB input cap and share refusal,
  `attachment_add` embedding read-root files, the XFA full save, the kept
  group, extended and Windows attributes, the Password-field rule, the
  copy-permission refusals, and the 0.12.0 and 0.15.0 redaction and sanitizing
  changes, and moves the date.
- PhotoCraft v0.17.0 (`b8c3f3a`; 3,567 commits from v0.12.0 over v0.13.0,
  v0.14.0, v0.15.1 and v0.16.0; "Release 0.15.0" (`e6d6fb4`, 2026-10-23) was
  never tagged or released, and its 51 commits to 0.15.1 that day leave
  `apps/photocraft-cli`, `crates/automation`, `docs/mcp.md` and `release.yml`
  alone): since 0.16.0 `photocraft-cli` parses with clap derive (#7071,
  `src/args.rs`); `mcp` takes `--bridge`, one token flag and both root flags,
  the roots still opened by `AuthorizedWorkspace::new` with unchanged meaning
  and no environment fallback (`crates/automation/src/args.rs:32-43`). Unknown
  flags, stray positionals (once ignored) and a repeated option (once
  last-wins) are usage errors, exit 2; roots with `--bridge` and token flags
  without it are refused (#8035); `PHOTOCRAFT_CONTROL_PORT` now stands in for
  `--bridge`, so set non-empty beside a root flag it stops the catalog launch,
  exit 2 (`args.rs:394-400`, `tests/it/cli.rs:1355-1362`; empty counts as
  unset). `server.rs` has 26 tools: new `doc_replace_smart_object` (0.16.0,
  #8150; `{path, index?, layer?}`, reads through the read root, destructive
  hint, `index` refused over the bridge), `doc_export_layers` also returns
  `skipped` (#8713); nothing removed or renamed, `doc_inspect` still
  `{index?}`, instructions and annotations unchanged; since 0.13.0 a non-UTF-8
  stdio line gets -32700 instead of ending the session. `docs/mcp.md` adds the
  root-rights, replace and launch-option rules. `workspace.rs`: since 0.17.0
  `write` (`doc_save`/`doc_export`) refuses to replace a non-regular file or
  one PhotoCraft does not write by extension or image header (#9439), and
  request paths refuse COM0/LPT0 and superscript ports (#9424); the
  ambient-path gate adds `file.new` `profile` paths and working aliases, the
  `fileHandling.lutFolder` preference and
  `layer.layerStyle.contours.load/save` with a `path` (0.13.0) and
  `style.presets.importAsl/exportAsl` (0.16.0); since 0.14.0 (#8680) confined
  PSD/PSB/layered TIFF saves and layer exports write Linked smart objects as
  pixels and a linked source outside the gate counts as missing. Engine: 21
  command ids added, none removed or renamed (796 to 817 by a source count of
  the specs `build()` merges; the 0.12.0 bullet's 674 counted otherwise): the
  five `layer.layerStyle.contours.*`, `layer.xmpMetadata`, `layerComp.reorder`
  and four `tools.*Brush` (0.13.0), `style.presets.importAsl/exportAsl`,
  `type.fillPath`, `help.checkForUpdates` and `updates.status` (0.16.0;
  headless has no checker, so the check is disabled and nothing reaches the
  network), `history.options`, `paint.artHistoryBrush`, `brush.mixer.sample`
  and `type.font.favorite/library` (0.17.0). XCF and IFF open since 0.13.0,
  12-bit and arithmetic JPEG since 0.16.0; Cineon writes since 0.13.0, Amiga
  IFF since 0.17.0; batch "same" adds .xcf, .psdt and writer-less codecs to
  its PSD list; the 2^30 px flatten limit stands. The notes' optional local
  models (#1199) were reverted before the tag (`bb39b4a`). `release.yml` only
  moves `craft-fonts-ref`; since 0.16.0 the Linux packages, tarball included,
  carry man pages and shell completions, among them
  `share/bash-completion/completions/photocraft-cli`, which Storytold ignores
  since `6b61878`; the MSI installs per user by default. The release
  (2026-10-28 17:39 UTC) carries the three manifest assets at the manifest's
  byte sizes, GitHub's sha256 digests matching the pins, plus
  `SHA256SUMS.txt`. Card adds the 0.16.0 launch-option rules and the
  `PHOTOCRAFT_CONTROL_PORT` hazard, `doc_replace_smart_object`, `skipped`, the
  replace refusal, the confined `path`/`profile` refusals, linked smart
  objects as pixels, and `history.options`, and corrects a claim older than
  this range: `command_run` refuses `file.saveACopy`, `file.automate.batch`
  and every other `file.*` command outside a short in-document list as
  ambient-path commands (`crates/automation/src/workspace.rs`
  `authorize_engine_command`, already so at v0.12.0), so the card now points
  to `doc_open`, `doc_save` and `doc_export` instead.
- SoundCraft v0.14.0 (`c6befe5`; from v0.11.0 over v0.12.1 and v0.13.1, 231
  commits plus 117 merges; 0.12.0 (`2cfc56d`) and 0.13.0 (`1066784`) were
  bumped in `Cargo.toml` but never tagged or released, each followed within
  the hour by a patch release whose only addition is a release fix, macOS
  stapler retries (`239c78e`) and `contents: write` on the release job
  (`b48df2a`); Storytold pinned v0.12.1 in pull request #10 without this
  recheck and never pinned v0.13.1): `apps/soundcraft-cli` is now a library
  plus a thin binary parsed by clap (#1136; `args.rs`, `mcp.rs`), so
  `parse_mcp_args` and `automation_args.rs` are gone and the root flags live
  in `crates/automation/src/args.rs` (`AutomationArgs`, flags only, no
  environment variable). `mcp` takes `--connect`, `--demo` and both root flags
  with unchanged meaning, so the catalog launch parses as before; since 0.13.1
  (#979, `d01abd0`) each root flag may repeat, a path inside any root of its
  kind passing (`file_access.rs` holds a `Vec<Root>` per kind, a folder given
  twice counts once, a refusal with several names them all); since 0.14.0 an
  unknown flag, a stray argument, a repeated `--connect` or `--demo`,
  `--demo=1` and a root flag without a folder are clap usage errors (exit 2)
  before any root is opened, where v0.13.1 still ignored unknown flags through
  `_ => {}`, and `--connect` with a root or `--demo` is a conflict (exit 2).
  `crates/automation/src/mcp.rs`: the same 17 tools, seven APP_ONLY,
  `inspect_session` with optional `detail` and no required parameter, `batch`
  still `maxItems` 1000 refused before any call runs; the one schema change is
  the `bounce_mix` `format` enum, now `FileFormat::writable_extensions()`
  (wav, wave, bwf, aif, aiff, flac, which the engine already accepted).
  `docs/mcp.md` documents the repeatable roots and links the new `docs/cli.md`
  (exit codes; `SOUNDCRAFT_CONTROL_PORT` only for `app --port` and the desktop
  `--control`; no variable grants file access). `file_access.rs` is otherwise
  unchanged (absolute, links followed, whole components); `io.rs` is split
  into `io/` (`6401809`) with the same `check_read`/`check_write` call sites
  plus one in `file.import_audio` for audio the app decoded off the UI thread;
  the session save, backup and bounce writers are unchanged except that
  `file.export_session_text` needs `replace: true` over an existing file
  (#980), a bare save name is checked as the working directory against the
  write root (#947), and stored paths go through craft-docpath
  `resolve_absolute` (#826; same refusals, `crates/docpath` identical between
  the two craft-libs revisions). `bounce_mix` still has no replace guard.
  Engine: 479 to 481 command ids, nothing removed or renamed: new
  `clip.auto_rename` and the query `edit.strip_silence_preview`;
  `edit.strip_silence` takes `mode` strip|extract|separate and naming
  parameters, `clip.loop` `fill`, `audiosuite.process` `speed_ramp`,
  `file.bounce_stems` `dither`; `mix.send` refuses an unknown bus instead of
  creating one (#829, 0.12.1); track lists are deduped and `signal_generator`
  is capped by one sample budget across tracks (#996); 32-bit float WAV and
  AIFF keep finite samples above full scale (#792); a session with duplicate
  ids is refused on load (#586); new built-in plugins `auto_pan`, `ring_mod`
  and `subharmonic`; the bounce hot paths are faster without changing output
  (#1144). The desktop app gains a self-updater (`craft-update`), which the
  CLI does not link. `release.yml` only moves `contents: write` to the job
  (still `craft-common-actions` at `@main`); the Linux packages and tarballs
  now carry clap-generated man pages and bash, zsh and fish completions, so
  per `packaging/linux/package.sh` `soundcraft-0.14.0-linux-x86_64.tar.gz`
  holds `share/bash-completion/completions/soundcraft-cli` beside
  `bin/soundcraft-cli`, which the release workflow ignores since Storytold
  `6b61878`; the MSI defaults to a per-user `ArtCraft\SoundCraft` folder with
  the CLI still next to the app; appimagetool and the Windows signing client
  are pinned by hash. Release v0.14.0 (2026-10-28 16:08 UTC) carries the three
  manifest assets at the pinned byte sizes and SHA-256 digests plus
  `SHA256SUMS.txt`, and still no `freebsd-aarch64`. Card adds the repeatable
  roots, the 0.14.0 usage errors, the `mix.send` refusal, the Strip Silence
  modes and preview, the `file.export_session_text` guard and the float
  headroom.
- VectorCraft v0.18.0 (`68b68a3`; v0.15.0, v0.16.0 and v0.17.0 between, each
  bump in its own release commit, no untagged version; 1,685 commits): the
  `mcp` branch of `apps/vectorcraft-cli/src/main.rs` still takes `--connect
  ADDR`, `--headless` and both root flags (also `--flag=DIR`), refuses other
  options (`unknown mcp option`), `--connect` with `--headless` and roots
  with `--connect`, and roots still pick the confined headless backend
  (`confine_process`); since 0.15.0 each root flag may be repeated (#3546:
  the "given twice" refusal is gone, a path inside any root of its kind
  passes) and since 0.18.0 `-h`/`--help` outside a flag's value prints the
  usage instead of serving (#4063). `crates/mcp/src/server.rs`, `intake.rs`,
  `backend.rs` and `logging.rs` byte-identical (-32003 after 2 s,
  cancellation, the 256-step, 8 MiB and 16 MiB limits). `tools.rs` is split
  into `tools/{definitions,dispatch,handlers}.rs`: 33 tools, the 32 of
  0.14.0 in order plus the desktop-only `answer_dialog` (#4057), nothing
  removed or renamed; `doc_inspect` keeps `inspect_props()` with no required
  key and reports `opacityPct` beside the 0–1 `opacity` (#4149);
  `render_preview` and `screenshot` take `traceViews`, `save_file` takes
  `compress`, `version`, `preview` and `options` (#3955), `set_paint` answers
  `objects` (#4069), and `draw_path`/`draw_shape` run as one
  `command.batch`, one undo step a refused paint rolls back (#3545).
  `crates/engine/src/file_access.rs` keeps several roots per kind and names
  them all in its refusal; the 0.17.0 audits (#3897, #3933) bring the Place
  queue, clipboard files, placed-document workers, folder searches, the
  recovery folder (read and write) and stored link paths under the roots,
  refuse a non-UTF-8 path while confined and a device or pipe as a read,
  and make an atomic save owner-only when it cannot keep the replaced file's
  group or ACL; `headless.rs` renders previews as a PNG export on white
  (#3981). `docs/mcp.md` (4,453 to 5,341 lines; no `docs/agents.md`) adds
  `run --commands` (#3630), nearest-id answers for unknown command ids
  (#4060), atomic batches that also group documents a step opens or creates
  (#4016), heavy plug-in filters installed only with `allowHeavy: true`
  (#3721), EPS artboard exports that write a central `{stem}.eps` first
  (#3958), links on a drive mapped to another share counted as missing
  (#3321) and images past the 2 GiB decode allowance drawn at reduced size
  (#4269). `convert` to PDF drops the native attachment unless
  `--preserve-editing` (#4147, CLI only); the desktop self-updater
  (`craft-update`, #4138) is not linked into `vectorcraft-cli`.
  `release.yml` adds a `git-sources` job (git dependencies from storytold
  only) and job-level `contents: write`, still on `craft-common-actions@main`;
  AppImage tooling is hash-pinned and the MSI installs per user by default.
  Release v0.18.0 (2026-10-28 17:38 UTC, 28 assets, no FreeBSD aarch64)
  holds the three manifest assets at their byte sizes and SHA-256 digests
  plus `SHA256SUMS.txt`. Card adds repeatable roots, `answer_dialog`, the
  nearest command id, one-step `draw_*`, `opacityPct`, `set_paint` `objects`,
  the `save_file` options, the EPS central file, the batch scope, the
  mapped-drive refinement, the heavy plug-in rule, preview rendering and
  `traceViews`, and corrects the oversized-image sentence.
- WordCraft v0.12.0 (`3de6ff9`; v0.10.0 `9130181` and v0.11.0 `e31f2f0`
  between, 1,351 commits; the workspace version moves only in the three
  release commits, so no version went untagged): the `mcp` branch of
  `apps/wordcraft-cli/src/main.rs` keeps `MCP_OPTIONS` (`--connect`,
  `--author`), and `validate_options` (unknown options refused),
  `automation_roots` and `automation_args.rs` are byte-identical, so both root
  flags keep their meaning and roots or `--author` with `--connect` are still
  refused. Only `--connect` changed: a malformed `HOST:PORT` fails at startup,
  an unreachable app no longer stops the server (a lazy `Remote` retries on
  each call, #4078, 0.11.0), and the control key goes only to 127.0.0.1
  (#3699). `crates/mcp/src/tools.rs` lists 17 tools: `list_documents` is new
  (0.12.0), none removed or renamed; `execute`, `batch`, `type_text`,
  `select_text`, `get_text`, `inspect_document`, `render_page` and
  `save_document` gain an optional `doc` (`with_doc`), so the smoke tool
  `inspect_document` still has no required parameter. Several documents can
  now be open (`crates/engine/src/session/documents.rs`): `file.new`,
  `file.open`, `file.newFromTemplate`, mail merge without a path, labels and
  envelopes open beside the others and make theirs active, where 0.9.0
  replaced the session's document (`set_document`); `file.open` replaces only
  an untouched blank document and reactivates an open file without rereading
  it (`alreadyOpen`); `new_document` and `open_document` reply with its `id`;
  `file.closeDocument` (`id`, `force`) and `view.switchWindows` are new.
  `type_text` with `paragraphs` is one `text.insert` and undo step (#3973,
  0.11.0), each break an Enter, at most 10,000 lines (`MAX_TYPED_PARAGRAPHS`,
  0.12.0); `server.rs` answers a request line over 1 MiB with -32600
  (`MAX_REQUEST_LINE`, #3950); protocol versions unchanged. `docs/mcp.md` adds
  "Several documents", the lazy bridge and the root additions below; there is
  no `docs/agents.md` at either tag. `crates/engine/src/file_access.rs` now
  also checks, for a write, the directory entry a save replaces, so a link
  outside the write root that points into it is refused (#3735); an HTML
  file's pictures (#3736), the `file.options`
  `dictionariesFolder`/`userTemplatesFolder` and `file.listTemplates` folders
  (#3737) are held to the read root, and `font.add`/`font.remove` to the write
  root when a user font folder is set (#3692; the headless CLI sets none, so a
  font lasts for the session); `io/safe_save.rs` goes on when a GVFS share
  refuses a mode change (#3003, 0.10.0). Engine: 15 new command ids, none
  removed; an encrypted DOCX without `dataIntegrity` is refused (#4223) and
  `file.exportPng` refuses a path not ending in `.png` (#3837), both 0.11.0;
  `edit.replace`/`replaceAll` without text or an earlier search are errors
  (#3271); a protected document now checks `file.properties`,
  `file.privacyOptions` and inspector removals, and a formatting restriction
  refuses Copy Styles; `review.accept`/`reject` take `next`; `mailings.finish`
  takes `records`/`from`/`to`; label and envelope text is capped at 2,000
  characters, groups at 1,000 children, `review.compare` at 50 million LCS
  cells (the rest marked deleted and inserted); many parser, layout and font
  budgets. `release.yml` still delegates to `craft-common-actions` at `@main`
  (new `craft-fonts-ref`, `web-craft-fonts`); the MSI moves from `perMachine`
  to `perUserOrMachine` (#2560) and still installs `wordcraft-cli.exe` beside
  the app, Linux keeps `/usr/bin/wordcraft-cli`, macOS the separate CLI zip.
  The release keeps the three manifest assets at the manifest's byte sizes
  (GitHub's digests equal the pinned SHA-256) plus `SHA256SUMS.txt`, without
  `freebsd-aarch64`. Card adds `list_documents`, `doc` and the
  several-document rules, the `type_text` paragraph cap, the 1 MiB request
  line, the new read-root folders and the link-into-write-root refusal, the
  integrity-check refusal and the `.png`-only `file.exportPng`.

## Release-tag recheck of all thirteen apps at their November 5 releases — 2026-11-05

Pull requests #13 to #16 (releases 1.5.9 to 1.5.12) moved pins after the 1.5.8
recheck without a card review, and upstream published a new release of all
thirteen apps on 2026-11-05, which the next daily refresh pins. Each repository
is reviewed here from the tag last rechecked in the section above to that latest
release, by `git log`, `git diff`, `git show` and `gh release view` on blob-less
clones; nothing from upstream was built or run and no asset was downloaded, so
archive layouts rest on the packaging scripts. Each app had its own reviewer, and
the launch flags, smoke tools and the security statements on FigCraft, GridCraft,
WordCraft and EffectCraft were checked again against the tags. Every catalog
launch is still accepted with unchanged meaning, every smoke tool still exists
with no required parameter, and no tool was removed or renamed; FigCraft added
`wait_for_changes` and PdfCraft ten tools. No root flag appeared for CADCraft,
FilmCraft, GridCraft or LightCraft. Each release carries its three archives and
`SHA256SUMS.txt`. PhotoCraft (since 0.18.0) and DesignCraft (since 0.17.1) now
bundle their CLI in the macOS app, which corrects both cards; `setup` still installs
the release zip. Every card's recheck date is now 2026-11-05.

- CADCraft v0.17.1 (`a54d694`; 213 commits over tags v0.14.0..v0.15.1..v0.16.0
  ..v0.17.0..v0.17.1): launch `cadcraft-cli mcp` is accepted with unchanged
  meaning. `McpArgs` in `apps/cadcraft-cli/src/args.rs` is untouched (still
  `--connect`, `--lazy`, `--launch` and the shared settings flags
  `--config-dir`, `--fontalt`, `--fontfallback`); plain `mcp` stays headless
  with no root or confinement flag, and `SECURITY.md` (new in 0.17.1) says
  agents can read and write any path the user can, no workspace roots yet.
  The only new subcommand is `roundtrip` (batch open/save/compare of a drawing
  folder, writes report.md/report.json), not an MCP concern. Tools: the 15
  definitions in `crates/mcp/src/tools.rs` are byte-identical to v0.14.0 (no
  tool added, removed or renamed, no required parameter changed;
  `docs/mcp.md` unchanged). Smoke tool `inspect_drawing` exists, has no
  required parameter (optional `entities`, `limit`) and maps to the read-only
  `drawing.inspect`. Packaging: the release lists `SHA256SUMS.txt`,
  `cadcraft-cli-0.17.1-macos-universal.zip`,
  `cadcraft-0.17.1-linux-x86_64.tar.gz` and
  `cadcraft-0.17.1-windows-x64-portable.zip`; packaging diffs only add FreeBSD,
  a Flatpak OCI image and Linux signing (`.asc`, `LINUX_SIGNING_KEY`); archive
  contents were not opened. Behaviour: 0.17.0 render, save, export and WBLOCK
  create a missing target folder, render reports `createdFolder` (#2260,
  #2668); plot style and plotter files save atomically; backups of same-named
  drawings no longer overwrite each other (#2537). 0.15.1 bounds the MCP
  client's reply read at 256 MiB (#1925). 0.17.1 runs DWG reads and writes in
  a child copy of the binary (`--dwg-worker`, 30 minute limit, no memory
  limit). Many JSON-command argument validations (#2399, #2294, #2406, #2655)
  and LISP angle variables in radians (#2482). No new network use in the
  CLI or MCP crates. Card: added the unchanged-parser and no-roots note, the
  created-folder behaviour, the DWG worker and the date.

- DeckCraft v0.15.1 (`9bac60f`; 318 commits over tags v0.12.0..v0.15.1, with
  v0.13.1, v0.14.1 and v0.15.0 never reviewed): launch, `mcp` parser
  (`apps/deckcraft-cli/src/main.rs`, `automation_args.rs`) still accepts the
  catalog launch `mcp --automation-read-root {work} --automation-write-root
  {outputs}` with unchanged meaning; no new mcp flags or environment variables.
  The one change is PR #1500: both root flags are now repeatable (a second
  occurrence used to be an error), any listed root grants access, the stderr
  confinement line and the rejection text now say "roots" ("outside the read
  roots ..."); `--connect` with roots is still an error, a missing root still
  stops the server. Tools (`crates/mcp/src/tools.rs`): none added, removed or
  renamed, no changed required parameters; PR #1583 gives `insert_chart`
  optional x, y, w, h (all four place it). Smoke tool `list_commands` exists,
  only optional `filter`, readOnlyHint true. Packaging: the release lists
  SHA256SUMS.txt, `deckcraft-cli-0.15.1-macos-universal.zip`,
  `deckcraft-0.15.1-linux-x86_64.tar.gz` and
  `deckcraft-0.15.1-windows-x64-portable.zip`; packaging diffs only touch
  FreeBSD, Flatpak/OCI and signing (#1625, #1507); the archive contents were
  not downloaded, so the one-binary layout is unverified. Behaviour: stdio
  request frames are capped at 16 MiB (oversize gets a JSON-RPC error and is
  drained, invalid UTF-8 a parse error; #1513); `run --cmd-file` for the
  one-shot CLI (not MCP, #1493); new read-only command `slide.actions` (#1574);
  several commands now reject an invalid slide index or colour instead of
  using the selection (#1410, #1537, #1538, #1577, #1587, #1601); engine
  diff shows no new network use or script/macro execution in the MCP path
  (#1502 grants the desktop app update-check network access only; not
  reachable headless as far as read). Card: root flags repeatable, rejection
  wording, insert_chart box, 16 MiB frame limit, slide.actions, date.

- DesignCraft v0.17.2 (`16322ad`; 1336 commits over tags v0.14.0..v0.17.2,
  released as v0.15.2, v0.16.0, v0.17.0, v0.17.1, v0.17.2): launch accepted
  unchanged. `apps/designcraft-cli/src/automation_args.rs` is identical to
  v0.14.0, so `mcp --automation-read-root {work} --automation-write-root
  {outputs}` keeps its meaning (repeatable flags, `--connect` conflict, no
  roots granted for a kind left out); the `mcp` parser only gained a shared
  `value()` check that refuses an option value which is itself an option
  (`--connect --sample`), and non-UTF-8 arguments are now a usage error
  instead of a panic. No new root flag and no new launch environment variable
  found. New CLI subcommand `thumbnail FILE OUT [SIZE]` (reads a saved
  preview, writes a PNG atomically, refuses `OUT` equal to the input) and
  `<sub> --help`; `script --export` now prints export warnings to stderr
  (#2192, #1478). Tools: the 22-tool list in `crates/mcp/src/tools.rs` is
  identical, none added, removed or renamed, no required parameter changed.
  Smoke tool `inspect_document` exists, takes no parameters (`empty()`
  schema), read-only (`document.inspect`). MCP changes (#184, #1900): every
  input schema closed and nested keys checked with the path in the -32602
  error; all four annotation hints set (destructive/idempotent); panics
  outside a command become tool errors; screenshot without a path now uses a
  0700 private temp folder; render_page/export_png page 0 = exportPdf
  position 1 (description only). Packaging: release v0.17.2 holds
  `SHA256SUMS.txt`, `designcraft-cli-0.17.2-macos-universal.zip`,
  `designcraft-0.17.2-linux-x86_64.tar.gz` and
  `designcraft-0.17.2-windows-x64-portable.zip`, plus `.asc` signatures and
  a new GPG key asset (`LINUX_SIGNING_KEY` in release.yml). The archives were not opened; layout diffs: the macOS `.app` now also holds a signed
  `designcraft-cli` (#690), the standalone CLI zip is unchanged; Arch package
  built by craft-common-actions, a freedesktop thumbnailer is added to Linux
  packages, FreeBSD/Flatpak/OCI packaging changed. Release notes show no new
  network use, macro or script feature in the MCP/CLI path; the engine's
  `hyperlink.create` URL hits are tests. Other notes: TOC `createBookmarks`
  (docs/agents.md), type.char font warnings (#2190, #2193), table split capped
  at 1024 cells, raster decode past 1 GiB refused, style-name caps on Tagged
  Text/DOCX import. Card: macOS CLI bundling corrected, closed schemas/hints
  and page-index note added, recheck date moved to 2026-11-05.

- EffectCraft v0.21.1 (`df4cc09`; 1443 commits over tags v0.18.0..v0.21.1,
  releases v0.19.0, v0.20.0, v0.21.0, v0.21.1): launch unchanged. The `mcp`
  arm of `apps/effectcraft-cli/src/main.rs` still takes repeatable
  `--automation-read-root` / `--automation-write-root` plus `--autosave` and
  `--bridge PORT`; no new root flag, default or launch environment variable,
  so the catalog launch is accepted with the same meaning. Tools: the MCP
  tool set in `crates/automation/src/tools.rs` is identical (none added,
  removed or renamed, no new required parameter); `command_list`,
  `list_commands` and `list_effects` gain optional `compact`, and
  `get_layer` / `get_property` add `options` for popup properties. Smoke tool
  `doc_inspect` still exists, empty schema, read-only. Packaging: release
  v0.21.1 has `SHA256SUMS.txt`, `effectcraft-cli-0.21.1-macos-universal.zip`,
  `effectcraft-0.21.1-linux-x86_64.tar.gz` and
  `effectcraft-0.21.1-windows-x64-portable.zip` (plus .asc signatures, a new
  OCI/Flatpak helper, FreeBSD and web zips); packaging diffs
  (`packaging/linux/package.sh`, `release.yml`, Info.plist.in) do not change
  the archive layout. The archives were not opened to count binaries.
  Behaviour: confinement got stronger (#2131, #2719, #2479;
  `crates/automation/src/confine.rs`): headless sessions wrap footage and file
  services so footage outside the read roots shows as missing; file-taking
  commands (`file.importAep`, `layer.newModel`, `mediaBrowser.*`,
  `footage.relink`, model install) are path-checked; script panels,
  `script.runTasks`, `scriptui.*` and Scripting preference changes are
  refused while confined; `renderQueue.add`, `render.preRender` and
  `file.createProxy` need a saved project when no output is given. Render
  outputs may not replace footage, proxies or the project file, and two queue
  outputs on one file refuse the whole render (docs/mcp.md,
  docs/file-format-parity.md); `render_frame` with `path` now writes through
  that guard (`file.checkOutput` previews it). New: `file.importAep`
  (.aep/.aepx import, refuses lossy imports unless `allowLosses`),
  `camera.exportBlender`, SAM 2 Roto Brush models (install from file; select
  with `roto.model.select {wait:true}` after install), `file.import` of a
  numbered file is a still unless `sequence: true`. CLI-only: `run --commands`,
  project save lock, `bench --roto`, warnings on stderr; no network use added
  to MCP. Card: replaced the Cryptomatte detail with one 0.21.1 paragraph on
  the above; date set to 2026-11-05.

- FigCraft v0.15.1 (`9ab2c65`; 656 commits over tags v0.12.1, v0.13.1,
  v0.14.0, v0.15.0, v0.15.1): launch unchanged. `apps/figcraft-cli/src/args.rs`
  moved from a hand-written parser to clap (RFC-0012); `mcp` still takes
  `--automation-read-root` and `--automation-write-root` (repeatable, `--flag
  DIR` or `--flag=DIR`), so the catalog launch is accepted with the same
  meaning; `--attach` still conflicts with the roots, and a new `--timeout`
  (1-600 s, requires `--attach`) is the only new `mcp` flag. Unknown or
  repeated options are usage errors (exit 2). Env: FIGCRAFT_NO_SYSTEM_FONTS,
  FIGCRAFT_SERVER_KEY (plugin publish only). Tools: 18 -> 19, one added
  (`wait_for_changes`, comment events of an attached app, returns at once
  headless, PR 1465); none removed or renamed; no required parameter added.
  Every document tool gains an optional `document`; `inspect_document` and
  `get_node` gain `fields`/`outline`; `batch` gains `onError: "continue"` (PR
  1409); `key` gains `ctrl`. Tools, commands and batch steps now refuse
  argument names they do not take (PR 1460). Smoke tool `inspect_document`
  exists, requires nothing (`&[]`) and is annotated readOnlyHint true. Assets
  at v0.15.1: SHA256SUMS.txt, `figcraft-cli-0.15.1-macos-universal.zip`,
  `figcraft-0.15.1-linux-x86_64.tar.gz`, `figcraft-0.15.1-windows-x64-portable.zip`
  all present; packaging diffs (FreeBSD arch, Windows `portable` marker file,
  flatpak OCI) do not touch the CLI archive layout; archive contents not
  opened. Behaviour: docs/mcp.md now states that with roots set commands reach
  no network (collab host/join/publish/share, team libraries, plugin
  directories refused; PR 1095), except a root on a network share; attached
  replies are capped at 512 MiB (PR 1407); `font.download` installs fonts into
  the shared font folder on the desktop only after the user allows it in the
  app; `node.find` finds layers read-only. Other releases were app and engine
  fixes. Card: refreshed date; added the argument refusal, batch onError,
  fields/outline/document, node.find, wait_for_changes and the roots network
  note.

- FilmCraft v0.17.1 (`2fe0d04`; 909 commits over tags v0.14.0..v0.17.1, tags
  v0.15.0, v0.16.0, v0.17.0, v0.17.1; v0.17.1 itself has no notes and only a
  release-workflow/packaging delta over v0.17.0): launch, tools, smoke tool,
  packaging, then behaviour. `apps/filmcraft-cli/src/args.rs` is unchanged, so
  bare `filmcraft-cli mcp` is accepted as before (options --bridge, --project,
  --demo, --data-dir only); no root or confinement flag was added, and the
  card's os_only statement stands. No new environment variable affects a launch:
  FILMCRAFT_CONTROL_TOKEN/PORT already existed for --bridge and the app.
  The server's tool set (crates/automation/src/server.rs) is identical:
  command_list/run/batch, doc_inspect, project_inspect, sequence_inspect,
  media_import, render_frame, render_preview and the bridge ui_* tools; none
  added, removed, renamed, no parameter change. doc_inspect still takes no
  parameter and is annotated read_only/idempotent. Assets at v0.17.1:
  SHA256SUMS.txt, filmcraft-cli-0.17.1-macos-universal.zip,
  filmcraft-0.17.1-linux-x86_64.tar.gz, filmcraft-0.17.1-windows-x64-portable.zip
  (plus .asc signatures); the Linux/Windows packaging scripts are unchanged and
  The archives were not opened, so the one-binary layout is not re-verified.
  Behaviour: server.rs serialises bridge render_frame calls (#3872) and bounds
  queued parse-error replies; the bridge connect error now names
  FILMCRAFT_CONTROL_TOKEN (#3535). media.makeOffline deleteFiles deletes only a
  regular media file matching the identity recorded at import/relink (#3594);
  fileName is a bare name. Export: image sequences number their stills and the
  result adds lastPath/basePath, cancel cleans only those stills; export
  results carry warnings (one-frame In/Out, #3402); masks.track now applies in
  headless sessions (#3303/#3302); effects.apply appends to the stack end;
  effects.addKeyframe toggles and reports added; timeline.move accepts time
  objects and captions; timeline.delete alias (#3631); markers gain author,
  colour and URL fields (URL is only opened by an explicit UI action). New CLI
  project_lock.rs (#3926): --save runs take an OS lock on `.<name>.lock`; mcp
  does not. Flatpak gained --share=network for the app's update check; the
  desktop app only. No new scripts/macros or MCP-side network use found in the
  CLI/automation diff.
  Card: replaced the deleteFiles clause with the 0.15.0 restriction; added
  effects.apply ordering, addKeyframe toggle, image-sequence/warnings export
  results and the CLI --save lock; date 2026-11-05.

- GridCraft v0.16.1 (`e581bc9`; 564 commits over tags v0.13.0..v0.16.1, via
  v0.14.2, v0.15.0, v0.16.0): launch unchanged. `apps/gridcraft-cli/src/main.rs`
  `mcp` still parses only `--connect`, `--in` and `--sample` with no extra
  arguments (no diff of the parser), so `gridcraft-cli mcp` runs headless over a
  blank workbook; no root or confinement flag exists and the catalog's `os_only`
  stands. `GRIDCRAFT_CONTROL_TOKEN` matters only with `--connect`; the control
  channel now caps 16 waiting connections (#2722). Tools: none added, removed or
  renamed (`crates/mcp/src/tools.rs`, `docs/mcp.md`); `write_range` gains an
  optional `parse` (#3042) and returns `converted`; required parameters
  unchanged. Smoke tool `inspect_workbook` still exists, takes no parameters and
  maps to `document.inspect` (read-only). Packaging: `gh release view` shows
  `SHA256SUMS.txt` and `gridcraft-cli-0.16.1-macos-universal.zip`, plus
  `gridcraft-0.16.1-linux-x86_64.tar.gz` and
  `gridcraft-0.16.1-windows-x64-portable.zip`; packaging diffs touch only
  FreeBSD, Flatpak/OCI and the macOS Info.plist (localizations); archive
  contents were not opened, so the one-binary layout is not established here.
  Behaviour: v0.14.2 adds typed macros stored in the workbook (macro.list, get,
  save, run, check, debug, record; PRs #2144, #2152, #2550, `docs/macros.md`):
  a macro that reads or writes files, or came with an opened file, needs
  `approve: true`, data conflicts need `confirm`/`overwrite`, steps run in the
  script file sandbox with limits (100,000 steps, 60 s); `automate.runScript`
  trust rules unchanged. CSV export `values: true` (#2666), CSV open per-column
  date-order detection (#2765), `.xls` cell formatting import (#2495), Python
  cells stored as data with no code run (v0.16.0), network access granted for
  update checks in Flatpak (#2841). Card: write_range `parse`/`converted`, CSV
  date guess and exportCsv values, macro approval, Python cells; date moved.

- LightCraft v0.18.1 (`57024f0`; 725 commits over tags v0.15.0..v0.18.1;
  GitHub releases exist for v0.16.0, v0.17.0, v0.18.0 and v0.18.1, with no
  release object for the v0.16.1/v0.17.1 tags): launch unchanged. The `mcp`
  parser in `apps/lightcraft-cli/src/main.rs` is byte-identical over the range
  (`--connect`, `--headless`, `--demo`, `--compact`, `--library`, FILES; no
  root or confinement flag), so `lightcraft-cli mcp --compact` keeps its
  meaning. New in the CLI: a non-Unicode argument now exits with an error,
  `run`/`snapshot` scripts accept a UTF-8 BOM, `run` refuses a non-object
  `params` and aborts when an `--import` fails, `render`/`merge` read the
  downloaded lens database (never fetch it), and `calibrate` accepts Canon CRW
  and walks folders with a bounded, link-safe walk. Tools: `crates/mcp/src/tools.rs`
  adds, removes and renames no tool; the only schema change is the
  `tiffCompression` description (zip default). `render_photo`/`screenshot`
  now read back through a private 0700 temp folder (#2573) that is removed
  afterwards. Smoke tool `doc_inspect` is still a helper in compact mode, no
  required parameter, read-only. Packaging: release carries `SHA256SUMS.txt`,
  `lightcraft-cli-0.18.1-macos-universal.zip`, `lightcraft-0.18.1-linux-x86_64.tar.gz`
  and `lightcraft-0.18.1-windows-x64-portable.zip` (plus .asc signatures,
  AppImage/flatpak/OCI/deb/rpm/pkg, FreeBSD, MSIs, web zip); the diff only
  adds Flatpak OCI/FreeBSD packaging and a Linux signing key and
  `packages: write` in release.yml, nothing on the CLI archive layout (archive
  contents not unpacked here). Behaviour: `library.import` rejects an
  oversized `renameStart`; `export format: original` with `removeLocation` now
  also refuses originals embedding place names or malformed embedded XMP;
  strict parsing of HTTP lengths/ports and base64; connect-mode resends once a
  request that crossed the app's idle-close notice (#3069); exports from
  develop from a source at least twice their size, then resize down (#3281); at most 64 red-eye corrections per photo. No new disk writes,
  scripts, macros or network use by the CLI/MCP found; the release notes' update
  check network grant belongs to the desktop app (#3269). The command registry
  was not diffed command by command. Card: updated the removeLocation
  refusal, TIFF default, Lanczos/export-size note, new limits and temp-folder
  and resend notes, and the recheck date.

- PdfCraft v0.18.2 (`7faa4f35`; 836 commits over tags v0.15.0..v0.18.2,
  through v0.16.1, v0.17.0, v0.18.0 and v0.18.1): launch unchanged.
  `apps/pdfcraft-cli/src` and `docs/mcp.md` have no diff since v0.15.0, so
  the catalog `mcp --automation-read-root {work} --automation-write-root
  {outputs} --root {work} --compact` is accepted with the same meaning; no new
  flag, default or launch environment variable, and no new root flag. Tools:
  179 to 189, ten added (`bookmark_copy`, `bookmark_export`, `bookmark_import`,
  `bookmark_from_text_styles`, `text_styles`, `doc_backdrops`,
  `doc_bates_multi`, `model_add`, `model_render`, `text_script`), none removed
  or renamed; no existing required parameter changed (`form_delete_field` gained
  an optional `widget`, `image_edit`/`doc_export_office`/`fill_sign_add` gained
  optional values). Smoke tool `doc_inspect` still exists, `doc` optional, no
  required parameter, read-only (`.ro()`); `render_preview` now appends a JSON
  warnings part (#4494). Packaging: the v0.18.2 release lists
  `SHA256SUMS.txt`, `pdfcraft-cli-0.18.2-macos-universal.zip`,
  `pdfcraft-cli-0.18.2-linux-x86_64.tar.gz` and
  `pdfcraft-0.18.2-windows-x64-portable.zip` (plus signatures, `.asc`, new
  Flatpak/OCI and web assets); archive contents were not downloaded, and the
  diff touches only Flatpak/FreeBSD/DMG scripts and release.yml (`packages:
  write`, signing key), not the CLI archive layout. Behaviour: the new file
  tools go through `Automation::resolve` (`bookmark_export` out and
  `doc_bates_multi` outputs write-checked; `bookmark_import` file and
  `model_add` path read-checked; `read_model` added to the unit test's
  resolved-by-caller list, file_access.rs). `doc_reduce` and
  `doc_optimize` gained black-and-white handling (CCITT/JBIG2, #4304, #4320),
  `redact_apply` clears pixels of JBIG2 scans (#5461), `doc_export_office`
  writes Markdown and `html_mode` (#5208, #5938), `doc_import_data` can take
  another PDF's comments, the hidden-information removal tool fails when listed categories hold
  nothing, and 0.18.1 hardened redaction, audit and XFA script handling
  (#5868, #5866, #5875, #5987). No new scripts, macros or network use in the
  MCP path found; the update-check network grant (#5189) is the desktop app.
  Card: tool count 189 with the 0.18.2 additions and render warnings, 3D and
  bookmark file roots, trimmed older version history, recheck date.

- PhotoCraft v0.20.2 (`7c12f64`; 1417 commits over tags v0.17.0..v0.20.2,
  releases 0.18.0, 0.19.0, 0.20.1, 0.20.2): launch unchanged. The `mcp`
  parser in `apps/photocraft-cli/src/args.rs` has no diff; the catalog launch
  (`mcp --automation-read-root {work} --automation-write-root {outputs}`) is
  accepted with the same meaning, `PHOTOCRAFT_CONTROL_PORT` still switches to
  the bridge and refuses root flags. No new root flag. Roots:
  `crates/automation/src/workspace.rs` now canonicalises each root once and
  opens that directory as the capability; an absolute request path is accepted
  beneath either the canonical or the configured spelling, suffix traversal
  still refused; new smart-object SVG commands are on the ambient-path deny
  list. Tools: the 25 `#[tool]` functions are identical (none added, removed
  or renamed, no new required parameter); `doc_open` and `doc_place` gain
  optional `approve_high_memory` (default false, wrong type refused), and
  `doc_save` gains `tiffCompression`, `tiffTransparency`, `tiffPyramid`,
  `pcraftFullComposite`. Memory refusals now return structured `required`,
  `soft`, `hard`, `available` fields. Smoke tool `doc_inspect`: still present,
  no required parameter, read-only. Packaging: release has `SHA256SUMS.txt`,
  `photocraft-cli-0.20.2-macos-universal.zip`,
  `photocraft-0.20.2-linux-x86_64.tar.gz` and
  `photocraft-0.20.2-windows-x64-portable.zip`; the Windows portable zip now
  archives the folder contents and checks for `photocraft-cli.exe` at the root
  (package.ps1); the macOS app bundles a signed CLI since 0.18.0 (#4742), so the card's
  "holds only the desktop app" is corrected; the Linux AppImage
  carries the CLI (`--cli`). Per-archive binary counts were not unpacked.
  Behaviour: `malloc_tuning::apply` re-executes a glibc Linux CLI once with
  `MALLOC_TRIM_THRESHOLD_` (#8743); closed documents release scratch memory;
  `.pcraft` saves refuse previews from unreadable scratch tiles; CLI `batch`
  gains `--recursive`, `--naming`, `--error-log`, `--stop-on-error`,
  `--approve-high-memory`. No new network use in the CLI/MCP crates found
  (the Flatpak network grant in 0.18.0 is for the desktop update check); docs/mcp.md
  unchanged. Card: added the AppImage and re-exec note, `approve_high_memory`
  and TIFF/.pcraft save options, the scratch save refusal; trimmed older
  history-option detail; date set to 2026-11-05.

- SoundCraft v0.17.1 (`81c1121`; 200 commits over tags v0.14.0, v0.15.0,
  v0.16.0, v0.17.0, v0.17.1): `mcp` parser unchanged (`apps/soundcraft-cli/
  src/mcp.rs`, `args.rs` differ only in a `script --keep-going` help text);
  the catalog launch with `--automation-read-root`/`--automation-write-root`
  is still accepted with the same meaning, no new root or other flag, and
  `crates/engine/src/file_access.rs` and `docs/mcp.md` are untouched. The
  CLI now installs a stderr logger (`logger.rs`: `warning:`/`error:` lines
  such as a plug-in that fails to load; stdout stays protocol-only), and
  `script --keep-going` exits nonzero after command errors (#1145). Tools:
  the same 17 in `crates/automation/src/mcp.rs`, none added, removed or
  renamed, no changed required parameter; the only change is JSON-RPC
  hygiene (an empty batch or non-object message gets -32600, #1160). Smoke
  tool `inspect_session` exists, `detail` optional, calls `session.inspect`
  (read-only). Assets: `SHA256SUMS.txt`, `soundcraft-cli-0.17.1-macos-
  universal.zip`, `soundcraft-0.17.1-linux-x86_64.tar.gz` and `soundcraft-
  0.17.1-windows-x64-portable.zip` are present; packaging diffs only add
  Flatpak/OCI helpers, FreeBSD aarch64 naming and a Linux signing secret, no
  layout change (archive contents not unpacked). Behaviour: a WAV bounce
  now writes a `bext` TimeReference from the session timecode start
  (`io.rs`); `read_bundle` refuses bundles whose files share data; MIDI
  import refuses more than 512 tracks or 10000 tempo changes, score export
  (MusicXML/SVG) is size-bounded (#993, #1193), the command journal is a
  10000-entry ring with params clamped to 64 KiB (#995, #1194), autosave
  shares one copy per decoded buffer; `setup.hardware`/`setup.playback_
  engine` validate `buffer_size` (16..=8192 or null), no longer round it and
  report `applied: false` headless (#1077); many overflow, clamp and
  decoder-bound fixes (H.264, CAF, WAV, FLAC, tempo math). No new network
  use, scripts or macros found. Card adds the refusals, the headless
  `setup.*` note and the WAV timecode stamp, and moves the recheck date.

- VectorCraft v0.21.1 (`f6aa430`; 1,518 commits over tags v0.18.0, v0.19.0,
  v0.20.0, v0.21.0 and v0.21.1): launch unchanged. `apps/vectorcraft-cli/
  src/main.rs` keeps `mcp [--connect | --headless] [--automation-read-root
  DIR]... [--automation-write-root DIR]...`, so the catalog launch is
  accepted with the same meaning; the OLD..NEW diff there only moves Windows
  font and core-affinity code, and no flag, default or environment variable
  was added. Roots cover the same files, with two Windows-only tightenings in
  `crates/engine/src/file_access.rs`: a `:` in a path component (NTFS
  alternate data stream, #3604, 0.20.0) is refused, and a `\\server\share`
  path is refused by name unless a root is itself on a share. Tools: the
  `crates/mcp/src/tools/definitions.rs` diff adds, removes and renames none;
  no required parameter changed. New optional parameters: `save_file`
  `precision` (0-9 decimals for native path coordinates, that save only, a
  .ai ignores it; 0.21.1) and `pointer_gesture` `backquote`, `tiltX`, `tiltY`,
  `rotation` (pen data; `backquote` is the held-key state). The command
  `file.exportForScreens` gains `includeArtboardFill`. Smoke tool: `doc_inspect`
  is still defined (`definitions.rs`, `dispatch.rs`), takes only optional
  depth, childLimit, ids, kind, limit and offset, and stays read-only.
  Packaging: release v0.21.1 lists `SHA256SUMS.txt`,
  `vectorcraft-cli-0.21.1-macos-universal.zip`,
  `vectorcraft-0.21.1-linux-x86_64.tar.gz` and
  `vectorcraft-0.21.1-windows-x64-portable.zip`; `packaging/*/package.sh` and
  `package.ps1` are unchanged for these archives (one `vectorcraft-cli`
  beside the desktop binary in the Linux and Windows archives; the Windows 7
  build was removed, #4497; new Flatpak/OCI assets). Behaviour: MCP line reader
  now accepts a CRLF line of exactly the maximum length (#4409); busy replies
  no longer echo request ids over 256 bytes; PNG decodes for `render_preview`
  and window captures are capped (8192 and 16384 a side, 256 MiB), so a
  corrupt reply is refused. Hardening in 0.19.0-0.21.0 refuses mistyped
  parameters (artboard, layers, recolor, grid counts) and bounds SVG, EPS and
  mesh imports; none adds a disk write, script, macro or network use for an
  agent. Release notes of v0.21.1 are empty (release-pipeline commits only).
  Card: save_file `precision` and pointer_gesture pen keys added, the Windows
  path refusals added, recheck date moved to 2026-11-05.

- WordCraft v0.15.2 (`edfea68`; 248 commits over tags v0.12.0..v0.15.2,
  with v0.13.2, v0.14.0, v0.15.0 and v0.15.1 unreviewed before): launch
  unchanged. `apps/wordcraft-cli/src/automation_args.rs` is untouched and the
  `mcp` parser in `main.rs` gained only startup code, so `mcp
  --automation-read-root {work} --automation-write-root {outputs}` is accepted
  with the same meaning; no new root flags. New environment variable
  `CRAFT_LANGUAGE_PACK_INDEX` (URL or path to an unpinned test index of
  language packs; the CLI prints a stderr note when set). Tools: `crates/mcp`
  `tools.rs` has no diff, so none added, removed, renamed, and no required
  parameter changed; `inspect_document` exists, takes no required parameter
  (optional `doc`) and is read-only (readOnly hint true). Packaging: `gh
  release view` shows SHA256SUMS.txt, wordcraft-cli-0.15.2-macos-universal.zip,
  wordcraft-0.15.2-linux-x86_64.tar.gz and
  wordcraft-0.15.2-windows-x64-portable.zip. Linux/Windows packaging scripts
  still stage wordcraft-cli(.exe) beside the app, unchanged; the macOS CLI zip
  contents were not opened (no download). Release assets now also carry
  detached signatures (.asc), Flatpak/OCI, FreeBSD and web builds (#5126,
  #4975 release-token hardening). Behaviour: 0.15.0 (#5208, 0.15.1 #5224)
  adds commands proof.packs, proof.installPack, proof.removePack for spelling
  Language packs. Installs download (network use) only while the person has
  turned downloading on in the app; commands never turn it on, archives are
  sha256-checked against a pinned index. docs/mcp.md says installs and
  removals are refused when the font store's language-packs folder is outside
  the write root. The root-check code was not read; that sentence rests on
  the docs. 0.14.0 #4289: page parameters saturate instead of wrapping to
  page 1, and render_page rejects an unrepresentable page (test in
  crates/mcp). 0.14.0 also adds a View > Macros dialog (#4426, UI only) and
  print pagesPerSheet/booklet options (control-protocol.md). 0.15.0 refuses
  packages declaring too many zip entries (#3660) and 0.15.1 hardens font and
  TIFF parsing. Card: added the language-pack commands, consent, write-root
  and env-variable note, the page-saturation note, and the date.

## MaterialCraft and TextureCraft added to the catalog — 2026-11-05

Every repository of the `storytold` organization was listed against what a
catalog entry needs, then MaterialCraft v0.1.2 (`1639314`) and TextureCraft
v0.3.2 (`ef8dfba`) were reviewed on blob-less clones. Nothing from upstream was
built or run and no release asset was downloaded; the release metadata and
`SHA256SUMS.txt` are the only files fetched from a release.

- Both `mcp` parsers are hand-written tables that refuse an unknown option, take
  a value flag repeatedly with the last use winning, and start a headless
  in-process session. MaterialCraft (`apps/materialcraft-cli/src/main.rs`) takes
  `--bridge`, `--token`, `--read-root` and `--write-root` only, so the catalog
  gives it the short spelling; TextureCraft (`apps/texturecraft-cli/src/main.rs`)
  takes those and `--automation-read-root`/`--automation-write-root` as aliases,
  so it keeps the suite's spelling. Neither root flag has a minimum release
  (`ROOTS_SINCE`), since both apps enter the catalog above their introduction.
- Confinement (`crates/automation/src/workspace.rs`, near-identical in both):
  `AuthorizedWorkspace` holds a `cap-std` directory handle per root; a request
  path is forward-slash and relative, `..`, absolute paths, drive prefixes and
  link escapes fail, and a missing root denies that authority. Reads take regular
  files up to 256 MiB; writes go through a temporary file and a rename.
  `authorize_command` keeps `command_run` off every `file.*` command (MaterialCraft
  allows `file.new` and `file.newPackage`, TextureCraft `file.close`,
  `file.removeUnused` and a path-less `file.reimportMesh`) and off any command
  given `path` or `dir`.
- One exception, recorded on the TextureCraft card and in the safety reference:
  `crates/engine/src/link_cmds.rs` runs `materialcraft-cli run <temp>/source.mcraft
  file.exportMaterial` for a `.mcraft` given to `material_load` and for each
  `material.link.*` re-cook (`material.link.set` cooks by default). The binary
  comes from `MATERIALCRAFT_CLI`, then beside the running program, then PATH, so
  under `setup` the sibling install is what runs, with the user's full access and
  outside TextureCraft's roots. A `.mcmat` needs no child process, but MaterialCraft
  can write one only from its CLI and app, because its workspace sandbox refuses
  `file.*` (upstream `docs/gaps.md`, gap 4).
- Tools: `session_inspect` is each app's smoke tool, with no parameter, returning
  the session as JSON; it is a plain `session.inspect` call. The bridged tools
  (`view_screenshot`, `viewport_screenshot`, `ui_*`) stay out of the catalog launch.
- Network: the only socket code in the CLI and automation crates is the loopback
  bridge and `serve --port`, which the catalog launch does not use. The Linux
  tarball and Windows portable zip stage the CLI beside the app and the macOS
  `-cli-` zip holds it as the only binary beside its docs (`packaging/*/package.*`);
  the archives themselves were not opened, so `sign_releases.py` is the first check
  of the layout, on the same rule that accepts the other apps' archives.

Left out, with the reason in [ADR-001](architecture.md): Craft Anything v0.3.0
(`e6280b5`), whose `mcp` has `--all-tools` and `--inbox` but no file root, whose
314 tools include running target code, Frida and adb, whose app drives a coding
agent, and which registers itself with `craft-anything-cli setup`. The ArtCraft
desktop app (release `artcraft-v0.41.0`, installers only) and the ArtCraft Launcher
ship no MCP CLI; AniCraft is an empty repository, CraftHub holds a README, and
ArtCraft-X has no release. MaterialCraft and TextureCraft are the apps the operator
had installed locally that the catalog lacked; Craft Anything is the third.

Still open: the local `preflight` and `probe` of both pinned binaries that AGENTS.md
asks of a launch change, and every native acceptance scenario.

## MCP 2026-07-28 tool schema audit — 2026-11-05

The SDK 2.3.0 `Tool` model types `input_schema` as `dict[str, Any]`, so the probe
accepted any object until `validate_tool` checked the rule itself. A hard check in
`setup` can stop the release workflow, so all fifteen apps were audited first at
the tags above, by source and without running anything. Six apps build tools with
a `tool()` helper, and parsing every call site found only `obj`, `empty` (a closure
over `obj`) and `with_doc`: DeckCraft 25, DesignCraft 26, FigCraft 19, GridCraft 22,
VectorCraft 33 and WordCraft 17 tools. EffectCraft's `schema()` and PdfCraft's, with
its 189 `.with()` calls and two compact helper tools, return `type: "object"`, as do
CADCraft's, LightCraft's and SoundCraft's literals. FilmCraft, PhotoCraft, MaterialCraft
and TextureCraft use rmcp, with only struct parameter types and, for tools with no
parameter, `schema_for_empty_input`, read at rmcp 3.8.0 (PhotoCraft's lock has 3.6.0).
Five live `tools/list` schemas from older installed builds agreed: FilmCraft,
PhotoCraft, DesignCraft, GridCraft and VectorCraft. The first complete proof is the
next workflow run, whose `verify` jobs probe every tool of every app.

## Plugin icon — 2026-11-05

The ArtCraft Launcher icon (`assets/app-icon/artcraft-launcher-1024.png` in
`storytold/craft-launcher`) was considered and not used. That repository's
`assets/app-icon/LICENSE.txt` and `docs/brand/LICENSE-brand.txt` make it an ArtCraft
trademark outside its MIT and Apache-2.0 licenses: usable only in ArtCraft Launcher,
never in the logo or icon of anything else without the ArtCraft Team's written
permission, and never so as to suggest endorsement. Storytold states no affiliation,
so the operator chose an original mark instead. `assets/icon.svg` is the source;
`assets/logo.png` (1024 px) and `assets/icon.png` (256 px) are ImageMagick renders of
it. The icon fields come from the [Claude plugin
reference](https://code.claude.com/docs/en/plugins-reference) and [OpenAI plugin
packaging](https://developers.openai.com/plugins/build/plugins); Claude Code itself
does not read `icon`, only Anthropic's directory does. The rendered Codex and directory
listings were not seen.

## No pin moved for 1.6.0 — 2026-11-05

1.6.0 changes no pin: the thirteen existing rows are those of release 1.5.12
(pull request #16), and the MaterialCraft and TextureCraft rows are the ones seeded
in the catalog section above, with no Sigstore bundle yet. The cards were rechecked
at the November 5 releases, so they describe tags slightly newer than those pins until
the next release-workflow run. A tag that run pins and these sections did not
review needs its own recheck.

## Release-tag recheck of all fifteen apps at their November 12 releases — 2026-11-13

Pull requests #17 to #21 (releases 1.6.1 to 1.6.5) moved every pin after the
November 5 recheck without a card review; the 2026-11-12 releases they pinned are
still each app's latest on 2026-11-13. Each repository is reviewed here from the
tag last rechecked (the section above, and the catalog section for MaterialCraft
and TextureCraft) to that pin, by `git log`, `git diff`, `git show` and `gh release
view` on blob-less clones; nothing from upstream was built or run and no asset was
downloaded, so archive layouts rest on the packaging scripts and release asset
lists. Nine reviewers covered the fifteen apps. PhotoCraft, VectorCraft, PdfCraft,
LightCraft and FilmCraft rebuilt their release branches, so some old tags are not
ancestors of the pin; those reviews compare trees, and their commit counts are the
commits reachable from the pin but not from the old tag. For the thirteen apps
installed on the developer Mac, the tool lists were also compared with today's
probe evidence of the pinned binaries (`setup --upgrade`, `tools/list` and the
smoke call, all `discovery_and_call_passed`).

Every catalog launch is still accepted with unchanged meaning, every smoke tool
still exists with no required parameter and read-only, and no tool was removed or
renamed. WordCraft added `insert_table` and PdfCraft nineteen tools (208 in all;
`object_move` no longer requires `objects`); others gained optional parameters
only. No root flag appeared for CADCraft, FilmCraft, GridCraft or LightCraft
(GridCraft's new sandbox confines helper processes, not `mcp`), and no
`config/apps.json` change is needed. Each release carries its three pinned archives
and `SHA256SUMS.txt` at the pinned sizes. Findings that change how an agent works:

- PhotoCraft 0.23: a path-less `doc_save` after `doc_open` is refused under the
  catalog's distinct `{work}` and `{outputs}` roots (it used to write the same
  relative name below the write root); the read root may repeat.
- PdfCraft 0.21: `doc_open`, `doc_save` and `doc_print` run the document's own
  JavaScript (document-level, /OpenAction, Will Save, Will Print) by default;
  Office inputs start an installed LibreOffice and OCR may start Tesseract, both
  outside the roots.
- VectorCraft 0.23: a heavy or permission-listing plug-in no longer installs under
  the root flags (`allowHeavy` and `grant` need `--allow-plugin-grants`, which the
  root flags refuse); the card's `allowHeavy` advice was wrong and is replaced.
- MaterialCraft 0.3: `package_open` reads every `.sbs` package an opened one
  instances with plain file reads, outside the read root; `safety.md` and the
  README now say so.
- MaterialCraft 0.4 writes `.mcmat` version 2 and `package.sbs` `.mcraft`
  packages, while TextureCraft 0.6.1 reads `.mcmat` version 1 and `.mcraft` by
  `package.json`: a linked material from MaterialCraft no longer loads, so the
  cross-app handoff guide now hands over exported maps only.
- FilmCraft 0.20 and LightCraft carry network download commands (voices and
  Whisper models; place names, lens database, models) that need approval; both
  FilmCraft ids are in the pinned macOS binary (string search, not run).
- DeckCraft 0.18.1 checks `review.addToDictionary` against the write roots, which
  corrects the card.

Two counts in the November 5 section were wrong: PhotoCraft has 26 tools at
v0.20.2 (not 25) and DesignCraft 26 (not 22); both are unchanged at the new pins.
MaterialCraft has taken the `--automation-*` root aliases since 0.2.0, so the
comments in `storytold_tools/catalog.py` and `tests/test_catalog.py` that said it
refuses them are corrected; the catalog keeps the reviewed short spelling. Every
card's recheck date is now 2026-11-13.

- CADCraft v0.20.1 (`7526dc6`; 437 commits over tags
  v0.17.1..v0.18.0..v0.19.0..v0.20.0..v0.20.1): launch `cadcraft-cli mcp` is
  accepted with unchanged meaning. `apps/cadcraft-cli/src/args.rs` (`McpArgs`:
  `--connect`, `--lazy`, `--launch` and the shared `--config-dir`,
  `--fontalt`, `--fontfallback`), `apps/cadcraft-cli/src/main.rs` and
  `crates/mcp/src/args.rs` have no diff; plain `mcp` stays headless with no
  root or confinement flag, and `SECURITY.md` is unchanged (agents reach any
  path the user can, no workspace roots yet). The only new environment
  variable is `CADCRAFT_OPTIONS_SHOTS` (desktop Options dialog captures).
  Several v0.18.0 release-note PRs (#2672, #2673, #2717, raster images, SHX
  fonts) were already in the v0.17.1 tree, so findings go by tag diffs. Tools:
  `crates/mcp/src/tools.rs` still defines 15 (12 headless, matching the
  probe's `tools/list`); none added, removed or renamed, no required parameter
  changed; `render` gains optional `background` and `plot_style` (#803, PR
  #2818, v0.18.0; `crates/engine/src/render_look.rs`, the `docs/mcp.md` render
  row, `docs/control-protocol.md`). Smoke tool `inspect_drawing` exists, has
  no required parameter (optional `entities`, `limit`) and maps to the
  read-only `drawing.inspect`; the probe call passed. Packaging: every release
  lists `SHA256SUMS.txt` (and `.asc`),
  `cadcraft-cli-0.20.1-macos-universal.zip`,
  `cadcraft-0.20.1-linux-x86_64.tar.gz` and
  `cadcraft-0.20.1-windows-x64-portable.zip` at the pinned sizes; v0.19.0
  drops the Windows x86 builds; `packaging/macos/package.sh` is unchanged (the
  CLI stays in its own zip) and packaging diffs only add the Flatpak
  `--talk-name=org.freedesktop.Flatpak` (PRs #3075, #3078) and
  `packaging/web/README.md`; archive contents were not opened. Behaviour:
  v0.18.0 opens a drawing on its saved view (`open` reports `saved_view`, PR
  #1626), PLOT takes PNG/SVG/PDF from the path's extension and refuses a
  formatless or contradicting path (PR #2585), and properties.set/CHPROP leave
  objects on locked layers out with a `locked` count (PR #2612); v0.19.0 keeps
  ALIASEDIT aliases in the desktop profile only, the headless CLI none (PR
  #1908); v0.20.0 reads RECOVER, INSERT, IMPORT, COMPARE, NEW templates,
  DATALINK (8 MiB) and STYLESMANAGER (4 MiB) through the capped reader (PR
  #2687), charges more LISP work to one budget (PR #2741), and the `--connect`
  client sends its token only to 127.0.0.1:PORT and reads it only from an
  owner-only file (PR #2718). No new network use in the CLI or MCP crates.
  Card: render background/plot_style, saved view, plot format and locked-layer
  notes, the v0.20.0 capped reads, the parser line and the date.

- DeckCraft v0.18.1 (`7cc73ab`; 232 commits over tags
  v0.15.1..v0.16.0..v0.17.0..v0.18.0..v0.18.1): launch unchanged.
  `apps/deckcraft-cli` (`main.rs`, `automation_args.rs`) is identical to
  v0.15.1, so `mcp --automation-read-root {work} --automation-write-root
  {outputs}` keeps its meaning (repeatable roots, `--connect` conflict, a
  missing root stops the server); no new flag or environment variable.
  `docs/mcp.md` unchanged; the repository has no SECURITY.md. Tools
  (`crates/mcp/src/tools.rs`): definitions unchanged and the probe lists the
  same 25 tools, none added, removed or renamed, no required parameter
  changed. PR #1759 (v0.18.1) bounds the `batch` tool at 1000 commands and
  64 MiB of gathered results (failures and the escaped reply counted) and a
  JSON-RPC batch at 1000 messages and 64 MiB of replies
  (`crates/mcp/src/server.rs`, `crates/mcp/tests/it/batch_budget.rs`). Smoke
  tool `list_commands` exists, only optional `filter`, readOnlyHint true; the
  probe call succeeded. Packaging: release v0.18.1 lists `SHA256SUMS.txt`,
  `deckcraft-cli-0.18.1-macos-universal.zip`,
  `deckcraft-0.18.1-linux-x86_64.tar.gz` and
  `deckcraft-0.18.1-windows-x64-portable.zip` (sizes and digests match
  config/releases.json); packaging diffs only add a nightly dry run and a
  credits job to `release.yml`, the Flatpak updater permission (#2045) and web
  notes; the archives were not opened. Confinement
  (`crates/engine/src/file_access.rs`, `spell.rs`): PR #1754 (v0.18.1) checks
  the user-dictionary append of `review.addToDictionary` against the write
  roots (refused outside them; reading the dictionary stays unchecked), and
  root checks now take non-UTF-8 paths as opened. Commands that now refuse bad
  input instead of guessing: table `cells` lists (#1875) and SmartArt flip
  (#1881) in v0.16.0, `format.paragraph` align (#1950) and `shape.adjust` /
  `shape.quickStyle` index (#1934) in v0.17.0, re-editing a photo album past
  its limits (#1755). Several v0.16.0 release-note PRs (#1680, #1686, #1792)
  were already in the v0.15.1 tree; media demuxers moved to craft-libs
  (#2047), updater changes are desktop-only, and the engine diff shows no new
  network use or script execution in the MCP path. Card: user-dictionary note
  corrected, batch limits, the new refusals, date.

- DesignCraft v0.20.1 (`33a4678`; 120 commits over tags
  v0.17.2..v0.18.0..v0.19.0..v0.20.0..v0.20.1): launch accepted unchanged.
  `apps/designcraft-cli/src` (`main.rs`, `automation_args.rs`) and all of
  `crates/mcp` have no diff (only an example and a test under
  apps/designcraft-cli changed), so `mcp --automation-read-root {work}
  --automation-write-root {outputs}` keeps its parser, repeatable flags and
  `--connect` conflict; no new flag or launch environment variable.
  Confinement: `crates/engine/src/file_access.rs` now compares the canonical
  path with each root component by component exactly instead of lower-casing
  on Windows (#2205, shipped in v0.20.1 although its release notes list only
  #2627): a case variant still reaches the same folder on an ordinary Windows
  volume, a case-distinct sibling in a case-sensitive folder stays outside;
  docs/mcp.md still says "On Windows case is ignored". The same PR makes
  recovery read only regular entry files. Whole-file reads in
  `crates/engine/src/io.rs` refuse devices and pipes, open non-blocking and
  stop at 4 GiB (#2227); the new `io::create_dir_all` checks the write root
  (#1342); `file.package` checks Document Fonts against the read roots at
  package time and copies a font from its loaded bytes (#2208). Tools:
  `crates/mcp/src/tools.rs` unchanged, 26 tools as at v0.17.2 (the Nov 5
  bullet's "22" was a miscount), matching the probe; none added, removed or
  renamed, no required parameter changed. Smoke tool `inspect_document`:
  `empty()` schema, readOnly hint, `document.inspect`; the probe call passed.
  Engine: `file.exportBatch`, `file.exportPresets`, `file.saveExportPreset`
  and `file.deleteExportPreset` (0.18.0, #1342, `cmd/export_batch.rs`) write
  layouts by versions under `dir` through `io::create_dir_all`/`write_file`
  (write root), or return base64 up to 512 MiB, at most 5000 files and 24
  versions; presets live in `Prefs`, which only the desktop app saves to
  prefs.json. #1342 also adds `layout.parents.duplicate`, `layout.alternate.*`
  and `file.print` layouts/separateJobs. `layout.pages.delete` and
  `layout.pages.applyParent` refuse an index past the end or a non-integer
  entry and return counts (0.19.0, #2460). GREP refuses subroutine calls and
  bounds empty-match scans (0.20.0, #2179); nested `script.run` is capped at
  depth 8 and 100,000 steps, interpolated text at 16 MiB (#2233); table
  commands take a `table` id with nothing selected (#2607, docs/mcp.md "Tables
  without a selection"). Packaging: release v0.20.1 lists SHA256SUMS.txt,
  designcraft-cli-0.20.1-macos-universal.zip,
  designcraft-0.20.1-linux-x86_64.tar.gz and
  designcraft-0.20.1-windows-x64-portable.zip with the pinned sizes and
  digests; `packaging/macos/package.sh` and `nfpm.yaml` have no diff (the
  `.app` still bundles `Contents/MacOS/designcraft-cli`; Linux
  `/usr/bin/designcraft-cli`); Flatpak gains
  `--talk-name=org.freedesktop.Flatpak` for the updater (#2626, #2627),
  release.yml a nightly dry run and a credits job. No new network use, macro
  or script feature in the MCP/CLI path (the diff's URLs are tests;
  craft-update links only into the desktop app and ui-egui); SECURITY.md
  unchanged. Card: file.exportBatch, the GREP and table-id notes, the
  page-index refusals, the 4 GiB whole-file bound, and the date.

- EffectCraft v0.24.1 (`582344d`; 453 commits over tags
  v0.21.1..v0.22.0..v0.23.0..v0.23.1..v0.24.0..v0.24.1): launch unchanged. The
  `mcp` arm of `apps/effectcraft-cli/src/main.rs` and
  `crates/automation/src/{lib,server,backend,bridge}.rs` are identical to
  v0.21.1 (repeatable `--automation-read-root` / `--automation-write-root`,
  `--autosave`, `--bridge PORT`), so the catalog launch keeps its meaning; the
  CLI only gains `replay SCRIPT.jsonl [--keep-going]` (#1224) and render
  `--exr-compression` / `--exr-depth` (#2915). New environment variables
  (`EFFECTCRAFT_GPU_INFLIGHT`, `EFFECTCRAFT_RQ_RENDERER`,
  `EFFECTCRAFT_HELPER_PATH`; `EFFECTCRAFT_HELPERS` is read by the desktop app
  only) do not touch the launch. Tools: `crates/automation/src/tools.rs` and
  `docs/mcp.md` are unchanged and the probe lists the same 27 headless tools
  (36 defined, nine bridge-only): none added, removed or renamed, no required
  parameter changed. Smoke tool `doc_inspect` exists, empty closed schema,
  readOnlyHint true; the probe call succeeded. Packaging: release v0.24.1
  lists `SHA256SUMS.txt`, `effectcraft-cli-0.24.1-macos-universal.zip`,
  `effectcraft-0.24.1-linux-x86_64.tar.gz` and
  `effectcraft-0.24.1-windows-x64-portable.zip` (sizes and digests match
  config/releases.json); `release.yml` only adds a nightly dry run and a
  credits job, the Flatpak manifests add `--talk-name=org.freedesktop.Flatpak`
  for the updater; the archive layout is built in craft-common-actions and the
  archives were not opened. Confinement (`crates/automation/src/confine.rs`):
  refused while confined are now `effect.plugins.install` (#2749), external
  effect helpers `effect.helpers.scan` / `load` (native child processes, #889)
  and the Plug-in Library `library.*` (downloads code, #2524), all v0.22.0;
  the headless session (`crates/host/src/lib.rs`) now wires helper hooks and a
  `Plug-ins` folder, but only the desktop app loads installed plug-ins or
  starts helpers by itself. `file.exportAep` (#2594), `journal.export` and
  `help.exportRepro` follow the write roots, the last needs an explicit path
  (#1224). v0.24.1 (#2930) refuses a confined batch step whose `params` is a
  `$N` reference and a render whose output folder or existing numbered folders
  (at most 4096 checked) hold a symlink leading outside the write roots; a
  refused footage read keeps that render out of the disk cache (#3191). Other:
  text layer names follow their text (#3248), descriptive effect and renderer
  labels with ids and old names kept (#3327), sequence gaps hold the previous
  frame (#3137), `file.import` takes `.aep` (#3392), many parser and effect
  bounds in v0.24.1; the only new network code (Plug-in Library) is refused
  while confined, and crash repros need a settings store the headless session
  lacks. Card: restricted-mode list extended (plug-ins, library, helpers),
  text-name and label note, v0.24.1 symlink and batch-reference refusals,
  repro path, `.aep` export and import, sequence gap, date.

- FigCraft v0.18.1 (`4acc293`; 728 commits over tags
  v0.15.1..v0.16.0..v0.17.0..v0.18.0..v0.18.1): launch unchanged. In
  `apps/figcraft-cli/` only `src/files.rs` (control characters in `info` and
  `run` output escaped, PRs 1952/2061) and a doc comment in `src/args.rs`
  changed, and `main.rs` is untouched; `McpArgs` still takes repeatable
  `--automation-read-root`/`--automation-write-root`, `--attach` conflicting
  with them and `--timeout` requiring `--attach`, so the catalog launch is
  accepted with the same meaning. No new `mcp` flag; the new
  FIGCRAFT_EMBED_SCRIPTS and FIGCRAFT_WEB_FONTS are web-build inputs of
  `crates/text/build.rs`. `crates/engine/src/automation/file_access.rs` only
  adds a check on the opened handle in `read_capped` (a path swapped for a
  device or a larger file is refused, PR 1930) and a `link_metadata` helper;
  `network_refused` still guards every live-session start, so the new
  view-only local share (`collab.share {via: "local", access: "view"}`, PR
  2052) and `collab.reconnect` are refused under the roots like the other
  collab commands. Tools: `crates/mcp/src/tools.rs` keeps the same 19 (as
  today's probe of the pinned binary lists them), none added, removed or
  renamed, no required parameter changed; `export` gains optional
  `colorProfile` (sameAsFile, srgb or displayP3 for png/jpg/webp, PR 1759) and
  `quality` (jpg 1-100, default 90, PR 2006); `server.rs` only rewords the
  instructions. Smoke tool `inspect_document` exists, requires nothing and is
  readOnlyHint true; the probe's call returned no error. Assets at v0.18.1:
  `SHA256SUMS.txt`, `figcraft-cli-0.18.1-macos-universal.zip`,
  `figcraft-0.18.1-linux-x86_64.tar.gz` and
  `figcraft-0.18.1-windows-x64-portable.zip` present with the sizes and
  digests in config/releases.json; packaging diffs only add the Flatpak
  updater talk-name, a Caddy config for figcraft-server, a web README and a 25
  MiB wasm gate, and release.yml a nightly dry run and a contributors job, so
  the CLI archive layout is unchanged (contents not opened;
  `packaging/linux/AppRun` still runs `cli <args>`). Behaviour: `batch`
  references may copy at most about 8 MiB of earlier results into one step (PR
  2257); docs/mcp.md adds paragraph settings in text styles, board mind maps
  (`board.mindMap`, `board.mindMapAdd`, PR 2228), region fills in vector
  editing, `proto.settings` refusing an unknown device and answering its
  settings (PR 2049) and renames Dev Mode to Developer Mode (PR 2135; command
  ids kept). Plugin hardening (text.preview held to the command's permissions
  PR 1959, directory installs only with the shown permissions PR 1946, plugins
  kept out of branches and versions PR 1920, linked files refused on plugin
  publish PRs 1939/2066) and document URLs with shell syntax refused (PR
  1936). No SECURITY.md; no network use reachable with roots added. Card:
  added the export `colorProfile`/`quality` options to the colour-profile note
  and the batch reference bound; date set to 2026-11-13.

- FilmCraft v0.20.1 (`cedf0c9`; 345 commits over tags
  v0.17.1..v0.18.0..v0.19.0..v0.20.0..v0.20.1): launch unchanged. Every tag
  resolves to its pin; v0.17.1 and v0.18.0 are release-branch commits that are
  not ancestors of v0.20.1, so the 345 are counted from the v0.17.0 merge
  base, several v0.18.0 notes (#4115, #4018, #4116) were already in the
  v0.17.1 tree, and the review reads tree diffs.
  `apps/filmcraft-cli/src/args.rs`, `project_lock.rs` and `cli_mcp` in main.rs
  have no diff: bare `filmcraft-cli mcp` still takes only --bridge, --project,
  --demo and --data-dir and refuses any other option (--automation-read-root
  included); no root or confinement flag, os_only stands. main.rs only adds
  mp3 to `export` and GPU caps; probe.rs reads regular files only (#4243). The
  one new variable, FILMCRAFT_GRAPHICS_RELAUNCHED, belongs to the desktop
  app's graphics start (#4617). Tools: `crates/automation` (server.rs,
  bridge.rs, long_job.rs), `docs/agents.md` and SECURITY.md have no diff, and
  today's probe returns the same 17 tools as on Nov 5. Engine registry ids
  (`crates/engine/src`, 573 to 575): adds lumetri.exportCube (#4309, #4541)
  and presets.scan (#2719); none removed or renamed (the Color Grading rename
  #1880 keeps `lumetri` ids, `docs/feature-naming.md`); new optional
  parameters: file.exportMedia `mp3` (#993) and `h264Profile:
  high10`/`h264IntraOnly` (#1580), speed `maintainPitch` (#1684), sequence
  `videoDisplay`, `bin` on file.new* items. Smoke tool doc_inspect unchanged:
  no parameter, readOnlyHint true, today's probe call passed. Packaging: every
  release lists SHA256SUMS.txt, `filmcraft-cli-0.20.1-macos-universal.zip`,
  `filmcraft-0.20.1-linux-x86_64.tar.gz` and
  `filmcraft-0.20.1-windows-x64-portable.zip`; the Linux, macOS, Windows and
  FreeBSD package scripts change only the cargo build line, adding `--features
  filmcraft/neural-voices` (#4632) to the run that also builds filmcraft-cli,
  which by Cargo feature unification gives the CLI's engine `neural-voices`
  and `speech-download` (tts.downloadVoices, transcript.downloadModel); a
  string search of the installed pinned macOS binary (not run) finds both
  command ids. Flatpak gains `--talk-name=org.freedesktop.Flatpak` for the
  updater (#4678); release.yml adds a credits job and a nightly dry run; Ogg
  and audio codecs now come from craft-libs `craft-media` (#4676); archives
  not opened. Behaviour: narration, voice-over and pasted-image fallbacks use
  a private 0700 temp folder instead of temp/FilmCraft (#4264); media, engine
  and export read only regular files (#4243); Project Manager walks no longer
  follow folder links (#4240); Render Audio previews stream to disk (#4233);
  file.import loads `.prfpset`/`.json` effect presets (in memory in the CLI,
  which sets no preset folder). No MCP-side network use besides the two
  download commands. Card: added mp3/High 10 export, lumetri.exportCube, the
  narration/voice-over/pasted-image folder and the natural-voice and Whisper
  download note (confirmed in the binary); date 2026-11-13.

- GridCraft v0.19.1 (`476448d`; 414 commits over tags
  v0.16.1..v0.17.0..v0.18.0..v0.19.0..v0.19.1): launch unchanged. `mcp` in
  `apps/gridcraft-cli/src/main.rs` still parses only `--connect`, `--in` and
  `--sample` with no extra arguments, so `gridcraft-cli mcp` runs headless
  over a blank workbook and the catalog's `os_only` stands. New in v0.19.0 (PR
  #3476; `crates/sandbox`, `apps/gridcraft-cli/src/sandbox_check.rs`,
  `docs/sandbox.md`): a `sandbox-check` subcommand and
  `gridcraft_sandbox::handle_args`, which runs before the parser but acts only
  on a first argument `--sandbox-launch`, `--sandbox-confined`,
  `--sandbox-probe-child` or `--sandbox-report`; it confines helper processes
  (Landlock and seccomp, `sandbox-exec`), never the MCP server, and only
  `sandbox-check` starts it yet. No root flag and no new runtime environment
  variable (`GRIDCRAFT_ADJUST_CORPUS` is a test oracle's). Tools:
  `crates/mcp/src/tools.rs` and `docs/mcp.md` have no diff and the 22 names
  match the probe's `tools/list`: none added, removed or renamed, required
  parameters unchanged. `crates/mcp/src/server.rs` keeps at most 16 MB of one
  stdio message (#2164, PR #2326, v0.19.0). Smoke tool `inspect_workbook`
  exists, has no required parameter (optional `window`, `doc`) and maps to the
  query command `document.inspect` (`readOnlyHint` true); the probe call
  passed. Packaging: `gh release view` lists `SHA256SUMS.txt`,
  `gridcraft-cli-0.19.1-macos-universal.zip`,
  `gridcraft-0.19.1-linux-x86_64.tar.gz` and
  `gridcraft-0.19.1-windows-x64-portable.zip` at the pinned sizes; v0.18.0
  drops the Windows x86 builds; `packaging/macos/package.sh` and
  `.github/workflows/release.yml` are unchanged (the CLI stays in its own zip)
  and packaging diffs only add the Flatpak update permission (PR #3804) and
  `packaging/web/README.md`; archive contents were not opened. Behaviour:
  v0.17.0 adds form controls (PR #481; `crates/engine/src/cmd/controls.rs`,
  `docs/macros.md`): `control.press` runs a button's macro or command under
  the macro policy and needs `approve: true` for a workbook from a file or a
  file command, and `macro.run`/`macro.check` take `output`; Set precision as
  displayed is applied in calculation (PR #1366; turning it on rounds every
  constant). v0.19.0 opens legacy XLSX and XLS formulas with Excel's implicit
  `@` (PRs #417, #1367), refuses a FIFO before opening and keeps a replaced
  file's group on save (PR #3313). Python cells still run no code; macro
  approval and `automate.runScript` trust are unchanged; no new network use
  (the only socket code is the sandbox probe's). Card: 16 MB message cap,
  sandbox note, form buttons and `output`, implicit `@`, precision as
  displayed; date moved.

- LightCraft v0.21.1 (`361e3bc`; 361 commits over tags
  v0.18.1..v0.19.0..v0.20.0..v0.21.0..v0.21.1): launch unchanged. Every tag
  resolves to its pin; v0.19.0 is not an ancestor of v0.20.0 (release branch
  rebuilt from main), so the count is commits reachable from v0.21.1 but not
  v0.18.1 and the review reads tree diffs. The `mcp` parser in
  `apps/lightcraft-cli/src/main.rs` has no diff (`--connect`, `--headless`,
  `--demo`, `--compact`, `--library`, FILES; no root or confinement flag), so
  `lightcraft-cli mcp --compact` keeps its meaning; the one CLI change is a
  new `bench-cull` subcommand (`bench_cull.rs`; timing libraries in a new temp
  folder, not reachable from mcp). New variables: LIGHTCRAFT_GPU_WINDOW
  (desktop loupe) and the test-only LIGHTCRAFT_DCP_DUMP. Tools:
  `crates/mcp/src` (tools.rs, headless.rs, server.rs) and `docs/mcp.md` have
  no diff (only an e2e test for import recipes), and today's probe lists the
  same 17 compact tools; the engine's cmd! registry (`crates/engine/src`, 382
  to 391 ids) adds lensBlur.brushReset/brushStroke/findSubject (#2661),
  prefs.backgroundPrep/setBackgroundPrep, preset.saveRecipe (#2940),
  profiles.camera and profile.deleteCamera (#1063) and app.hotPixelLimit
  (#1350), removes or renames none; compact mode reaches them only through
  command_run. Smoke tool `doc_inspect` (library.state plus catalog.stats)
  takes no parameter, is read-only, and today's probe call passed. Packaging:
  every release lists SHA256SUMS.txt,
  `lightcraft-cli-0.21.1-macos-universal.zip`,
  `lightcraft-0.21.1-linux-x86_64.tar.gz` and
  `lightcraft-0.21.1-windows-x64-portable.zip` (windows-x86 assets end after
  v0.19.0); packaging diffs add only Flatpak
  `--talk-name=org.freedesktop.Flatpak` for the updater (#4151), and
  release.yml scopes write permissions to the release job (#4048) and adds a
  credits job and a nightly dry run; archive contents not unpacked.
  SECURITY.md unchanged. Behaviour: library.import takes a batch-edit `recipe`
  (#2940); export `subfolder` cannot leave the destination (#2600);
  metadata.downloadPlaceNames refuses `dataset`/`base` and writes atomically
  into the settings folder (#2659); a built-in BM3D denoiser runs with no
  model or download (#2982); Lightroom backup `.zip` import unpacks into a
  private Interop/ or temp folder (#2599) and unnestable collections join the
  nearest set (#3145); mask.exportEffects refuses originals and sidecars, and
  a write path with an unresolvable `..` is refused (#4125); user-named files
  are read as regular files under a byte cap, media 8 GiB (#3703); an Object
  selection takes at most 64 clicks (#3717); rendering process V2 to V8,
  Remove Hot Pixels on new raws, 8-bit ordered dither (#3509); the lens
  database folder takes an OS lock and downloads only on request (#3073; the
  headless session never sets lens_auto_download). No new MCP-side network
  use; craft-update stays desktop-only. Card: added the import recipe,
  subfolder, unresolvable-path and mask.exportEffects refusals, the Lightroom
  backup zip, the network download commands (place names, lens database,
  acknowledged model downloads), the built-in denoiser, the 64-click and
  regular-file limits and the process V8/dither note; date 2026-11-13.

- MaterialCraft v0.4.1 (`65f7bfd`; 335 commits over tags
  v0.1.2..v0.2.0..v0.3.0..v0.4.0..v0.4.1): launch `materialcraft-cli mcp` with
  `--read-root`/`--write-root` is accepted with unchanged meaning.
  `apps/materialcraft-cli/src/main.rs` only adds
  `--automation-read-root`/`--automation-write-root` to `mcp` and `serve` as
  aliases stored under the short names, the last root winning (#61, v0.2.0),
  so the "refuses the --automation-* spelling" comments in
  `storytold_tools/catalog.py` and `tests/test_catalog.py` are stale; no flag
  removed, and the only new environment variable is `MATERIALCRAFT_SBS_DIR`
  (below). `crates/automation/src/workspace.rs` keeps the cap-std roots and
  path rules; the 256 MiB read cap is gone (54ab0fc in #175, v0.3.0),
  `file.newAtomicSample` joins the allowed `file.*` commands, and package
  resources are written create-new with a collision check (`write_resource`).
  Tools (`crates/automation/src/server/material_craft_mcp.rs`, formerly
  `server.rs`): `material_export` added (#45, v0.2.0), none removed or
  renamed, no required parameter changed; graph_new templates are now empty,
  pbr and atomics, and outputs_export gains `size`, `outputs` and
  `colorSpaces` (TIFF export dropped). Smoke tool `session_inspect` exists,
  takes no parameter and only cooks the in-memory session. Packaging: the
  release lists `SHA256SUMS.txt`, `materialcraft-0.4.1-linux-x86_64.tar.gz`,
  `materialcraft-cli-0.4.1-macos-universal.zip` and
  `materialcraft-0.4.1-windows-x64-portable.zip` at the sizes in
  `config/releases.json`; packaging diffs are `[[` tests (#193), HTTPS-only
  appimagetool (#188) and Flatpak network for the app's updater (#205, #208);
  archive contents were not opened. Behaviour: the primitive rewrite (d318484,
  #125, v0.2.0) removed the Rust noise, pattern and filter library and moved
  `.mcmat` to manifest version 2 with `source.sbs`; `.mcraft` came back in
  #175 as a ZIP holding `package.sbs` and `resources/`, so a 0.1.x `.mcraft`
  no longer opens, and `.sbs` saves write an adjacent `resources/` folder.
  package_open keeps up to 64 packages open and, since graph instancing
  (570bc52 in #156, v0.3.0), reads every SBS dependency a package instances
  with plain `std::fs::read`, absolute or resolved against the working
  directory, outside the read root (`crates/engine/src/linked_files.rs`,
  `document_path.rs`); `sbs://` library reads take a new
  `MATERIALCRAFT_SBS_DIR` or `assets/sbs` beside the binary
  (`crates/formats/src/sbs/library.rs`). Headless 3D renders displace by the
  height output without hq (#128). The update checker (#174, #202, #203) is
  desktop UI only; the CLI and automation crates gained no network code. No
  `SECURITY.md`. Card: corrected the alias, read-cap, template and `.mcmat`
  statements and the library description, added material_export, the package
  formats, multi-package open, the unconfined dependency reads, the `.mcmat`
  version mismatch with TextureCraft and the date; the known-gaps link now
  points at `docs/atomic-workflow.md`.

- PdfCraft v0.21.1 (`b503b2e`; 2188 commits over tags
  v0.18.2..v0.19.0..v0.20.0..v0.21.0..v0.21.1; v0.18.2 and v0.19.0 sit on
  release-branch commits off main, from v0.20.0 on the tags are on main):
  launch unchanged. `apps/pdfcraft-cli/src` (`main.rs`, `automation_args.rs`,
  `options.rs`, `run.rs`), `crates/automation/src/mcp.rs`, `docs/mcp.md` and
  `SECURITY.md` have no diff since v0.18.2, so the catalog `mcp
  --automation-read-root {work} --automation-write-root {outputs} --root
  {work} --compact` is accepted with the same meaning; no new flag or default.
  Confinement is stricter, not different: since 0.20.0 a path is followed one
  name at a time and refused alike before anything outside the root or its
  parent folders is looked up, with canonical components compared exactly
  (`file_access.rs`, `paths.rs`; #6455, #4569), and a pathless doc_save
  re-resolves its remembered path through `--root` (#1879). New environment
  variables are optional program locations, not launch settings:
  `PDFCRAFT_SOFFICE` and `PDFCRAFT_TESSERACT`. Tools: 189 to 208 in
  `crates/automation/src/tools.rs`, nineteen added (0.19.0: `ocr_words`,
  `ocr_review_apply`, `ocr_dictionary`, `page_enhance_scan`, `comments_copy`,
  `comments_paste`; 0.20.0: `object_copy`, `object_paste`, `text_prepare`,
  `doc_fix_hairlines`, `accessibility_layout_table_to_blocks`; 0.21.0:
  `text_replace`, `js_event`, `form_focus`, `attachment_edit`,
  `comment_popup`, `doc_convert_colours`, `doc_printer_marks`,
  `printer_papers`; #977, #3484, #6639, #2467, #6969, #1906, #1918, #1998),
  none removed or renamed; one required parameter relaxed (`object_move` no
  longer requires `objects`, `all` instead), others gained optional values
  only (`text_extract` `format`, `text_find` `stop_at_limit`, `redact_mark`
  `regex`/`validate` #1977, `ocr_recognize` `engine`/`output_mode`/`out`,
  `doc_optimize` `target_bytes`, `sign_document` `run_form_scripts`). The
  compact core list (`COMPACT_CORE_TOOLS`) is unchanged; today's probe of the
  pinned binary lists the card's fifteen core tools plus tool_search and
  tool_call, their required parameters and read-only/destructive hints
  matching `tools.rs` and their descriptions the source (doc_open open
  parameters #5049, Office in doc_combine). Smoke tool `doc_inspect` still
  exists, `doc` optional, no required parameter, read-only (`.ro()`); the
  probe call returned `{"documents": []}` without error. Packaging: the
  v0.21.1 release lists `SHA256SUMS.txt`,
  `pdfcraft-cli-0.21.1-macos-universal.zip`,
  `pdfcraft-cli-0.21.1-linux-x86_64.tar.gz` and
  `pdfcraft-0.21.1-windows-x64-portable.zip` with the pinned sizes; the
  Windows x86 MSI and portable ZIP are gone since 0.20.0, `pdfcraft.wxs` still
  installs `pdfcraft-cli.exe`, and `release.yml` only adds a nightly dry run
  and a contributors job, so no CLI move; archive contents were not
  downloaded. Behaviour: Office inputs to doc_combine, doc_create_multiple and
  doc_batch convert start an installed LibreOffice in a private temporary
  folder with macros off, 120 s and 512 MB (`crates/create/src/office.rs`,
  #3059, 0.21.0); OCR engine tesseract/auto and ocr_status start an installed
  Tesseract with a minimal environment (`crates/ocr/src/tesseract.rs`, #977,
  0.19.0); since 0.21.0 doc_open runs document-level and /OpenAction
  JavaScript and doc_save/doc_print their Will Save/Will Print actions,
  JavaScript being on by default (`crates/engine/src/js.rs`, #6969);
  ocr_dictionary and the editable OCR `out` resolve through the roots
  (`a11y/ocr.rs`); redact_apply drops repeating metadata and reports
  still_holding. No new network code in the MCP path (only the `ui` control
  client's 127.0.0.1 connection, unchanged). Card: tool count 208 with the
  0.19.0–0.21.0 additions in place of the 0.18.2 list, the OCR file roots and
  editable out, the 0.20.0 path walk, the unasked document scripts and
  js_enabled, LibreOffice and Tesseract outside the roots, the redaction
  metadata note, older version markers trimmed, recheck date.

- PhotoCraft v0.23.1 (`45066c4`; 3961 commits over tags
  v0.20.2..v0.21.0..v0.22.0..v0.23.0..v0.23.1): launch unchanged. The tag
  resolves to the pinned `45066c48292e`; v0.20.2 and v0.21.0 sit on a
  superseded release line (not ancestors of v0.22.0), so the count is
  `rev-list v0.20.2..v0.23.1`. Parser: `apps/photocraft-cli/src/args.rs`
  flattens `GpuArgs` (`--gpu`/`--no-gpu`, new `src/gpu.rs`, #10912, 0.21.0)
  into `mcp` and checks `PHOTOCRAFT_GPU` (1 GPU, empty or 0 CPU, any other
  value exit 2; ignored with `--bridge`, which refuses the flags);
  `crates/automation/src/args.rs` makes `--automation-read-root` an ordered,
  repeatable list and refuses an empty root value at parse time (#3023,
  0.23.0). The write root stays single (a repeat is exit 2) and
  `PHOTOCRAFT_CONTROL_PORT` still switches to the bridge and refuses root
  flags, so the catalog launch (`mcp --automation-read-root {work}
  --automation-write-root {outputs}`) is accepted with the same meaning.
  Roots: `crates/automation/src/workspace.rs` tries read roots in order (only
  NotFound falls through) and gives an opened document an implicit save target
  only when its read root shares the write root's held capability
  (`read_with_save_path`), so with the catalog's distinct `{work}` and
  `{outputs}` a path-less `doc_save` after `doc_open` now refuses where 0.20.2
  wrote the same relative name below the write root; Windows UNC write roots
  finish renames and mkdirs through pinned handles (#10323);
  `shape.presets.importCsh` joins the ambient-path deny list;
  `authorize_engine_command` and `authorize_engine_step` are unchanged. Tools:
  the 26 `#[tool]` functions in `crates/automation/src/server.rs` are
  identical at both tags (the Nov 5 entry's 25 was a miscount) and match the
  probe's 26 names; none added, removed or renamed, no new required parameter.
  New optional parameters: `maximizeCompatibility` on `doc_save`, `doc_export`
  and `doc_export_layers` (#8064, 0.22.0) and `pdfSpotPlates` on
  `doc_save`/`doc_export` (0.23.0); waited `command_run` and `command_batch`
  steps run as jobs with MCP progress and request cancellation (#8132, #8134,
  0.21.0); a hard memory refusal may add `available`. Smoke tool
  `doc_inspect`: present, unchanged code, no required parameter,
  `readOnlyHint` true; today's call returned `document:null` without error.
  Packaging: the release lists `SHA256SUMS.txt`,
  `photocraft-cli-0.23.1-macos-universal.zip`,
  `photocraft-0.23.1-linux-x86_64.tar.gz` and
  `photocraft-0.23.1-windows-x64-portable.zip` at the pinned byte sizes;
  Windows x86 assets are gone since 0.22.0; builds still come from
  craft-common-actions `release.yml@main` (now also a nightly dry run); the
  source Flatpak builds and ships `photocraft-cli` (#7239) and the Linux
  packages install `docs/mcp.md`; `main.rs` and the malloc re-exec are
  unchanged and the AppImage `--cli` test only changes shell syntax.
  Per-archive layout was not unpacked. Behaviour: the bridge handshake becomes
  an HMAC challenge so the token never crosses the wire (`security.rs`, #9778,
  bridge only); engine bound and nested-session authorization fixes (#11181,
  #11188, #10969) and `save_bytes` never reading linked files (#11233) land in
  0.23.1. No new network use, scripts or plugins in the headless CLI/MCP path
  found (only the bridge's loopback TCP; the Flatpak
  `--talk-name=org.freedesktop.Flatpak` is the desktop updater). `SECURITY.md`
  unchanged; `docs/mcp.md` documents ordered roots and job progress but still
  says launch options cannot be repeated, which the parser now contradicts for
  read roots. Card: repeatable read root and `PHOTOCRAFT_GPU`/`--gpu` under
  launch, the 0.23 implicit-save rule, `maximizeCompatibility` and
  `pdfSpotPlates`, job progress and cancellation; trimmed 0.12 version
  markers; date set to 2026-11-13.

- SoundCraft v0.20.1 (`a52bbdc`; 155 commits over tags
  v0.17.1..v0.18.0..v0.19.0..v0.20.0..v0.20.1): launch unchanged.
  `apps/soundcraft-cli/src/mcp.rs` and `crates/automation/src/args.rs`
  (AutomationArgs, the root flags) are untouched, and
  `apps/soundcraft-cli/src/args.rs` only adds `commands --json [--compact]`
  (PR 1372) and takes its format help from craft-audio, so the catalog launch
  with `--automation-read-root`/`--automation-write-root` is accepted with the
  same meaning; no new flag or SOUNDCRAFT_ variable,
  `crates/engine/src/file_access.rs` and `docs/mcp.md` unchanged, no
  SECURITY.md. Tools: the same 17 in `crates/automation/src/mcp.rs` (as
  today's probe of the pinned binary lists them), none added, removed or
  renamed, no required parameter changed; `bounce_mix`'s `format` enum now
  comes from craft-audio's ENCODE_EXTENSIONS and gains `aifc`. Smoke tool
  `inspect_session` exists, `detail` optional, maps to the query command
  `session.inspect` (read-only); the probe's call returned no error. Assets at
  v0.20.1: `SHA256SUMS.txt`, `soundcraft-cli-0.20.1-macos-universal.zip`,
  `soundcraft-0.20.1-linux-x86_64.tar.gz` and
  `soundcraft-0.20.1-windows-x64-portable.zip` present with the sizes and
  digests in config/releases.json; packaging diffs only add the Flatpak
  updater talk-name and `[[` tests, and release.yml a nightly dry run and a
  contributors job, no layout change (archives not unpacked). Behaviour: PR
  1506 replaces `crates/audio-io` with craft-audio from craft-libs (rev
  `75895c0`, read there: Float32 still keeps finite samples above full scale,
  FLAC still refuses Float32) and makes .opus, .ac3, .eac3, .ec3, .mov, .mka
  and .mpa importable; sessions over 256 MiB are refused on open, save,
  autosave and template, and a duplicated session field is refused (#892, PR
  1370); an import needing more than 128-fold rate growth is refused (PR
  1327); `file.bounce_stems` refuses a format it cannot write instead of
  writing WAV (PR 1364); output files are created exclusively and `write_file`
  (MIDI, session text, score and preset exports) refuses hard-linked,
  read-only, non-regular and dangling-link destinations (#1359, PRs 1328,
  1360); `mix.record_arm` and `mix.input_monitor` no longer enter undo or mark
  the session changed (PR 782); menu labels such as Sibelius became MusicXML
  with ids kept (PR 1457). `bounce_mix` still replaces an existing file by
  renaming its part file over it. No new network use, scripts or macros found.
  Card: added the session cap, the rate-growth and stem-format refusals, the
  craft-audio formats and the export link refusals; date set to 2026-11-13.

- TextureCraft v0.6.1 (`34a1961`; 238 commits over tags
  v0.3.2..v0.4.0..v0.5.0..v0.6.0..v0.6.1): launch `texturecraft-cli mcp` with
  `--automation-read-root`/`--automation-write-root` is accepted with
  unchanged meaning: `apps/texturecraft-cli` and the tool definitions in
  `crates/automation/src/server.rs` are byte-identical to v0.3.2 (no flag,
  alias or environment variable added or removed; no tool added, removed or
  renamed; no required parameter changed; `docs/control-protocol.md` adds
  bake, camera and nested-path notes). `crates/automation/src/workspace.rs`
  keeps the cap-std roots and the 2 GiB read cap; `authorize_command` now also
  refuses a `path` or `dir` inside a `files` entry, for the new host-path
  command `textureSet.meshMap.import` (#328, v0.5.0). Smoke tool
  `session_inspect` exists, takes no parameter and is a read-only `&self`
  call. Packaging: the release lists `SHA256SUMS.txt`,
  `texturecraft-0.6.1-linux-x86_64.tar.gz`,
  `texturecraft-cli-0.6.1-macos-universal.zip` and
  `texturecraft-0.6.1-windows-x64-portable.zip` at the sizes in
  `config/releases.json`; packaging diffs are `[[` tests (#403), HTTPS-only
  appimagetool (#378) and Flatpak network for the updater (#426); archive
  contents were not opened. Behaviour: the MaterialCraft link
  (`crates/engine/src/link_cmds.rs`, `crates/formats/src/mcmat.rs`) is
  functionally unchanged and still runs `materialcraft-cli run
  <temp>/source.mcraft file.exportMaterial` from `MATERIALCRAFT_CLI`, beside
  the binary or PATH, but it reads `.mcmat` only up to version 1 and
  recognises `.mcraft` by `package.json`, while MaterialCraft v0.4.1 writes
  version 2 `.mcmat` and `package.sbs` `.mcraft` files and cannot read the old
  package a re-cook passes it: material_load of anything MaterialCraft v0.4.1
  writes and every `material.link.*` re-cook fail at the pinned pair
  (TextureCraft main at `386630e` still reads version 1). Bakes use a uniform
  UV tile atlas (747068d in #293, v0.4.0; older projects load their baked
  pixels unconverted), opening a project is bounded at 8 GiB decompressed by
  default (`crates/formats/src/project_file/project_open_limit.rs`), and the
  live bake preview and update checker (#270, #367) are app-only; the CLI and
  automation crates gained no network code. No `SECURITY.md`. Card: added the
  nested `files` refusal with the resource_import route for baked maps, the
  broken MaterialCraft link, the tile-atlas rebake note and the date.

- VectorCraft v0.24.1 (`f4922aa`; 3,613 commits over tags
  v0.21.1..v0.22.0..v0.23.0..v0.24.0..v0.24.1): launch unchanged. The tag
  resolves to `f4922aa7ac` ("Merge tested main for v0.24.1" on `release`); the
  v0.21.1 and v0.22.0 tag commits sit on an earlier release line that is not
  an ancestor of v0.24.1, so the review compares trees.
  `apps/vectorcraft-cli/src/main.rs` keeps `mcp [--connect | --headless]
  [--automation-read-root DIR]... [--automation-write-root DIR]...` (also
  `=DIR`), and the confined branch is still
  `Headless::with_document().with_automation_roots(..)` with no stores, so the
  catalog launch is accepted with the same meaning. New: `mcp
  --allow-plugin-grants` (#6285, 0.23.0) lets `plugin.install`'s `grant` and
  `allowHeavy` take effect and is refused with `--connect` and with either
  root flag; a root `--safe-mode` before the subcommand (#6185, 0.23.0) loads
  no plug-ins and refuses `--connect`; `run`/`convert` gain `--ppi`, `convert`
  `--legacy-name-encoding`. No new server environment variable; scripts read
  `JSINCLUDE` for include folders (outside the script's folder passed over)
  and `$.getenv` sees only LANG, LC_MESSAGES, LC_ALL and OS. Roots cover the
  same files: `crates/engine/src/file_access.rs` adds the Windows device names
  COM¹ to LPT³ (#5896, 0.22.0), compares a share prefix without case as a
  drive's, and adds `ScriptScope` for a script's own reads; `docs/mcp.md`
  "Confining file access" now leaves paths outside the read roots out of
  `file.recentFiles`, `ui_inspect` and the library listings. Tools: the
  `crates/mcp/src/tools/definitions.rs` diff adds, removes and renames none
  (33, matching today's probe of the pinned binary, server 0.24.1,
  `source_revision` f4922aa); no required parameter changed. `open_file` gains
  optional `importer` and `params` (importer plug-ins, #6264, 0.23.0);
  `export`'s raster `scale` defaults to the document's raster effects
  resolution, `options.ppi` winning (#3071, 0.22.0); angle descriptions say
  which way they turn (#6631). `command_list`/`list_commands` add desktop menu
  ids marked `ui: true` from `crates/mcp/src/ui_catalog.rs` (#6551, 0.24.0),
  which `headless.rs` refuses naming `--connect`, and `schema`/`inputSchema`
  that `brief` drops; new resource `vectorcraft://commands/reference` (#6399),
  prompts check-spelling, variables-bind and path-tools; `answer_dialog` sets
  and answers in one `ui.dialog.set`; a refusal while a script runs is error
  -32003. Smoke tool: `doc_inspect` is still defined (`definitions.rs`,
  `dispatch.rs`), readOnlyHint, only optional depth, childLimit, ids, kind,
  limit and offset, passed to the query command `document.inspect`
  (`crates/engine/src/cmd/edit.rs`); today's call returned no error.
  Packaging: release v0.24.1 (published 2026-11-12, target f4922aa) lists
  `SHA256SUMS.txt`, `vectorcraft-cli-0.24.1-macos-universal.zip`,
  `vectorcraft-0.24.1-linux-x86_64.tar.gz` and
  `vectorcraft-0.24.1-windows-x64-portable.zip` at the byte counts in
  config/releases.json; `packaging/*/package.sh` and `package.ps1` are
  unchanged, the Flatpak manifests add `--talk-name=org.freedesktop.Flatpak`
  for the updater (#6649), and the Windows x86 MSI and portable ZIP are gone
  from v0.23.0. Behaviour: new `crates/js` (an ES5.1 interpreter with fuel and
  heap limits) behind `script.run` (#6411, 0.24.0), `#include`/`$.evalFile`
  (#6536), File/Folder reads (#6615, 0.24.1) and named engines
  `script.engines`/`script.engine.drop` (#6663, 0.24.1): one transaction that
  puts the documents back on an error, a limit or `script.stop` while files
  its commands wrote stay written, its own reads in the script's folder inside
  the read roots, no file write, `File.execute` false, no network or process
  code in `crates/js` or `crates/engine/src/script`, and `plugin.*`,
  `prefs.*`, other `script.*` and `edit.clearHistory` refused inside a run.
  Plug-ins (`docs/plugins.md`, `crates/engine/src/cmd/plugin.rs`) stay
  WebAssembly without WASI, files or network; API level 2 adds host imports
  and command calls (#6462) whose allowlist refuses file commands; a request's
  `grant` and `allowHeavy` are refused without the flag (#6285), and a
  confined server has no plug-in store, so a heavy filter or a module that
  lists permissions does not install there. SVG filters (resvg) resolve only
  `data:` images; new HEIC/HEIF and JPEG XL readers, 3D asset export (OBJ,
  glTF, USD) through the write root, `document.compare` (0.23.0). Color
  Settings (#6335) and the custom dictionary (#4936) persist only in an
  unconfined headless session. No new unconfined file access, no network crate
  in the CLI (`craft-web-api` is only in `apps/vectorcraft-web`), no
  SECURITY.md at either tag; release notes list feature and fix PRs only.
  Card: the allowHeavy advice replaced by the 0.23.0 approval rule (a heavy or
  permission-listing plug-in does not install in this launch) and
  `--allow-plugin-grants` added to the flags never to add; `script.run` and
  its limits, the `ui: true` catalogue ids and schemas, the raster resolution
  default, `open_file` importer and HEIC/JPEG XL, `document.compare`, the
  script cancel, Color Settings and dictionary words, and the PDF 1.4 password
  note added; recheck date moved to 2026-11-13.

- WordCraft v0.18.1 (`079f478`; 627 commits over tags
  v0.15.2..v0.16.0..v0.17.0..v0.18.0..v0.18.1): launch accepted unchanged.
  `apps/wordcraft-cli/src/automation_args.rs` and
  `crates/engine/src/file_access.rs` have no diff and the `mcp` arm of
  `main.rs` (with `MCP_OPTIONS`) is untouched, so `mcp --automation-read-root
  {work} --automation-write-root {outputs}` keeps its meaning (each flag once,
  `--connect` conflict, roots in force for the whole process); no new root
  flag. The `main.rs` changes lie outside `mcp`: `convert`/`render --strict`
  (exit 3, report on stderr; #6039), `--update-fields` skipped with a warning
  on a protected document (#5849), `--format` value checks (#5709),
  non-Unicode input paths after options (#5611) and escaped engine error text.
  No new launch environment variable for `mcp`; the engine now also reads
  `SPEECHD_ADDRESS` (Read Aloud on Linux, below), and `WORDCRAFT_TEST_PRINT_*`
  are desktop-only. Tools: `crates/mcp/src/tools.rs` adds `insert_table`
  (0.17.0, #2595 for #2242; required `values`, optional `header`, `style`,
  `doc`; it runs `insert.spreadsheet`, which gained `values`/`header`/`style`
  with a 1000-row by 63-column cap in `cmd/tools/actions.rs`); none removed or
  renamed, no other required parameter changed, and the probe's 18 tools
  match. Smoke tool `inspect_document` unchanged: optional `doc` only,
  readOnly hint, `document.inspect`; the probe call passed. MCP: `server.rs`
  answers a non-UTF-8 request line with -32700 and reads on, and the
  `--connect` bridge (`backend.rs`) never replays a mutation, or an image
  export to a path, whose outcome is unknown (#2596; docs/mcp.md "Delivery
  failures"); the 1 MiB line cap is unchanged. Engine commands added:
  `file.strictReport` and `strict` on `file.save`, `file.saveAs`,
  `file.exportPdf`, `file.exportPng` (0.18.0, #6039), nine `para.*` Paragraph
  Tools (#5116), `text.deleteSentenceBack` (#5094), `view.paperColor` (#5115),
  `view.arrangeAll`/`sideBySide`/`syncScroll` (#331; disabled without the
  app), `select.member`; none removed. `file.newFromTemplate` now reads
  through `file.open`'s path and takes `data`, `password`, `replaceBlank`
  (#5698). Packaging: `gh release view v0.18.1` lists SHA256SUMS.txt,
  wordcraft-cli-0.18.1-macos-universal.zip,
  wordcraft-0.18.1-linux-x86_64.tar.gz and
  wordcraft-0.18.1-windows-x64-portable.zip with the pinned sizes and digests;
  `packaging/macos/package.sh` has no diff (the `.app` still holds only the
  desktop app), `nfpm.yaml` still installs `/usr/bin/wordcraft-cli` (RPM
  requirements by soname, #5369; espeak-ng or speech-dispatcher recommended);
  Flatpak gains `--talk-name=org.freedesktop.Flatpak` for the updater (#6339),
  release.yml a nightly dry run (#6367) and a credits job. Behaviour: the
  language-pack write-root check the Nov 5 bullet took from the docs is now
  read in code (`crates/engine/src/packs.rs` calls `file_access::check_write`
  before install and remove; no pack code changed). Read Aloud on Linux falls
  back to Speech Dispatcher over its Unix or TCP socket and may start
  `speech-dispatcher --spawn` (#5712, `crates/engine/src/speech/ssip.rs`); the
  headless session has the same `ReadAloud`. craft-update (#6038) links only
  into the desktop app and ui-egui, not wordcraft-cli; SECURITY.md unchanged.
  Also: ODT full open, edit and save (#5559), RTF notes and comments (#1056),
  import-limit and link-scheme hardening (#3862). Card: insert_table and its
  `doc`, strict PDF/PNG exports and file.strictReport, the -32700 parse error,
  the Read Aloud note, and the date.

## Release-tag recheck of the five apps moved by pull request #22 — 2026-11-27

Pull request #22 (release 1.6.6, run 45995979940) moved DeckCraft 0.18.1 → 0.19.1,
DesignCraft 0.20.1 → 0.21.1, EffectCraft 0.24.1 → 0.25.1, PdfCraft 0.21.1 → 0.22.0 and
WordCraft 0.18.1 → 0.19.1; those releases are still each app's latest on 2026-11-27,
and the other ten pins did not move. Each repository is reviewed from the 2026-11-12
pin rechecked in the section above to the new one, by `git log`, `git diff`, `git
show` and `gh release view` on blob-less clones; nothing from upstream was built or run
and no asset was downloaded, so archive layouts rest on the packaging scripts and
release asset lists. Five reviewers covered one app each. None of the five tagged its
x.y.0 release, so each card dates the changes to the first published tag (or to "x.y"
where the split is unknown). Runtime evidence is the run's own `verify` jobs: the
strict `setup --all` on Linux, Windows and macOS runners passed, and each new pin was
`discovery_and_call_passed` with the tool count read in source (DeckCraft 25,
DesignCraft 26, EffectCraft 27 headless, PdfCraft its 17 compact core tools, WordCraft
18). The pinned binaries were not installed on the developer Mac.

Every catalog launch is still accepted with unchanged meaning, every smoke tool still
exists with no required parameter and read-only, and no tool was removed or renamed;
PdfCraft added eight tools (216 in all), the others only optional parameters. No
`config/apps.json` change is needed. Each release carries its three pinned archives and
`SHA256SUMS.txt` at the pinned sizes. Four of the five moved their stdio framing to the
shared craft-libs `craft-mcp-server`/`craft-jsonrpc` crates, read here only for
framing, versions and envelopes. Findings that change how an agent works:

- WordCraft 0.19 and DesignCraft 0.21.1 check `tools/call` arguments against the input
  schema: an unknown, mistyped or missing required argument is an `isError` result
  (WordCraft used to ignore unknown ones). Nested `execute` params are not checked.
- DesignCraft 0.21.1 links placed images instead of embedding them, and a document with
  a link saves as a format 0.20.x cannot open; a self-contained copy needs
  `file.saveACopy {embedLinks: true}`, `file.package` or `file.place {embed: true}`.
  The cross-app handoff guide now says so. Its request lines are capped at 4 MiB.
- PdfCraft 0.22.0: an unasked document-level, /OpenAction, Will Save or Will Print script
  may add or show up to 100 template pages and switch layers; JavaScript is still on by
  default. `doc_rename` works only inside the write root, and colour profiles come only
  from the read root. PDF parsing and rendering now come from craft-libs' `craft-pdf`
  (not reviewed), so the November 13 acceptance notes stay tied to 0.21.1.
- EffectCraft 0.25 confines Watch Folder, Edit Original and script file dialogs, renders
  contact sheets through `times`, and makes channel-picking parameters static.
- DeckCraft 0.19.1 imports `.ppt`/`.pot`/`.pps` (lossy, no save path), reports
  `importWarnings`, and `arrange.align` needs an explicit `edge`.

- DeckCraft v0.19.1 (`4a980c3`; 225 commits over tags v0.18.1..v0.19.1; the
  v0.19.0 release commit, PR #2134, was never tagged or released): launch
  unchanged. `apps/deckcraft-cli/src/automation_args.rs` and `help.rs` have no
  diff, so `mcp --automation-read-root {work} --automation-write-root
  {outputs}` keeps its meaning (repeatable roots, `--connect` conflict, a
  missing root stops the server). `main.rs` only refuses the desktop Nightly
  launcher flags `--launch-profile` and `--profile-root` (exit 2, anywhere
  before `--`) and has `convert` print `importWarnings`; no new runtime flag
  or environment variable (`DECKCRAFT_BUILD_CHANNEL` and `DECKCRAFT_VERSION`
  are build-time and desktop-only). `docs/mcp.md` changes one sentence (the
  Windows root comparison below); the repository still has no SECURITY.md.
  Tools (`crates/mcp/src/tools.rs`): no diff, still 25, none added, removed
  or renamed, no required parameter changed; the `open_presentation`
  description still names only .deckcraft and .pptx. PR #2261 moves stdio
  framing and the protocol constants to craft-mcp-server (craft-libs
  `bc186ca`) with the same limits (16 MiB per frame, protocol 2025-06-18 with
  2025-03-26 and 2024-11-05, the 1000-item and 64 MiB batch limits); only the
  oversize error text is now "request too large". Smoke tool `list_commands`
  exists, only optional `filter`, readOnlyHint true. Packaging: release
  v0.19.1 lists the same 50 asset names as v0.18.1, among them
  `SHA256SUMS.txt`, `deckcraft-cli-0.19.1-macos-universal.zip`,
  `deckcraft-0.19.1-linux-x86_64.tar.gz` and
  `deckcraft-0.19.1-windows-x64-portable.zip` (sizes and API digests match
  config/releases.json); packaging diffs add the separate DeckCraft Nightly
  channel (nightly scripts and workflows, co-installable `deckcraft-nightly`
  Linux packages, `-Nightly` in `package.ps1`, required signing in
  `sign.ps1`) and .ppt/.pot/.pps file associations, while the stable layout
  and `packaging/macos/package.sh` are unchanged; the archives were not
  opened. Confinement (`crates/engine/src/file_access.rs`, PR #1915): Windows
  root checks no longer lower-case names but compare them exactly after
  existing folders resolve to their real case, so a differently cased new
  folder inside a case-sensitive folder is outside the root, and they refuse
  COM¹ to LPT³ and device names before a colon. `io.rs` is unchanged; the new
  `crates/ppt` reader parses the bytes `file.open` already read under the
  read root, and the Serbian Cyrillic/Latin dictionary choice (#1619) only
  changes which file the existing unchecked dictionary scan picks. Behaviour:
  `open_presentation` imports PowerPoint 97–2003 `.ppt`/`.pot`/`.pps` (#1137),
  import only, with no save path for the deck (`file.save` without a path
  returns `needsPath`); it returns `importWarnings` (a PPTX table over 100,000
  cells keeps only its leading rows and the deck opens as a repaired copy,
  #1742), lists a slide-list entry with a missing relationship in
  `lostSlides` and refuses more than 10,000 slide entries (#1951). Newly
  refused: `arrange.align` with a missing or unknown `edge` (it used to default
  to left) and an unknown `to`/`dir` in `arrange.align`/`arrange.distribute`
  (#1974), `shape.merge` on a group member (#1967), table edits past 100,000
  cells (#1742), a `format.font` typeface that is not a 1–200 character
  string, and Base64 payloads with a lone trailing symbol or data after
  padding (#2152). Also: `format.font` takes `eastAsia` and `complexScript`
  (#791), `edit.duplicate` copies a group member into its group (#1972) and a
  copied member pastes where it was drawn (#1968), `arrange.ungroup` frees a
  nested group (#1973), `design.headerFooter` without `dateFormat` keeps each
  slide's own date format (#942), and labels and messages say Diagram and
  Decorative Text with the `smartArt.*` and `insert.wordArt` ids unchanged
  (#1981). The engine's 329 command ids are unchanged; the PPTX reader and
  writer moved to craft-pptx (#2276). No new network use or process start in
  the MCP path. Card: .ppt import, importWarnings and the lostSlides
  additions, the new refusals, format.font typefaces, the Diagram naming, the
  Windows root comparison and the date.

- DesignCraft v0.21.1 (`7470fea`; 816 commits over tags v0.20.1..v0.21.1;
  0.21.0 was cut on 2026-11-14 as `6f0e044` on the release branch and
  `0e794cd` on main but never tagged or released, so the card dates its
  changes to 0.21.1; the tag is a merge on `release` whose tree is main
  `d9eba17`, and v0.20.1 is an ancestor): launch accepted unchanged.
  `apps/designcraft-cli/src/automation_args.rs` and `lib.rs` have no diff and
  the `mcp` arm of `main.rs` is unchanged (`main.rs` changes only perf's usage
  flags, thumbnail decoding through craft-image-codecs, format detection
  through craft-file-formats, and `script --keep-going`, #2836, which now
  exits non-zero naming the first failed step and skips `--save`/`--export`),
  so `mcp --automation-read-root {work} --automation-write-root {outputs}`
  keeps its parser, repeatable flags and `--connect` conflict; no new flag or
  launch environment variable (#1482 adds argument-surface tests only). MCP
  framing: `crates/mcp/src/server.rs` now wraps craft-libs' craft-mcp-server
  at `33be356` (#3042): protocol still 2025-06-18 (also 2025-03-26,
  2024-11-05); DesignCraft's -32602 unknown-key check runs first, then the
  shared check of required arguments, top-level types and enums returns
  isError results; non-string/number ids, a missing `"jsonrpc": "2.0"`,
  batches over 1000 messages and a request line over 4 MiB (#2803) are refused
  with -32600 and the server keeps serving. Tools: `crates/mcp/src/tools.rs`
  changes only a Windows `DirBuilder` cfg (#2355); 26 tools (the runners'
  probe lists 26), none added, removed or renamed, no required parameter
  changed. Smoke tool `inspect_document`: empty schema, read-only hint,
  `document.inspect` (`cmd/inspect.rs` unchanged). Packaging: release v0.21.1
  (2026-11-23) lists `SHA256SUMS.txt`,
  `designcraft-cli-0.21.1-macos-universal.zip`,
  `designcraft-0.21.1-linux-x86_64.tar.gz` and
  `designcraft-0.21.1-windows-x64-portable.zip` at the pinned sizes and
  digests; `packaging/` has no diff (the `.app` still bundles
  `Contents/MacOS/designcraft-cli`; Linux `/usr/bin/designcraft-cli`);
  `release.yml` drops its git-sources job, turns the scheduled dry run into
  nightly prereleases (#3185) and forwards `ARTCRAFT_SERVICES_DISPATCH_TOKEN`
  (#3170). Confinement: on Windows, `crates/engine/src/file_access.rs` refuses
  network (UNC, `\\?\UNC\`, WebDAV), device and non-disk verbatim paths by name
  before lookup unless a root is on the same server and share, a link to one
  of those, a `\\?\` path with `..`, a name ending in a period or space
  (#2799), and COM¹–LPT³ or a device name before a colon (#2383); macOS and
  Linux checks are unchanged; `docs/mcp.md` documents this and still says "On
  Windows case is ignored". Placed graphics now link to their files (#2765,
  `docs/linked-artwork.md`): `asset_io.rs` reads linked bytes only through
  `crate::io` (`file_metadata`/`read_capped`, read root checked;
  `confine_process` covers the background hash and proxy threads), up to 1 GiB
  in a 512 MiB cache; a document with a linked asset saves as format version 5
  (craft-designcraft-format; v0.20.1 reads at most 4); `links.unembed` writes
  through `check_write` and `file.package` through `OutputRoot`; `unconfined`
  is still used only in tests. Behaviour: explicit story and frame targets are
  validated (#1809), table ids found in more than one story need `story`
  (#2354), hyperlink and button URLs are limited to http/https/mailto at
  command entry and in PDF export (#2804, #2809), a save that would not reopen
  is refused (#3155), value checks are stricter (#2645, #2650, #2787),
  data-merge image fields go at text insertion points or in cells (#2649,
  #2341), placing honours a raster's stored resolution (#2651), new commands
  place.load/grid/contactSheet (#2302, #2308), and edit.pasteImage takes
  base64 only. No new network use: the CLI's lockfile closure adds only
  craft-libs format and codec crates (reqwest still arrives only through
  craft-print/winprint, as at v0.20.1; craft-update only in the desktop app
  and ui-egui); images inside an SVG still come only from data: URLs; no new
  process spawn or environment read in the core diff; `SECURITY.md`
  unchanged. Card: framing limits, the place queue, linked placement and
  embedding, stored resolution, story/table target refusals, value and URL
  refusals, the save check, data-merge fields, Windows path refusals, `script
  --keep-going` and the date; the cross-app handoff guide now says a placed
  PNG stays linked.

- EffectCraft v0.25.1 (`f5ce0dc`; 887 commits over tags v0.24.1..v0.25.1, with
  no v0.25.0 tag or release, only an untagged `Release: EffectCraft v0.25.0`
  merge on the release branch; v0.24.1 is an ancestor of the pin): launch
  unchanged. In `apps/effectcraft-cli/src/main.rs` only `session()` changed:
  it now builds `effectcraft_host::headless_session()`, which reads the
  installed RAM once so the caches share its budget (#3941). The `mcp` arm
  (repeatable `--automation-read-root`/`--automation-write-root`,
  `--autosave`, `--bridge PORT`) and `crates/automation/src/bridge.rs` are
  untouched, so the catalog launch keeps its meaning. `server.rs` hands
  JSON-RPC envelope framing to craft-libs' `craft-jsonrpc` (#3967; stdio
  transcript tests for initialize, cancel and batch in #3990). No new flag,
  and no new environment variable outside tests touches the launch. Tools:
  `crates/automation/src/tools.rs` still defines 36 (27 headless, nine
  bridge-only): none added, removed or renamed, no required parameter changed.
  `render_frame` and `render_preview` gain optional `times` (1 to 64),
  `columns` and `labels` for a contact sheet (`sheet.rs`, #3594), the only
  `docs/mcp.md` change. `docs/agents.md` adds the contact sheet, the EXR main
  picture, analysis clearing and script file dialogs; `SECURITY.md`
  unchanged. Smoke tool `doc_inspect` exists, empty closed schema,
  readOnlyHint true (from source). Packaging: release v0.25.1 (2026-11-23)
  lists the same 50 asset names as v0.24.1, among them `SHA256SUMS.txt`,
  `effectcraft-cli-0.25.1-macos-universal.zip`,
  `effectcraft-0.25.1-linux-x86_64.tar.gz` and
  `effectcraft-0.25.1-windows-x64-portable.zip` at the pinned sizes;
  `release.yml` still calls craft-common-actions at main and only forwards
  `ARTCRAFT_SERVICES_DISPATCH_TOKEN` (#4112), the scheduled nightly
  prerelease (#4128) is back to a dry run (#4131), and `packaging/env.sh`
  strips CRLF from Cargo.toml (#3656); the archives were not opened.
  Confinement (`crates/automation/src/confine.rs`): newly refused while
  confined are `file.watchFolder` and `file.watchFolder.poll` (before, only
  the watched `folder` was read-checked, not the outputs the found projects
  name or its status files), `edit.editOriginal` (#2983) and the new
  `scriptui.fileDialog`, which answers a script's file dialog (#3253).
  `ConfinedFootage`'s new row and channel reads keep the readable check. A
  contact sheet's `path` is write-checked and refused on the project's own
  files before rendering; a bridged sheet cannot be saved. Settings ▸ Disk ▸
  Localize Network Footage (off by default, UNC footage only, #3271) is
  reachable only through `prefs.set`, whose absolute paths are write-checked.
  Behaviour: one RAM budget for all caches with idle caching on (#3301;
  `help.systemReport` `caches` is now `{budget, inUse, reduced}`);
  channel-selection parameters are static (#3271); expressions use After
  Effects' layer property numbers and match names (#3528); a multi-layer EXR's
  main picture follows After Effects, so a file of named layers only renders
  black; mask, effect-above and precomp edits clear analyses (#3564); media
  and format code moved to craft-libs; `.vectorcraft` files import through
  their PDF (#2901). The only network changes narrow the Plug-in Library to
  its own repository's release assets and refuse network-path file URLs
  (#3147, #3148); it stays refused while confined. Card: contact-sheet
  `times`, the restricted-mode additions (Watch Folder, Edit Original, script
  file dialogs), static channel parameters and After Effects layer numbering,
  the EXR main picture, analysis clearing and the date.

- PdfCraft v0.22.0 (`ac140f8`; 356 commits over tags v0.21.1..v0.22.0; both
  tags sit on the `release` branch, not on main, which took two "Release:
  PdfCraft v0.22.0" merges of tested main (`346d8030`, `4f23ee1c`) and the
  macOS signing-keychain fix #8111; v0.21.1 is an ancestor of v0.22.0, so this
  is a plain diff): launch unchanged. In `apps/pdfcraft-cli/src` only
  `main.rs` changed: on x86 or x86-64 outside macOS, with `OPENSSL_ia32cap`
  set, it first runs the CLI again without it (same arguments and standard
  streams, exit code passed back; #2916, `crates/platform/src/crypto_env.rs`),
  then starts aws-lc. `automation_args.rs`, `options.rs`, `run.rs`,
  `crates/automation/src/file_access.rs`, `paths.rs`,
  `crates/automation/README.md` and `docs/mcp.md` have no diff, and there is
  no `SECURITY.md` at either tag, so the catalog `mcp --automation-read-root
  {work} --automation-write-root {outputs} --root {work} --compact` keeps its
  meaning; no new flag or launch setting (`PDFCRAFT_DROPPED_OPENSSL_IA32CAP`
  only tags the restarted child's log). Stdio framing and JSON-RPC envelopes
  moved to craft-libs' `craft-mcp-server`/`craft-jsonrpc` at `fbb2d4b2`
  (#7910): protocol versions unchanged (2025-06-18, 2025-03-26, 2024-11-05),
  a line over 16 MiB is still -32600 ("request too large") and skipped,
  non-UTF-8 still -32700; new: a batch array is answered with an array (an
  empty one with -32600) and a response envelope is ignored rather than
  answered (#7969). Tools: 208 to 216 in `crates/automation/src/tools.rs`,
  eight added (`doc_rename` #2102/#2923, destructive; `page_templates`
  read-only, `page_template_spawn`, `page_template_set_hidden` #1429;
  `link_run_javascript` #2081, destructive; `js_page`, `js_advance` #169;
  `print_color_profiles` read-only, #6853), none removed or renamed, no
  required parameter added or changed on an existing tool; optional values
  only (`doc_print` `color_management`/`color_profile`/`rendering_intent`/
  `black_point_compensation`, `text_edit` `paragraph_spacing`).
  `doc_import_data` returns `import_repairs` and fails, committing nothing,
  when the form refuses every value (#7409); `doc_audit_redactions` adds thick
  strokes, dark Highlight annotations and `hidden-under-white` (#2408);
  `page_set_box` margins are user-space units under /UserUnit.
  `COMPACT_CORE_TOOLS` is unchanged (fifteen core tools plus tool_search and
  tool_call, the 17 the runners' probe lists). Smoke tool `doc_inspect`
  unchanged: `doc` optional, no required parameter, read-only. Packaging: the
  v0.22.0 release (2026-11-23, target `ac140f8`) lists `SHA256SUMS.txt`,
  `pdfcraft-cli-0.22.0-macos-universal.zip`,
  `pdfcraft-cli-0.22.0-linux-x86_64.tar.gz` and
  `pdfcraft-0.22.0-windows-x64-portable.zip` at the pinned sizes, the same
  asset names as v0.21.1; `pdfcraft.wxs` and `release.yml` have no diff,
  `env.sh`'s `copy_docs` adds `ATTRIBUTION.md` and `licenses/` (the macOS app
  too) and `import-cert.sh` uses a private `mktemp -d` keychain folder
  (#8111), so the CLI does not move; the archives were not opened.
  Confinement is stricter, not different: `doc_rename` checks the old and the
  new name as writes, on Linux moves below the write root with `O_NOFOLLOW`
  and `renameat2` NOREPLACE, elsewhere by hard link after the root check,
  never replacing a file (`crates/engine/src/rename.rs`); under roots
  `print_color_profiles` and doc_print's `color_profile` see only ICC files in
  the read root, not the system colour folders (`print_colour.rs`); a staging
  name must be one name (#5923). Behaviour: an unasked document-level,
  /OpenAction, Will Save or Will Print script may now add or show up to 100
  pages from page templates in its "Run JavaScript" step and set layer
  visibility (`getOCGs`, view only); field scripts may not
  (`crates/engine/src/js.rs` `may_change_pages`); page actions and
  `app.setInterval`/`setTimeOut` timers run only through
  `js_page`/`js_advance` (`live_scripts.rs`); `app.openDoc` only queues an
  `open_doc` request; JavaScript is still on by default. `redact_apply` now
  refuses, changing nothing, a marked page holding an annotation without a
  readable Rect (#7180) or text in a font with unreadable CMap codespaces
  (#6075), and removes an XObject whose /Subtype is a reference or unknown
  under a mark (#6750); signature validation checks field locks (`/Lock`,
  FieldMDP; #6757); a macOS save over a file with extended attributes copies
  them instead of refusing (#7203). PDF parsing, filters, crypt and rendering
  now come from craft-libs' `craft-pdf` and hayro crates at `9eb02be8`
  instead of `crates/cos`, `crates/filters`, `crates/crypt` and
  `vendor/hayro*` (#2068, #778), not reviewed here. LibreOffice
  (`crates/create/src/office.rs` no diff) and Tesseract (`tesseract.rs`
  refactor only) unchanged; no new network code in pdfcraft's crates (only
  the `ui` control client's 127.0.0.1 connection). Card: tool count 216 with
  the 0.22.0 additions, import_repairs, doc_rename in the write root,
  print_color_profiles in the read root, template pages and layers from
  unasked scripts, js_page/js_advance/link_run_javascript, the audit's new
  findings and redact_apply's new refusals, the November 13 acceptance notes
  tied to 0.21.1 with the craft-pdf caveat, and the date.

- WordCraft v0.19.1 (`5d658dc`; 299 commits over tags v0.18.1..v0.19.1,
  through the untagged v0.19.0 release commit `2cde91a`, which has no tag or
  GitHub release; v0.18.1 is an ancestor, and the pin is main `09faec42` plus
  the version bump on `release`): launch accepted unchanged.
  `apps/wordcraft-cli/src/automation_args.rs`,
  `crates/engine/src/file_access.rs` and `crates/mcp/src/backend.rs` have no
  diff and the `mcp` arm of `main.rs` (with `MCP_OPTIONS`) is untouched, so
  `mcp --automation-read-root {work} --automation-write-root {outputs}` keeps
  its meaning; no new root flag. The `main.rs` changes lie outside `mcp`: `run`
  refuses a `--cmd` with no value or followed by another option (#6686),
  documents `--page`/`--scale` for PNG saves (#6687) and rewords the scale
  error (#6691). The only new environment variable, `WGPU_ADAPTER_NAME`, is the
  desktop app's Linux GPU choice. MCP: the protocol core is now craft-libs'
  `craft-mcp-server` (rev `93dac78c`; #778, #6960), tested against the old
  hand-written server (`crates/mcp/src/tests/differential.rs`) with six
  accepted differences: `tools/call` arguments are checked at the top level
  against the inputSchema (unknown, mistyped, missing or null required gives an
  `isError` result; `type_text {}` no longer succeeds), a JSON-RPC batch over
  1000 messages is -32600 "batch too large", the 1 MiB line refusal keeps
  -32600 as "request too large", `resources/read` without `uri` is -32002,
  `prompts/list` answers empty, and capabilities carry `listChanged: false`.
  Protocol versions (2025-06-18, 2025-03-26, 2024-11-05), strict request ids,
  -32700 for non-UTF-8 lines and tool failures as results are unchanged
  (`docs/mcp.md`, 2026-11-17). Tools: `crates/mcp/src/tools.rs` keeps 18; none
  added, removed or renamed, no required parameter changed; `click` and `key`
  (desktop app only) now list `button`, `alt`, `ctrl` and `command`. Smoke tool
  `inspect_document` unchanged: optional `doc` only, read-only hint,
  `document.inspect`; `{}` passes the new check. Engine commands added:
  `layout.fitOnePage` (#6433), `view.markdownSource` and
  `view.markdownSourceText` (#6004); none removed. `document.inspect` parts
  gain `fields` (`perPage`, `fieldsTruncated`, `resultTruncated`; #4467);
  `file.save` writes an unedited Markdown file's own text back and replies
  `rewritten`; `font.missing` adds a publisher download page from a built-in
  list (`crates/fonts/src/font_downloads.json`; nothing fetched);
  style-definition changes are now tracked (#2697). Packaging: release v0.19.1
  (2026-11-25) lists `SHA256SUMS.txt`,
  `wordcraft-cli-0.19.1-macos-universal.zip`,
  `wordcraft-0.19.1-linux-x86_64.tar.gz` and
  `wordcraft-0.19.1-windows-x64-portable.zip` at the pinned sizes, the same 50
  asset names as v0.18.1; `packaging/macos`, `packaging/windows`, `nfpm.yaml`
  and `release.yml` have no diff (the `.app` still holds only the desktop app;
  the CLI still installs to `/usr/bin/wordcraft-cli`), and the Flatpak only
  moves its craft-i18n commit. Confinement: the root-check call sites are
  unchanged apart from the new Markdown writer (`io::save_text_path` calls
  `check_write`; the Markdown head read goes through `read_file_head`, which
  calls `check_read`); the engine's
  `commands_do_not_touch_the_file_system_themselves` guard stays, and HTML
  pictures still load through `io.rs`'s `LocalImages`. DOCX, RTF, .doc, ODF,
  HTML, Markdown, LaTeX, spreadsheet, image, zip and metafile code moved to
  craft-libs `93dac78c`, whose `src` has no `std::fs`, process, socket or
  environment reads apart from a craft-metadata Fuji file reader WordCraft
  never calls. Process and socket call sites (speech, Zotero, `--connect`)
  keep the same count per file; Read Aloud's SSIP framing moved to
  `craft-ssip` with no new socket. Language packs: `packs.rs` has no diff; the
  font store now keeps a removed pack under `language-packs/.removing/` until
  cleanup, inside the checked folder; downloads still need the person's switch,
  and `CRAFT_LANGUAGE_PACK_INDEX` remains. New lockfile crates add no network
  client, and craft-update and craft-web-* still link only into the desktop and
  web apps. `SECURITY.md` unchanged. Card: the argument check, the
  1000-message batch cap, `layout.fitOnePage`, the inspect_document part
  fields, the Markdown round trip and source view, and the date.


## Build infrastructure

The workflow uses reviewed full-commit action references:

- [actions/checkout v7.0.1](https://github.com/actions/checkout/commit/3d3c42e5aac5ba805825da76410c181273ba90b1): `3d3c42e5aac5ba805825da76410c181273ba90b1`.
- [actions/setup-python v7.1.0](https://github.com/actions/setup-python/commit/6d4fd22b20465ccc0f7354476588e8df7c9ca0e0): `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` (reviewed 2026-11-27). It adds the opt-in `mirror` and `mirror-token` inputs, which neither workflow sets, clearer error messages, `@actions/cache` 6.3.0 and dependency upgrades. v7.0.0 (`5fda3b95…`) was the previous pin.
- [sigstore/cosign-installer v4.1.4](https://github.com/sigstore/cosign-installer/commit/881c63bd87e38389154debd8331404ce7ca8a3ab): `881c63bd87e38389154debd8331404ce7ca8a3ab`, installing [cosign v3.1.6](https://github.com/sigstore/cosign/releases/tag/v3.1.6) (the release workflow only; reviewed 2026-11-27). The installer's v4.1.3 and v4.1.4 only move its default cosign and its own setup-go; `cosign-release` stays explicit. Cosign v3.1.4 to v3.1.6 bring sigstore/sigstore 1.11.4 and sigstore-go 1.4.1, a fix for a `verify` panic on a bundle entry without a hash, and stricter container verification (predicate type, local manifest digests). The workflow uses only `sign-blob --bundle` and `verify-blob --bundle`. A changed bundle or verification result fails the verify jobs before anything merges. v4.1.2 with cosign v3.1.3 (`6f9f1778…`) was the previous pin.
- [actions/upload-artifact v7.0.2](https://github.com/actions/upload-artifact/commit/cf430e030ddbb5b0abf93d22962f4752f3646cd9): `cf430e030ddbb5b0abf93d22962f4752f3646cd9` and [actions/download-artifact v8.0.2](https://github.com/actions/download-artifact/commit/9000827ccba6bdab643e8b6fd33ac0654aef8333): `9000827ccba6bdab643e8b6fd33ac0654aef8333`, carrying the refreshed files from the token-less refresh job to the publish job (release workflow only; reviewed 2026-10-18). Both 2026-10-07 patch releases only retry HTTP 429 responses (honouring `Retry-After`) through `@actions/artifact` 6.3.1; taken after the 2026-10-18 run failed on a transient Sigstore error, so the workflow's other network hand-over is hardened as well. v7.0.1/v8.0.1 (`043fb46d…`/`3e5f45b2…`) were the previous pins.

Each tag resolved to the listed commit when it was reviewed. The CI matrix
(Python 3.11/3.13 on Linux, macOS and Windows, plus the SDK contract job) ran
in full on the 2026-10-16 push of `main` (run 38927511616), and the release
workflow runs daily; none of this was executed locally. The artifact actions
first run with the release workflow after this change. MCP is the only optional direct runtime dependency;
since 2026-10-16 its transitive graph is locked with hashes in
`requirements-probe.lock`, re-resolved on 2026-11-27 (uv 0.13.9 with
`--refresh`, universal resolution, 30 packages; a strict `--require-hashes
--only-binary=:all:` install and `make test-sdk` passed on macOS arm64; Linux
and Windows wheels are hashed but install there only in CI and on users'
machines). That refresh kept `mcp` 2.3.0, still PyPI's latest, and moved twelve
transitive packages within its bounds: anyio 4.16.0, click 8.5.1, httpcore2 and
httpx2 2.16.2, opentelemetry-api 1.45.2, pycparser 3.12, pydantic 2.14.4,
pydantic-core 2.50.5, python-multipart 0.0.34, sse-starlette 3.7.1, starlette
1.10.0 and typing-inspection 0.4.5. An OSV query found one advisory in the old
graph, [GHSA-mf5v-w3w3-f6cg](https://osv.dev/vulnerability/GHSA-mf5v-w3w3-f6cg)
(opentelemetry-api before 1.45.2: quadratic-time `traceparent` parsing,
moderate), and none in the new one. The probe is a short-lived stdio client
that parses no `traceparent` from the network, so the advisory was not
reachable through Storytold.
Recheck releases before an intentional upgrade and run both core and SDK/native
acceptance tests.

## Multi-host manifests modelled on elephant-goldfish-model — 2026-12-07

The layout follows [google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model)
at commit `e295575105a0877cf5773d315001192d2993b775` (2026-12-06), read on a
shallow clone: one canonical manifest, compatibility manifests and marketplaces
that must match it, and thin host pointers to shared skills instead of copies.
Field names and settings values were taken from its files; the prose is new.

- `.plugin/plugin.json`: upstream added it for GitHub Copilot CLI (its pull
  request #163). The [Agent Plugins 1.0.0 specification](https://agent-plugins.org/)
  places the manifest at the plugin root only; the
  [plugin schema](https://agent-plugins.org/schemas/1.0.0/plugin.schema.json),
  read on 2026-12-07, allows the top-level keys `$schema`, `author`,
  `description`, `extensions`, `homepage`, `keywords`, `license`, `name`,
  `repository` and `version`, and nothing else. `scripts/check.py` holds that
  list; both generated copies validated against the fetched schema.
- `.cursor-plugin/`: the manifest uses only fields upstream's manifest uses after
  its offline loader probe (`logo`, `skills`, plus the shared identity).
  `cursor.com/docs/reference/plugins` and `cursor.com/docs/plugins` answered with
  a permanent redirect to `docs.grok.com`, which was not followed, so no Cursor
  documentation was read. A marketplace `source` in a subdirectory
  (`./plugins/storytold`) is unverified in Cursor; upstream uses `./`.
- `.vscode/settings.json`: upstream maps `skills` with `chat.agentSkillsLocations`
  and calls the setting a deprecated compatibility setting in its Copilot guide.
- `.windsurf/`: upstream's design describes Cascade reading workspace rules from
  `.windsurf/rules/` and slash workflows from `.windsurf/workflows/`, which needs
  the checkout to be the open workspace.
- `.gemini/`: Gemini Code Assist pull-request review settings. They take effect
  only if that GitHub app is installed on the repository.
- Not adopted: `.codex-plugin/` (`AGENTS.md` keeps it out; `extensions.com.openai`
  serves Codex), and a manifest at the repository root, which would make the
  source tree, tests and scripts included, a second plugin root beside
  `plugins/storytold/`.

Only the Claude CLI is installed on the machine that made this change. No
Cursor, Copilot, Windsurf or VS Code host loaded these files; their acceptance
is an operator gate.

## Antigravity CLI install — 2026-12-07

Read on 2026-12-07: Antigravity's [plugins](https://antigravity.google/docs/plugins),
[build plugins](https://antigravity.google/docs/build-plugins),
[marketplace](https://antigravity.google/docs/marketplace),
[MCP](https://antigravity.google/docs/mcp) and
[getting started (CLI)](https://antigravity.google/docs/getting-started/?tab=cli)
pages, and its [plugin schema](https://antigravity.google/schemas/v1/plugin.json).

- `agy plugin install` takes a marketplace name, a GitHub repository URL or a
  local path. A subdirectory URL, `owner/repo` shorthand and third-party
  marketplace files are not documented, so Storytold installs from a clone:
  `agy plugin install <clone>/plugins/storytold`.
- The manifest is `<plugin root>/plugin.json`, or
  `.antigravity-plugin/plugin.json`, which takes precedence. The schema sets
  `additionalProperties: false` and requires only `name`; the generated
  `plugin.json` validated against it with no errors. Skills load from `skills/`.
- Installs land in `~/.gemini/config/plugins/<name>/`. The pages name `list`,
  `enable`, `disable`, `uninstall` and `validate` subcommands and no update
  command.
- A plugin-root `mcp_config.json` registers and activates servers. The build
  refuses that file and an `.antigravity-plugin/` manifest; Antigravity's own
  servers go in `~/.gemini/config/mcp_config.json` through `agy mcp add`, which
  `setup` does not call.
- The build-plugins page arrived truncated, so its remaining sections, including
  any note on `.mcp.json`, were not read verbatim.

`agy` is not installed on the machine that made this change. Neither
`agy plugin validate --strict` nor an install ran; Antigravity acceptance is an
operator gate.
