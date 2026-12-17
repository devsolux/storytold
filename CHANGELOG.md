# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## Unreleased

- README: the English, German and Turkish READMEs introduce Storytold Video
  Studio (`devsolux/storytold-video-studio`), the companion project for video
  production that builds on Storytold's reviewed app catalog, before their
  contents; the plugin README points to it too.

## 1.6.14 — 2026-12-17

Automated release by the Craft release refresh (run 50080936023): 2 pins moved
on 2026-12-17. Each moved app needs its card and smoke tool rechecked at the
new tag.

- Pins moved: FigCraft 0.20.0 → 0.21.0, VectorCraft 0.25.3 → 0.26.0.
- Workspace: `setup` now creates the workspace at `~/storytold` on macOS and
  Linux and `%USERPROFILE%\storytold` on Windows, instead of
  `~/craft-work-storytold`. `--work-root`, `CRAFT_WORK_ROOT` and the root
  recorded in `setup.json` still come first, so an existing install keeps its
  workspace and registrations. `setup --work-root ~/storytold --replace`
  re-registers one with a new workspace there; files in the old workspace are
  not moved. An existing `~/storytold` that is not a workspace, such as a clone of
  this repository, is refused as before, and the refusal now names
  `CRAFT_WORK_ROOT`.
- CI runs locally; GitHub Actions runs only the on-demand release workflow.
  `ci.yml` is gone. What it ran on every push and pull request (the suite on
  Linux, macOS and Windows under Python 3.11 and 3.13, the three packages and
  the SDK contract) runs as `make ci` on this machine and `make ci-linux` on
  Linux in Docker without network; `make security` adds gitleaks, trivy (the
  probe lock included), actionlint and zizmor, and `make audit` runs all
  three. `make hooks` installs `.pre-commit-config.yaml`: `make check`,
  `make verify-build` and gitleaks before each commit, `make ci` and
  `make security` before each push. `make github-release` runs `make audit` on
  the clean, pushed commit instead of asking GitHub for its CI run. `make check`
  refuses a workflow that starts on anything but `workflow_dispatch` or a tag
  push, one without a top-level `concurrency` group, and any Dependabot
  configuration. Windows is no longer tested before a manual release; the
  release workflow's verify job still runs `setup` there.

## 1.6.13 — 2026-12-16

AniCraft as the sixteenth app, held at its reviewed 0.3.0; six more apps held at
their reviewed pins; `--headless` for six launches; release pins refreshable
through signed release metadata without a Storytold release (ADR-003); and a
versioned, passive `doctor` report. No pin moved: each of the sixteen pins is its
app's latest release on 2026-12-16.

- Release data can be refreshed without a Storytold release (ADR-003):
  `setup --release-metadata FILE` adopts newer reviewed pins from a signed
  `storytold-release-metadata.json`. setup verifies the Sigstore bundle beside it
  with cosign against the release identity this build pins, before parsing, then
  refuses a document that changes the app set, signers or a smoke tool, pins a
  release outside an app's version window (holds included), is expired, predates
  the bundled review, does not raise the serial, or pins what it revokes. The
  accepted copy lives in the setup state folder for later runs; its revocations
  make an installed binary outdated, are never downloaded or restored by a
  rollback, accumulate across documents and outlast a newer bundled manifest. `make release-metadata` builds
  the document from the reviewed pins and refuses pins the source ledger does not
  record; signing (`SIGN=1`) needs the release workflow's OIDC identity, and no
  workflow publishes it yet. Proven with fixtures only: no real upstream release
  is newer than its pin today.
- `doctor` output is versioned (`schema_version` 2) and adds `release_metadata`
  and, per app, `observations` (executable, trust, eligibility, registration,
  active version, connection, last probe, acceptance), each with its freshness.
  It still reads files only. `setup --list` names the release data it used; its
  help now says it asks each host CLI, which may start a server.
- AniCraft v0.3.0 passed `setup` once on macOS in a scratch home: notarized
  (team DJ6XS33FX8), discovery found five tools and the read-only
  `anicraft_document` call answered. Linux, Windows, root denials and its
  acceptance scenario have not run.
- AniCraft joins the catalog as the sixteenth app: `anicraft-cli mcp` with
  `--automation-read-root` (the workspace) and `--automation-write-root`
  (outputs/), which its `mcp` requires, pinned to v0.3.0 from upstream release
  metadata (no Sigstore bundle until the next release-workflow run signs its
  three archives). New card, acceptance scenario and a
  vector-to-animation-to-movie handoff guide. The release refresh holds AniCraft
  at v0.3.0 and `preflight` and `make check` refuse a newer pin
  (`WINDOWLESS_THROUGH`): its main branch already sends plain `mcp` to the
  person's open window while agents are on there, and v0.3.0 refuses the
  `--headless` that would keep a launch out of it, so a newer pin waits for the
  reviewed catalog change that adds the flag. Releases before 0.3.0 take any
  `--key value` and have no roots, so `preflight` refuses them too
  (`ROOTS_SINCE`).
- Reviewed and not added (ADR-001, source ledger): Craft Anything v0.7.0 keeps
  every reason it was left out for and now also proxies other MCP servers;
  SolidCraft v0.66.0, MailCraft v0.18.0 and NoteCraft v0.0.36, from other
  publishers, each miss a catalog requirement (window-bridging self-registration
  and no read/write roots; no notarized macOS CLI; no file roots and unknown
  flags ignored).
- Pins: FilmCraft 0.21.1, PdfCraft 0.23.2, EffectCraft 0.26.0, GridCraft
  0.20.0, DesignCraft 0.22.0 and CADCraft 0.21.0 join AniCraft in
  `WINDOWLESS_THROUGH`. Their main branches already send the catalog's launch
  (plain `mcp`, or `mcp` with roots) to the person's open window once agents
  are let in, and can start the app when it is closed; the pinned releases
  cannot. The release refresh now holds them at those pins and `preflight` and
  `make check` refuse a newer one until a reviewed catalog change launches it
  with `--headless`. SoundCraft and DeckCraft keep moving: their main branches
  keep a launch with roots headless. No pin changes today; each held pin is its
  app's latest release.
- Launches: FigCraft, PhotoCraft, TextureCraft, WordCraft, MaterialCraft and
  LightCraft now start `mcp --headless`, as VectorCraft already did. Without it
  their pinned releases send each tool call to the person's open app window
  whenever the suite's AI-MCP flag and the ArtCraft Launcher (or MaterialCraft's
  and TextureCraft's own setting) let agents in, where the app's agent folders,
  or for LightCraft the person's own library, apply instead of the workspace
  and outputs/; with it every call stays in a session without a window inside
  the launch roots, and PhotoCraft ignores an exported `PHOTOCRAFT_CONTROL_PORT`.
  `preflight`, and with it `setup`, `probe` and `configure`, refuses a pinned
  release whose `mcp` does not take the flag (FigCraft before 0.19.0, PhotoCraft
  before 0.24.0, TextureCraft before 0.7.0, WordCraft before 0.20.2,
  MaterialCraft before 0.5.0), and `make check` refuses a card that documents
  `--when-closed` for an app launched without `--headless`. Existing installs
  re-register with `setup --app <app> --upgrade --replace`.

## 1.6.12 — 2026-12-14

Automated release by the Craft release refresh (run 49377616525): 6 pins moved
on 2026-12-14. Each moved app needs its card and smoke tool rechecked at the
new tag.

- Pins moved: LightCraft 0.22.0 → 0.23.0, MaterialCraft 0.4.1 → 0.5.0,
  PhotoCraft 0.24.2 → 0.24.6, TextureCraft 0.7.1 → 0.7.3, VectorCraft 0.25.2 →
  0.25.3, WordCraft 0.20.2 → 0.21.0.
- One portable manifest: the generated plugin no longer carries
  `.plugin/plugin.json` or `.antigravity-plugin/plugin.json`. GitHub Copilot CLI
  and VS Code list `.plugin/` as a legacy location and read the root
  `plugin.json` first; Antigravity CLI 1.5.9 and later reads Agent Plugins 1.0.0
  packages, so it now takes the portable route, lists the plugin as `storytold`
  without the overlay's display name and logo, and `agy plugin validate --strict`
  no longer meets a shadowed manifest. The build refuses `.plugin/`,
  `.antigravity-plugin/` and `.codex-plugin/`, and `scripts/check.py` refuses a
  reverse-domain client folder such as `com.github.copilot/` in the plugin.
  Antigravity users reinstall from an updated clone; the plugin name stays
  `storytold`.
- Schema: `scripts/check.py` validates `plugin.json` offline against the official
  Agent Plugins 1.0.0 schema, now kept in `packaging/schemas/` (Apache-2.0, tag
  `v1.0.0`, SHA-256 pinned) instead of a hand-kept key list. The small evaluator
  refuses any schema keyword it does not implement and reads `pattern` with
  ECMA-262 anchors. The Skill's frontmatter is held to the Agent Skills name and
  description limits.
- VS Code: `.vscode/settings.json` is removed. Its `chat.agentSkillsLocations`
  mapping is deprecated and reached only VS Code's Local harness; VS Code now
  installs the portable plugin with **Chat: Install Plugin from Source**, and the
  check refuses a `.vscode/` file or that setting anywhere.
- DeepSeek Harness: `engines.dsh` widens to `>=0.2.2-rc.5 <0.4.0-0`. DSH
  Desktop 0.3.0-rc.1, installed on the development Mac, and 0.3.0-rc.2, the
  latest pre-release, refused the 1.6.11 bundle at **Add plugin** and skipped it
  at startup; their bundle, patch, `!!js` and filesystem-skill contract was read
  in source and is unchanged for this bundle, so the patch stays as it is. The
  installed 0.3.0-rc.1 composed the patch read-only. The READMEs note that DSH
  refuses to add a bundle that is already installed, and that a 0.3.0 session
  on a remote execution host without host switching sees no local skill root.
- READMEs (English, German, Turkish): Antigravity installs on the portable route
  with `agy plugin validate --strict`; Other hosts gives Copilot CLI's
  `plugin@marketplace` commands through the Claude catalog and VS Code's folder
  install, and labels Cursor and Windsurf modernization as blocked because their
  documentation addresses redirect to other products' sites.
- `make dist` builds the installable plugin ZIP,
  `dist/storytold-<version>-plugin.zip`, with its `.sha256` file and reads it
  back: byte for byte the committed plugin, both manifests at its root with the
  project's name and version, at least one Skill, only regular files. CI, `make
  release`, `make github-release` and the release workflow's assets job build the
  ZIP this way, and the READMEs describe installing from the unpacked folder.
- Workflows: `scripts/check.py` holds every file in `.github/workflows/` to one
  policy (actions pinned to a full commit, a top-level `permissions:` block, no
  `pull_request_target`, `workflow_run`, self-hosted runner, `write-all`,
  `secrets.` or `actions/cache`, and no `${{ }}` inside a `run:` script), and a
  file under `.github/` that `packaging/files.json` does not list fails the build
  and the check, so a new workflow can no longer run on GitHub unchecked.
- Publishing: `make github-push` and `make github-initial-commit` refuse an
  untracked file that `packaging/files.json` does not list before their
  `git add -A`, so private material dropped into the clone is not pushed to the
  public repository.
- `setup` and `--remove`, from a reproduced review of the runtime: an
  `--upgrade` whose binary fails the probe at its active path puts the previous
  binary and pin back (`rolled_back`) for the registrations that launch it, and
  an unchanged one that fails is `installed_unverified`, not "promoted";
  `--remove` with another `--bin-dir` keeps the pin of the install a kept
  registration still launches; overlap checks treat case and Unicode spellings
  of one folder as one (APFS, NTFS), refuse a workspace inside the binary
  directory and a missing lock folder before any download, and dry runs predict
  both; on macOS an access control list that lets others write the binary
  directory is refused; host CLI output is read as UTF-8 whatever the locale;
  `--replace` checks the cmd.exe characters before it removes anything, so a
  Windows registration is never lost to them; the "register it by hand" line
  pastes as the same arguments (POSIX shell or Windows quoting); a dropped
  download or a damaged archive is a report row, never a traceback; a staging
  file left after a promotion no longer fails the app. `SECURITY.md` now says
  that the `claude mcp get` of `--remove --dry-run` and `--list` starts the
  registered server, as `docs/operations.md` already did.
- Release refresh: the workflow has no schedule anymore and runs only when the
  operator starts it with `make github-run-workflow`, so new Craft releases wait
  for that run. The READMEs, guides and operations notes say so, and a test
  keeps the workflow on manual start.
- Release files: every GitHub release carries the plugin ZIP, the source ZIP and
  the DeepSeek Harness tarball built from its commit, each with a `.sha256` file;
  v1.6.11 got them afterwards, byte-identical to a rebuild at its commit. The
  release workflow builds them in a new read-only `assets` job and publishes the
  release with them from a `release` job that runs no repository code;
  `make github-release` builds and attaches the same files, and
  `scripts/check.py` holds the workflow to that split. The READMEs install DSH
  Desktop from the release's tarball, or from a build in a clone.

## 1.6.11 — 2026-12-07

Antigravity CLI and DeepSeek Harness Desktop packaging, an Installation section
that lists the hosts in a fixed order, and a manual release step that waits for
CI. No pin moved: MaterialCraft 0.5.0 and VectorCraft 0.25.3, published later on
2026-12-07, reach Storytold through the next release refresh.

- Releases: `make github-release` tags the pushed main commit `v<version>` and
  publishes its changelog section, the same way the release workflow does, and
  only once that commit's CI run on main has passed. v1.6.10 was tagged while
  that run was still going; it was then cancelled by the next push, and the
  tag's own run failed in a Windows-only test of the install path's form, which
  `8ba8cd4` fixed on main.
- Antigravity CLI: the generated plugin adds `.antigravity-plugin/plugin.json`,
  Antigravity's documented manifest for a multi-tool plugin. It carries the shared
  identity plus Antigravity's schema URL, the Storytold display name and logo, and
  takes precedence over the root `plugin.json`; the Skill still loads from
  `skills/`. This replaces the 1.6.9 refusal of the overlay. The READMEs add
  `agy plugin validate` before the install and explain the expected warning about
  the shadowed root manifest. Not validated or loaded by an Antigravity host yet.
- DeepSeek Harness Desktop: `plugins/storytold/` is now also a DSH bundle. A
  private `package.json` with `engines.dsh` `>=0.2.2-rc.5 <0.3.0-0` declares one
  patch layer, `cordis.patch.yml`, that mounts the packaged `skills/` through
  DSH's own filesystem skill provider at the bundled rank. It has no code, install
  scripts or dependencies and adds no MCP server, hook or tool.
  `scripts/build.py dsh` (`make package-dsh`, also part of `make release` and CI)
  writes the deterministic `dist/storytold-<version>-dsh.tgz` for Desktop's
  **Add plugin** field. DSH 0.2.2-rc.5 composed the patch read-only; no DSH host
  has installed the bundle yet.
- READMEs (English, German, Turkish): a new Installation section lists Claude
  Code, Codex CLI, Antigravity CLI, DeepSeek Harness Desktop and other hosts in
  that order, each with install, update and remove steps; `.gemini/` is described
  as Gemini Code Assist pull-request review, not a plugin install.
- Checks: `make check` holds every manifest to the shared identity, keeps manifest
  paths relative and inside the plugin, refuses `mcp_config.json`, `hooks.json`,
  `rules/`, `agents/`, `commands/` and `hooks/` in the plugin, pins the overlay's
  and the bundle's keys, the patch's single row and the README host order, and
  enforces the OpenAI listing limits; the `shortDescription` becomes "Local
  native Craft workflows" to fit their 30 characters. A test breaks each rule in
  a scratch copy and expects the check to fail.

## 1.6.10 — 2026-12-07

Card recheck for the fourteen apps whose pins moved in 1.6.7, 1.6.8 and 1.6.9,
and Skill guidance for the open-window route four of them added. No pin moved:
every pin is its app's latest release on 2026-12-07.

- Cards: all fourteen apps whose pins moved in 1.6.7, 1.6.8 and 1.6.9 rechecked at
  those tags (every app but MaterialCraft), with the findings in the source ledger. No
  launch or smoke tool changed. FigCraft 0.19, PhotoCraft 0.24.1, TextureCraft 0.7 and
  WordCraft 0.20.2 send tool calls to the person's open window, with the app's agent
  folders instead of the workspace, when the suite's experimental `AI-MCP` flag and the
  ArtCraft Launcher's agents switch are on (both off by default); the cards and the
  safety guide tell agents to call `agent_folders` first and stop unless it reports the
  workspace. CADCraft 0.21 has root flags the catalog does not pass yet, SoundCraft
  0.21 refuses tool arguments outside the schema, and the cross-app handoff guide covers
  GridCraft's `sep=` CSV line, FilmCraft's relative media paths and the still broken
  MaterialCraft → TextureCraft link.

## 1.6.9 — 2026-12-07

Automated release by the Craft release refresh (run 47811757581): 5 pins moved
on 2026-12-07. Each moved app needs its card and smoke tool rechecked at the
new tag.

- Pins moved: FigCraft 0.19.0 → 0.20.0, FilmCraft 0.21.0 → 0.21.1, PhotoCraft
  0.23.1 → 0.24.2, TextureCraft 0.6.1 → 0.7.1, WordCraft 0.20.0 → 0.20.2.
- More hosts, one Skill: the generated plugin adds `.plugin/plugin.json` (the
  portable manifest byte for byte, for GitHub Copilot CLI) and
  `.cursor-plugin/plugin.json` (the shared `skills/` and logo only), and
  `.cursor-plugin/marketplace.json` lists `./plugins/storytold`. The source tree
  adds workspace pointers to `skills/craft/SKILL.md` for VS Code
  (`.vscode/settings.json`) and Windsurf (`.windsurf/`), and a Gemini Code Assist
  review configuration (`.gemini/`). None registers an MCP server or approves a
  tool; `make check` enforces that. Offline checks only: no Cursor, Copilot,
  Windsurf or VS Code host has loaded them.
- Antigravity CLI: the READMEs install from a clone with
  `agy plugin install "$PWD/storytold/plugins/storytold"`, and
  `make install-antigravity-local` does the same from a source checkout. The
  portable `plugin.json` validates against Antigravity's plugin schema; the
  build refuses a plugin-level `mcp_config.json` or `.antigravity-plugin/`
  manifest. `setup` still registers servers with Claude Code and Codex only;
  Antigravity has not loaded the plugin yet.

## 1.6.8 — 2026-12-04

Automated release by the Craft release refresh (run 47349628406): 3 pins moved
on 2026-12-04. Each moved app needs its card and smoke tool rechecked at the
new tag.

- Pins moved: PdfCraft 0.23.1 → 0.23.2, VectorCraft 0.25.1 → 0.25.2, WordCraft
  0.19.1 → 0.20.0.

## 1.6.7 — 2026-12-02

Automated release by the Craft release refresh (run 46775383789): 11 pins
moved on 2026-12-02. Each moved app needs its card and smoke tool rechecked at
the new tag.

- Pins moved: CADCraft 0.20.1 → 0.21.0, DeckCraft 0.19.1 → 0.20.0, DesignCraft
  0.21.1 → 0.22.0, EffectCraft 0.25.1 → 0.26.0, FigCraft 0.18.1 → 0.19.0,
  FilmCraft 0.20.1 → 0.21.0, GridCraft 0.19.1 → 0.20.0, LightCraft 0.21.1 →
  0.22.0, PdfCraft 0.22.0 → 0.23.1, SoundCraft 0.20.1 → 0.21.0, VectorCraft
  0.24.1 → 0.25.1.
- Cards: DeckCraft, DesignCraft, EffectCraft, PdfCraft and WordCraft rechecked
  at the pins 1.6.6 moved, with the findings in the source ledger. No launch or
  smoke tool changed and no tool was removed; PdfCraft gained eight tools.
  WordCraft and DesignCraft now refuse tool arguments outside the schema.
  DesignCraft links placed images instead of embedding them (now also in the
  cross-app handoff guide), and PdfCraft's unasked document scripts may add
  template pages. EffectCraft confines Watch Folder, Edit Original and script
  file dialogs, and DeckCraft imports `.ppt` and needs an explicit
  `arrange.align` edge.

## 1.6.6 — 2026-11-27

Automated release by the Craft release refresh (run 45995979940): 5 pins moved
on 2026-11-27. Each moved app needs its card and smoke tool rechecked at the
new tag.

- Pins moved: DeckCraft 0.18.1 → 0.19.1, DesignCraft 0.20.1 → 0.21.1,
  EffectCraft 0.24.1 → 0.25.1, PdfCraft 0.21.1 → 0.22.0, WordCraft 0.18.1 →
  0.19.1.
- Probe SDK: `requirements-probe.lock` re-resolved on 2026-11-27. `mcp` stays
  at 2.3.0, still the latest release; twelve transitive packages move within
  its bounds (pydantic 2.14.4, starlette 1.10.0, anyio 4.16.0, httpx2 2.16.2
  and others, listed in the source ledger). The old graph's one known advisory,
  GHSA-mf5v-w3w3-f6cg in opentelemetry-api 1.45.1, is gone. A hash-checked
  install and `make test-sdk` passed on macOS arm64.
- `make lock-probe` passes `--refresh`, so it resolves against PyPI's current
  index. On 2026-11-27 uv's cached index pages returned the committed lock
  unchanged although twelve of its packages had newer releases.
- Workflows: actions/setup-python 7.1.0 in CI and the release workflow, and
  sigstore/cosign-installer 4.1.4 installing cosign 3.1.6 there, each pinned to
  its full commit and reviewed in the source ledger.
- Release workflow: opening the bot/releases pull request now survives a
  transient GitHub API error. Run 45649044259 (2026-11-25) verified three pin
  moves on all three runners, then lost its pull request to one HTTP 502 from
  `gh pr create`, so its merge job found nothing to merge. The publish job now
  tries up to four times and looks for an open pull request before each try,
  because a create that failed may still have opened one. Its warning quotes
  GitHub's own error instead of always blaming the "Allow GitHub Actions to
  create and approve pull requests" setting. The merge job retries its lookup
  and says how to recover: open the pull request from bot/releases, then re-run
  that job, which merges only the verified commit.
- Doctor: an app registered at another pin than `config/releases.json` (or at
  a label from before its root flags) is now `registered_outdated` instead of
  `registered`, and its `next` step names the `setup … --upgrade` command. Each
  row carries `up_to_date` (`true`, `false`, or `null` without a lock entry),
  and a `cli_not_registered` step adds `--upgrade` when a plain `setup` would
  refuse the installed binary. On the developer Mac all thirteen installed CLIs
  had read `registered` while pinned seven to sixteen minor releases back.
- Release workflow: the scheduled refresh runs every third day of the month
  (`23 5 */3 * *`: days 1, 4, …, 31 at 05:23 UTC, never more than three days
  apart) instead of daily, and is named "Craft release refresh". Its Sigstore
  identity names the workflow file, not its name, so signing is unchanged;
  `make github-run-workflow` still starts a check at once. The pin releases it
  opens say "Automated release by the Craft release refresh".
- Cards: all fifteen rechecked at their November 12 releases, covering the pin
  moves of pull requests #17 to #21, with the findings in the source ledger. No
  launch or smoke tool changed. WordCraft gained `insert_table` and PdfCraft
  nineteen tools. PhotoCraft refuses a path-less save of a document opened from
  the read root; PdfCraft runs a document's own JavaScript on open, save and
  print by default; VectorCraft no longer installs heavy plug-ins under the root
  flags; FilmCraft carries voice and Whisper downloads. MaterialCraft reads the
  `.sbs` packages it instances outside its read root (now in `safety.md` and the
  README), and TextureCraft cannot load what MaterialCraft 0.4 writes, so the
  material-to-texture handoff hands over exported maps only.
- Acceptance: PdfCraft's app scenario ran against the pinned 0.21.1 on a
  developer Mac: edit, save, reopen, a redaction checked by the app's audit and
  an independent byte scan, root denial for absolute, traversal and symlink
  paths, and unchanged originals. No M gate is marked passed. The card now says,
  from that run, that JavaScript is back on in every new session and runs on
  open, that `js_document_scripts` misses an `/OpenAction` script while doc_info
  `has_javascript` does not, that doc_save replaces an existing file without
  asking, and that only doc_info shows a repaired file's warnings.
- Acceptance: MaterialCraft's app scenario ran against the pinned 0.4.1 on a
  developer Mac: an edit, `.sbs` and `.mcraft` saves that reopen to the same
  graph, a 16-bit height map export, and root denial for absolute, traversal
  and symlink paths. The run confirmed that `package_open` reads instanced
  packages outside the read root, and that a missing one's warning reveals
  whether a file exists. The card and `safety.md` now mark that as observed
  and tell agents to check a package's dependency file names before opening
  it. The card also notes overwriting without asking, the no-path save target,
  and that `outputs_export` writes image outputs only.
- Acceptance: TextureCraft's app scenario ran against the pinned 0.6.1 on a
  developer Mac:
  - **Edit and round trip:** mesh import; paint, fill and image layers; a CPU
    bake; a save that reopens to the same texture sets and layers with a
    byte-identical render; textures matching the export plan; a `.glb` that
    reimports with the same topology.
  - **Boundaries:** root denial for absolute, traversal and symlink paths and
    for host-path commands.
  - **Handoff:** the route from MaterialCraft's exported maps worked, with the
    height map arriving byte-identical. Loading MaterialCraft 0.4.1's `.mcmat`
    and `.mcraft` failed as storytold/texturecraft#473 describes; the card and
    the handoff guide now quote the observed messages.
  - **Card notes:** it also says that a save replaces an existing file without
    asking, and that `setup`'s shared folder puts `materialcraft-cli` beside
    TextureCraft.
- Acceptance: PhotoCraft's app scenario ran against the pinned 0.23.1 on a
  developer Mac:
  - **Edit and round trip:** an invert and a new layer; a `.pcraft` that
    reopens to the same layers with a byte-identical preview; a PNG export
    whose decoded pixels are exactly inverted.
  - **Boundaries:** root denial for absolute, traversal and symlink paths and
    for ambient-path commands; the refusal to replace a non-image file.
  - **Launch checks:** the exit-2 refusals the card describes
    (`PHOTOCRAFT_GPU`, `PHOTOCRAFT_CONTROL_PORT`, a repeated write root, an
    empty root).
  - **Card notes:** marked as observed are the 0.23 save rule (no save path
    after opening from the read root), absolute paths accepted only inside a
    root, and an existing image replaced without asking.

## 1.6.5 — 2026-11-12

Automated release by the daily Craft release refresh (run 43231479584): 15
pins moved on 2026-11-12. Each moved app needs its card and smoke tool
rechecked at the new tag.

- Pins moved: CADCraft 0.19.0 → 0.20.1, DeckCraft 0.17.0 → 0.18.1, DesignCraft
  0.19.0 → 0.20.1, EffectCraft 0.23.1 → 0.24.1, FigCraft 0.17.0 → 0.18.1,
  FilmCraft 0.19.0 → 0.20.1, GridCraft 0.18.0 → 0.19.1, LightCraft 0.20.0 →
  0.21.1, MaterialCraft 0.3.0 → 0.4.1, PdfCraft 0.20.0 → 0.21.1, PhotoCraft
  0.22.0 → 0.23.1, SoundCraft 0.19.0 → 0.20.1, TextureCraft 0.5.0 → 0.6.1,
  VectorCraft 0.23.0 → 0.24.1, WordCraft 0.17.0 → 0.18.1.

## 1.6.4 — 2026-11-10

Automated release by the daily Craft release refresh (run 42826322216): 1 pin
moved on 2026-11-10. Each moved app needs its card and smoke tool rechecked at
the new tag.

- Pins moved: EffectCraft 0.23.0 → 0.23.1.

## 1.6.3 — 2026-11-09

Automated release by the daily Craft release refresh (run 42631347896): 15
pins moved on 2026-11-09. Each moved app needs its card and smoke tool
rechecked at the new tag.

- Pins moved: CADCraft 0.18.0 → 0.19.0, DeckCraft 0.16.0 → 0.17.0, DesignCraft
  0.18.0 → 0.19.0, EffectCraft 0.22.0 → 0.23.0, FigCraft 0.16.0 → 0.17.0,
  FilmCraft 0.18.0 → 0.19.0, GridCraft 0.17.0 → 0.18.0, LightCraft 0.19.0 →
  0.20.0, MaterialCraft 0.2.0 → 0.3.0, PdfCraft 0.19.0 → 0.20.0, PhotoCraft
  0.21.0 → 0.22.0, SoundCraft 0.18.0 → 0.19.0, TextureCraft 0.4.0 → 0.5.0,
  VectorCraft 0.22.0 → 0.23.0, WordCraft 0.16.0 → 0.17.0.

## 1.6.2 — 2026-11-07

Automated release by the daily Craft release refresh (run 42369784653): 15
pins moved on 2026-11-07. Each moved app needs its card and smoke tool
rechecked at the new tag.

- Pins moved: CADCraft 0.17.1 → 0.18.0, DeckCraft 0.15.1 → 0.16.0, DesignCraft
  0.17.2 → 0.18.0, EffectCraft 0.21.1 → 0.22.0, FigCraft 0.15.1 → 0.16.0,
  FilmCraft 0.17.1 → 0.18.0, GridCraft 0.16.1 → 0.17.0, LightCraft 0.18.1 →
  0.19.0, MaterialCraft 0.1.2 → 0.2.0, PdfCraft 0.18.2 → 0.19.0, PhotoCraft
  0.20.2 → 0.21.0, SoundCraft 0.17.1 → 0.18.0, TextureCraft 0.3.2 → 0.4.0,
  VectorCraft 0.21.1 → 0.22.0, WordCraft 0.15.2 → 0.16.0.

## 1.6.1 — 2026-11-05

Automated release by the daily Craft release refresh (run 42034977077): 13
pins moved on 2026-11-05. Each moved app needs its card and smoke tool
rechecked at the new tag.

- Pins moved: CADCraft 0.17.0 → 0.17.1, DeckCraft 0.15.0 → 0.15.1, DesignCraft
  0.17.0 → 0.17.2, EffectCraft 0.21.0 → 0.21.1, FigCraft 0.15.0 → 0.15.1,
  FilmCraft 0.17.0 → 0.17.1, GridCraft 0.16.0 → 0.16.1, LightCraft 0.18.0 →
  0.18.1, PdfCraft 0.18.1 → 0.18.2, PhotoCraft 0.20.1 → 0.20.2, SoundCraft
  0.17.0 → 0.17.1, VectorCraft 0.21.0 → 0.21.1, WordCraft 0.15.1 → 0.15.2.

## 1.6.0 — 2026-11-05

MaterialCraft and TextureCraft join the catalog, the probe applies the MCP
2026-07-28 tool rules, Storytold gets its own icon, and all thirteen existing
cards are rechecked. No new architecture, and no pin moves in this release.

Neither new app has run anywhere yet, and no Craft binary has been probed under
the new tool rules. Their six archives have no Sigstore bundle until the next
release-workflow run, so until then a real `setup --all` on Linux or Windows
installs the thirteen signed apps and stops at MaterialCraft without
`--trust-upstream-sums`.

- Plugin icon: an original Storytold mark (an open book with a bookmark) in
  `assets/`, set in the Claude manifest (`icon`) and the Codex extension
  (`composerIcon`, `logo`, `brandColor`), with a check that each path is a PNG the
  plugin ships.
- Probe: discovery and stored evidence now apply the MCP 2026-07-28 `Tool` rules
  the SDK leaves to its client: `type: "object"` at the `inputSchema` root, and an
  `outputSchema` that is a JSON Schema object. A source audit found all fifteen
  apps conform. The synthetic fixture's tools take the full 2026-07-28 shape, and
  `make test-sdk` proves their metadata survives the SDK.
- Cards: all thirteen rechecked at their November 5 releases, covering the moves
  of pull requests #13 to #16 as well, with the findings in the source ledger.
  No launch or smoke tool changed. FigCraft gained `wait_for_changes` and PdfCraft
  ten tools; EffectCraft confines footage more strictly, GridCraft stores macros
  behind an approval, WordCraft adds language packs; PhotoCraft and DesignCraft
  bundle their CLI in the macOS app.
- Catalog: MaterialCraft 0.1.2 and TextureCraft 0.3.2 join as the fourteenth and
  fifteenth native apps, both launched with read/write roots, with app cards,
  acceptance scenarios and a material-to-texture handoff guide. Their manifest
  rows are seeded from upstream metadata; the next release-workflow run signs
  the six archives and runs them for the first time. Until then `setup` refuses
  them on Linux and Windows without `--trust-upstream-sums`, and on macOS it
  relies on notarization alone.
- Craft Anything is left out of the catalog by decision (see ADR-001), and the
  other Craft repositories that ship no MCP CLI or no release are recorded there.

## 1.5.12 — 2026-11-04

Automated release by the daily Craft release refresh (run 41835224513): 2 pins
moved on 2026-11-04. Each moved app needs its card and smoke tool rechecked at
the new tag.

- Pins moved: PdfCraft 0.18.0 → 0.18.1, WordCraft 0.15.0 → 0.15.1.

## 1.5.11 — 2026-11-03

Automated release by the daily Craft release refresh (run 41639628759): 13
pins moved on 2026-11-03. Each moved app needs its card and smoke tool
rechecked at the new tag.

- Pins moved: CADCraft 0.16.0 → 0.17.0, DeckCraft 0.14.1 → 0.15.0, DesignCraft
  0.16.0 → 0.17.0, EffectCraft 0.20.0 → 0.21.0, FigCraft 0.14.0 → 0.15.0,
  FilmCraft 0.16.0 → 0.17.0, GridCraft 0.15.0 → 0.16.0, LightCraft 0.17.0 →
  0.18.0, PdfCraft 0.17.0 → 0.18.0, PhotoCraft 0.19.0 → 0.20.1, SoundCraft
  0.16.0 → 0.17.0, VectorCraft 0.20.0 → 0.21.0, WordCraft 0.14.0 → 0.15.0.

## 1.5.10 — 2026-11-02

Automated release by the daily Craft release refresh (run 41455131496): 13
pins moved on 2026-11-02. Each moved app needs its card and smoke tool
rechecked at the new tag.

- Pins moved: CADCraft 0.15.1 → 0.16.0, DeckCraft 0.13.1 → 0.14.1, DesignCraft
  0.15.2 → 0.16.0, EffectCraft 0.19.0 → 0.20.0, FigCraft 0.13.1 → 0.14.0,
  FilmCraft 0.15.0 → 0.16.0, GridCraft 0.14.2 → 0.15.0, LightCraft 0.16.0 →
  0.17.0, PdfCraft 0.16.1 → 0.17.0, PhotoCraft 0.18.0 → 0.19.0, SoundCraft
  0.15.0 → 0.16.0, VectorCraft 0.19.0 → 0.20.0, WordCraft 0.13.2 → 0.14.0.

## 1.5.9 — 2026-10-31

Automated release by the daily Craft release refresh (run 41194983141): 13
pins moved on 2026-10-31. Each moved app needs its card and smoke tool
rechecked at the new tag.

- Pins moved: CADCraft 0.14.0 → 0.15.1, DeckCraft 0.12.0 → 0.13.1, DesignCraft
  0.14.0 → 0.15.2, EffectCraft 0.18.0 → 0.19.0, FigCraft 0.12.1 → 0.13.1,
  FilmCraft 0.14.0 → 0.15.0, GridCraft 0.13.0 → 0.14.2, LightCraft 0.15.0 →
  0.16.0, PdfCraft 0.15.0 → 0.16.1, PhotoCraft 0.17.0 → 0.18.0, SoundCraft
  0.14.0 → 0.15.0, VectorCraft 0.18.0 → 0.19.0, WordCraft 0.12.0 → 0.13.2.
- The thirteen Craft app cards were rechecked at the 1.5.8 pins on 2026-10-29,
  covering the moves of pull requests #10, #11 and #12, none of which had been
  rechecked (source review of blob-less clones, recorded in the ledger): every
  catalog launch and smoke tool still works, no tool was removed or renamed,
  and every release carries the manifest's assets. Each card gained what its
  new tag adds and drops what it made wrong: repeatable root flags
  (DesignCraft, SoundCraft, VectorCraft), usage errors for unknown options
  (CADCraft, PhotoCraft, SoundCraft), FilmCraft's token-gated control port and
  FigCraft's clipboard restore. PhotoCraft's card also corrects an older
  claim: `command_run` refuses `file.saveACopy` and `file.automate.batch`, so
  save and export go through `doc_save` and `doc_export`. Since PhotoCraft
  0.16.0 a non-empty `PHOTOCRAFT_CONTROL_PORT` inherited by the server stops
  its confined launch; the card says to unset it.

## 1.5.8 — 2026-10-29

Automated release by the daily Craft release refresh (run 40945242370): 13
pins moved on 2026-10-29. Each moved app needs its card and smoke tool
rechecked at the new tag.

- Pins moved: CADCraft 0.12.0 → 0.14.0, DeckCraft 0.10.0 → 0.12.0, DesignCraft
  0.12.0 → 0.14.0, EffectCraft 0.16.0 → 0.18.0, FigCraft 0.10.0 → 0.12.1,
  FilmCraft 0.12.0 → 0.14.0, GridCraft 0.11.1 → 0.13.0, LightCraft 0.13.0 →
  0.15.0, PdfCraft 0.13.0 → 0.15.0, PhotoCraft 0.15.1 → 0.17.0, SoundCraft
  0.12.1 → 0.14.0, VectorCraft 0.16.0 → 0.18.0, WordCraft 0.10.0 → 0.12.0.
- Release workflow: the daily runs of October 26 to 29 (40314102671,
  40490635202, 40680082986, 40866816860) stopped in the signing step, so no
  pin moved and no release was published although all thirteen apps had new
  releases. Newer Linux tarballs (CADCraft 0.14.0, PhotoCraft 0.16.0 and
  0.17.0, SoundCraft 0.14.0) also ship the bash completion
  `share/bash-completion/completions/<app>-cli`, so "the one member named
  `<app>-cli`" matched two files. `extract_cli`, which both
  `scripts/sign_releases.py` and `setup` use, now takes the CLI only at the
  archive root, in its top-level folder or in that folder's `bin/`; two
  candidates there are still refused, and the refusal names the archive and
  each candidate. Under that rule all 39 latest upstream archives and all 39
  pinned ones hold exactly one CLI, the pinned ones the same member as
  before, so existing signatures and installs are unaffected.
- A stopped `refresh` job now names its refusal (the last line the failing
  script wrote) as an error annotation and on the run's summary page instead
  of only "exit code 1".

## 1.5.7 — 2026-10-24

Automated release by the daily Craft release refresh (run 40082757472): 1 pin
moved on 2026-10-24. Each moved app needs its card and smoke tool rechecked at
the new tag.

- Pins moved: PhotoCraft 0.14.0 → 0.15.1.

## 1.5.6 — 2026-10-23

Automated release by the daily Craft release refresh (run 39937835313): 13
pins moved on 2026-10-23. Each moved app needs its card and smoke tool
rechecked at the new tag.

- Pins moved: CADCraft 0.10.0 → 0.12.0, DeckCraft 0.9.0 → 0.10.0, DesignCraft
  0.11.0 → 0.12.0, EffectCraft 0.14.0 → 0.16.0, FigCraft 0.9.0 → 0.10.0,
  FilmCraft 0.10.0 → 0.12.0, GridCraft 0.10.0 → 0.11.1, LightCraft 0.11.0 →
  0.13.0, PdfCraft 0.11.0 → 0.13.0, PhotoCraft 0.12.0 → 0.14.0, SoundCraft
  0.11.0 → 0.12.1, VectorCraft 0.14.0 → 0.16.0, WordCraft 0.9.0 → 0.10.0.
- Release workflow: a run that moves a pin now opens the next patch release in
  its pull request instead of leaving the version at the last hand-cut
  release. `scripts/bump_release.py` (new, with tests) bumps
  `packaging/project.json` and gives `CHANGELOG.md` that version's section,
  headed by the moved pins from the refresh report, which now lists each
  changed app's old and new version under `moves`; entries an Unreleased
  section already held stay below the pins. The plugin is rebuilt with that
  version before the checks run, so the manifests match. After the squash
  merge the `merge` job, still running only `gh`, tags the merged commit
  `v<version>` and publishes the GitHub release with that section as its body,
  read from the merged commit; an existing release of that version is left
  alone with a warning. The publish job still runs only `git` and `gh` and
  now carries the two files as well; `ci.yml` ignores bot pull requests that
  change only those files along with the pins and the plugin. A release cut
  by hand is unchanged; the next pin move publishes 1.5.6.
- The eight pins pull request #9 moved were rechecked at their new tags on
  2026-10-23 (source review of blob-less clones, recorded in the ledger):
  every catalog launch and smoke tool still works, no tool was removed or
  renamed, no root flag appeared, and every release carries the manifest's
  three assets plus `SHA256SUMS.txt`. Cards now cover DesignCraft's 512 MiB
  bound on placed PDFs and the stricter `file.exportPdf`; FigCraft's
  `component.combineVariants` refusals and naming, `addVariant` on a lone
  component, the CSS-colour refusal and saves adopting the file name;
  LightCraft's destructive annotations, path replacement and refusals, the
  `bitDepth` check, `photo.reload`, the Lightroom import limits,
  `maxDistance`, the stem-sidecar rule, the index refusals, the dab cap,
  `crop.aspect`, Constrain Crop and Lanczos3 downscaling; PdfCraft's OCMD
  policy evaluation when sanitizing hidden layers; PhotoCraft's DDS options,
  `quality` refusal, index rule, `historySource`, six new history and mixer
  commands, the `edit.fill` history source, the flatten limit, the batch
  "same" rule and Indexed-Color GIFs. EffectCraft, GridCraft and SoundCraft
  changed only in version and CI; their cards moved only their date.

## 1.5.5 — 2026-10-23

Release-workflow resilience for the refresh step, a readable run summary, and
all thirteen pins moved to the 2026-10-21 releases and rechecked. Pull request
#9 then moved eight pins again on 2026-10-22; those cards still need their
recheck at the new tags.

- Release workflow: the refresh step's 39 small GitHub requests (latest
  release, SHA256SUMS.txt and tag commit per app) had no retry, so one dropped
  connection or 5xx failed the day's run, while the signing step had been
  retrying since 1.5.4. The retry policy now lives in
  `storytold_tools/releases.py` and both scripts share it: a dropped or
  truncated connection, a 5xx or a 429 is tried up to three times (15 s, then
  45 s apart); any other HTTP error is final, so a release without
  SHA256SUMS.txt or a missing asset fails at once instead of after a minute of
  retries that cannot help. `http.client` errors (a truncated or dropped
  response) now end both scripts with their own diagnostic instead of a
  traceback.
- The workflow detects release changes with `git status`, not `git diff`, so a
  file the rebuilt plugin adds is handed over too; an open `bot/releases` pull
  request gets its title updated with its body; and the refresh report, the
  signing report and the changed files appear on the run's summary page.
- All thirteen pins moved again (pull request #8 from the
  hand-triggered run 39574679446, merged as `658e26f`): CADCraft 0.10.0,
  DeckCraft 0.9.0, DesignCraft 0.10.0, EffectCraft 0.13.0, FigCraft 0.8.0,
  FilmCraft 0.10.0, GridCraft 0.9.0, LightCraft 0.10.0, PdfCraft 0.10.1,
  PhotoCraft 0.11.1, SoundCraft 0.10.0, VectorCraft 0.14.0, WordCraft 0.9.0.
  Every card was rechecked at its new tag: every catalog launch and smoke
  tool still works, and no tool was removed or renamed. Cards now cover
  CADCraft's `open` formats, `query_entities` `selected` and the `AUDITCTL`
  log; DeckCraft's `lostSlides`, transparent PNG export and geometry limits;
  DesignCraft's `story.replaceRange` refusal, relative package links,
  `layout.parents.delete` and `font.reload`; EffectCraft's saved comp times
  and match-name effect paths; FigCraft's font commands, effect-key refusal,
  variable detaching and `pluginData`; FilmCraft's export-without-wait job
  handle; GridCraft's PDF print on save, CSV-as-text open and numeric
  filters; LightCraft's alpha-free exports; PdfCraft's complete compact
  core, full rewrites, read-only refusal, `doc_close` and redaction
  refusals; PhotoCraft's `file.saveACopy` guard; SoundCraft's 1000-call batch
  limit and backup rule; VectorCraft's raster-only `scale`, `.ait` refusal,
  `SOURCE_DATE_EPOCH` and stored-link rule; WordCraft's password and save
  fallback.
- Eight pins moved again (pull request #9 from the scheduled run 39762354104,
  merged as `9e54271` on 2026-10-22): DesignCraft 0.11.0, EffectCraft 0.14.0,
  FigCraft 0.9.0, GridCraft 0.10.0, LightCraft 0.11.0, PdfCraft 0.11.0,
  PhotoCraft 0.12.0, SoundCraft 0.11.0. The run verified them on the three
  runners; their cards have not been rechecked at the new tags yet, and the
  source ledger records that recheck as pending.

## 1.5.4 — 2026-10-19

Release-workflow resilience, all thirteen pins moved and rechecked, and four
more apps launched with read/write roots. Existing installs of DeckCraft,
DesignCraft, FigCraft and PdfCraft keep their old registration until
`setup --app <app> --upgrade --replace` (or `make setup-confined`) moves the
binary and re-registers the root launch.

- Release workflow: the 2026-10-18 daily run (39116490412) failed while
  signing `cadcraft-cli.exe`, the third of the 39 archives that 13 new
  upstream releases put up for signing. Rekor committed the entry but did not
  answer in time; cosign's own HTTP retry resent it and got `409
  createLogEntryConflict`. `scripts/sign_releases.py` now tries each signing up
  to three times (15 s, then 45 s apart), each in a fresh cosign process with
  a new ephemeral key, so the retry makes a new, distinct log entry. A hung
  cosign is stopped after 600 s and counts as a failed attempt. Each archive
  and SHA256SUMS.txt download is retried the same way on network errors; a
  size-limit refusal is final. The store is still published only when all 39
  bundles are complete.
- The release workflow's `actions/upload-artifact` and
  `actions/download-artifact` pins moved to v7.0.2 and v8.0.2 (HTTP 429
  retries); the source ledger records the reviewed commits.
- The fixed workflow run (39167465003) moved all thirteen pins (pull request
  #7: CADCraft 0.8.0, DeckCraft 0.8.0, DesignCraft 0.9.0, EffectCraft 0.11.1,
  FigCraft 0.7.0, FilmCraft 0.9.0, GridCraft 0.8.0, LightCraft 0.9.1, PdfCraft
  0.9.0, PhotoCraft 0.10.0, SoundCraft 0.8.0, VectorCraft 0.13.1, WordCraft
  0.8.0). Every card was rechecked at its new tag; every catalog launch and
  smoke tool still works, and no tool was removed or renamed. Cards now
  cover: VectorCraft's cancellation and `-32003` busy refusal (the old "may
  not support active cancellation" is gone, from the acceptance scenario
  too); WordCraft's `file.rename` and `get_text` without tracked deletions;
  PdfCraft's XFA-removing edits and what roots do not cover; LightCraft's
  writes into photo folders and background slideshow export; GridCraft's
  8,192-character formula limit; DesignCraft's `ime` tool, PowerPoint export
  and argument refusal; DeckCraft's GIF export and argument refusal;
  FigCraft's `{"$step": n}` batch references; and the stored-path rules of
  CADCraft, DesignCraft, EffectCraft, FilmCraft and SoundCraft.
- DeckCraft, DesignCraft, FigCraft and PdfCraft now ship read/write root
  flags, so the `setup` messages and the README legend say an unconfined app
  is launched without root flags instead of claiming it has none.
- Reviewed catalog change: DeckCraft, DesignCraft and FigCraft are launched
  with `--automation-read-root` (the workspace) and `--automation-write-root`
  (`outputs/`), and PdfCraft adds the same two to its `--root`, so it reads
  the workspace and writes only `outputs/` (before, it could write into
  `inputs/`). Nine apps now run with roots and four (FilmCraft, LightCraft,
  GridCraft, CADCraft) need `--acknowledge-unconfined`; `single_root` is
  gone. `preflight` refuses DeckCraft before 0.8.0, DesignCraft before 0.9.0,
  FigCraft before 0.7.0 and PdfCraft before 0.9.0, which would refuse the
  flags; existing installs move with `setup --app <app> --upgrade --replace`.
  `make setup-confined` now covers the nine apps. Accepted locally: upgrade,
  probe and re-registration of all four, a read denial for each and a
  write denial for PdfCraft.

## 1.5.3 — 2026-10-17

Operator-command hardening: `setup --remove`, concurrent runs, `--host` and
`--dry-run` now do what the operator asked, refuse what they cannot do and
say so. A second pass with the ECC Python, silent-failure, security and
test-coverage reviewers closed the gaps the first pass left (listed after the
first-pass items). No release pin moved since 1.5.2, so no card was due for a
recheck.

- `setup --remove` no longer deletes a binary that another host still
  launches. Every host gets a row; one whose CLI is not run (not on PATH, or
  left out with `--host`) has its user-scope file read, and while it still
  registers the app at the managed binary, or cannot be read, the binary, pin
  and evidence stay. Before, `--remove --host claude` deleted the binary under
  a live Codex registration, and a host CLI missing from PATH left its
  `~/.claude.json` or `config.toml` entry pointing at a deleted file, both
  reported `ok`.
- A failing `mcp remove` is reported in that host's row and the run continues
  with the other hosts and apps; before, it aborted the whole removal without
  a report after earlier hosts were already unregistered. A failed binary
  delete or pin rewrite is reported the same way.
- The pin now stays while any registration that may still launch the managed
  path is kept (for example one whose `mcp get` timed out), so a later
  `--remove` can still prove that entry is Storytold's and remove it. Before,
  the pin was dropped and that registration could never be removed by
  Storytold.
- One changing run at a time: `setup` and `setup --remove` hold an OS advisory
  lock (`setup.lock` in the state directory) for the whole run, released by
  the OS when the process ends. The `<lock>.writing` marker guarded only the
  lock rewrite, so two runs could clear each other's staging or recovery
  marker.
- An app without root flags and no `--acknowledge-unconfined` is skipped
  whatever its install path holds; an outdated pin or a foreign file there no
  longer stops the rest of the batch. The message names what the next run
  would meet.
- A host named with `--host` whose CLI is not on PATH now fails the run
  (other named hosts are still registered); before, it was a warning with
  exit status 0.
- `--dry-run` shares the real run's decision function and reports, per app,
  `binary` (`keep`, `install`, `upgrade`, `skip`, `refuse` with `reason`), a
  `download` only where one is needed, per-host `registrations` judged from
  the user-scope files, `predicted_status` and an overall `would_pass`.
  Before, it listed a download and a registration for every app, including
  ones the real run would skip or refuse. A work root that exists but is not a
  Storytold workspace is now refused before any directory is created.
- Tests: nine new regression tests; the test runner strips
  `CLAUDE_CONFIG_DIR` and `CODEX_HOME`, and the CLI tests point
  `CLAUDE_CONFIG_DIR` at a temporary directory, so no test reads the
  operator's real host settings.

Second pass (ECC review of the first):

- `setup --remove` keeps the binary and pin under a kept registration whose
  command the host CLI does not show (`claude mcp get` text without a
  `Command:` line, unparseable `codex mcp get --json`), and under one a local
  or project entry shadows in `mcp get` while the user-scope file still names
  the binary. Before deleting, it now searches both hosts' files for any
  registration that starts the binary: another server name, another spelling
  or symlink of the path, or a Claude Code local-scope entry, listed in
  `references` by host, scope and name only. An `mcp remove` that exits 0 is
  trusted only once the user-scope file no longer lists the entry.
- A registration carrying settings `mcp add` never writes (tool lists,
  timeouts, a non-stdio type) is no longer treated as Storytold's: removal
  keeps it, and `--replace` refuses it instead of losing those settings on a
  failed add.
- A failing evidence archive, or any unexpected error in one app, no longer
  ends `setup --remove` without a report: it becomes that app's row and the
  other apps still run. A real `setup` that stops at a failure lists the apps
  it never attempted as `not_reached`.
- Refused before anything is created or downloaded: a leftover
  `<lock>.writing` marker (also by `--remove`, before any binary is deleted),
  a state or evidence directory that is not owner-only, and a bin directory
  that group or others can write, which used to be found only after a
  candidate was promoted and pinned.
- `--dry-run` predicts those refusals, the Linux/Windows provenance gate (no
  bundle or no cosign without `--trust-upstream-sums`), a `--replace` that
  could not restore the old entry, and an unreadable user-scope file
  (`registration_unknown`); it exits 1 when `would_pass` is false, like
  `--remove --dry-run`. A real `setup` report without a recognized status no
  longer reads as success.
- Host files never reach a report: unparseable or too deeply nested JSON or
  TOML (a `RecursionError` used to escape as a traceback) gives a fixed
  message instead of the parser's text, which could quote keys, and only text
  commands of at most 300 characters are shown. `doctor` does the same.
- The run lock refuses a lock file that is a symlink, reparse point or not a
  regular file (Windows has no `O_NOFOLLOW`), names a filesystem without file
  locks instead of reporting "another setup run", always closes its file on
  Windows, and two first runs racing to create the state directory meet the
  lock instead of a raw `FileExistsError`.
- Docs: operations says that `claude mcp get`, used by `--remove`, its dry
  run, `--list` and registration, starts the registered server for its health
  check, as a Claude Code session does.
- Tests: thirteen more, 260 in all, including a run lock held by another
  process blocking `setup` and `--remove`, the Windows `msvcrt` branch through
  a fake module, every `unrun_host` branch, failed deletes and pin rewrites,
  recovery markers in a dry run and a Linux provenance preview; the
  killed-holder test has a watchdog and waits briefly for Windows to release
  the lock.

## 1.5.2 — 2026-10-16

SoundCraft joins the root-confined apps; card rechecks for the seven pins
moved since 1.5.1; fixes from a security, silent-failure, Python and
consistency review (release-workflow token split and merge pinning, refresh
guards, hash-locked probe SDK, setup and doctor hardening); and a CI fix that
removes the failing checks on the bot's "Refresh Craft release pins" pull
requests.

- Release workflow: the verify jobs check out the exact commit the refresh
  job pushed, and the merge job merges only that commit
  (`--match-head-commit`) of a same-repository pull request (a fork could
  name its branch `bot/releases`). A missing pull request now fails the
  merge job instead of ending green, and the pull request body no longer
  claims verify results before they exist. `make check` enforces both rules.
- `scripts/refresh_releases.py` stops instead of pinning when an app's latest
  release is older than its pin, when a pinned tag now points at another
  commit, or when an asset is re-published under an unchanged tag and name;
  it moves the `reviewed` date only with a pin, so an unchanged day opens no
  pull request (#5 was such a date-only change), and it restores the old
  manifest if the new one fails validation. New tests cover the guard.
- `make check` pins the manifest's `signers` to this repository's release
  workflow on `main` and the Apple team `DJ6XS33FX8`, so a pull request cannot
  swap the trust root together with matching signatures.
- `setup`: macOS verifiers run as `/usr/sbin/spctl` and `/usr/bin/codesign`,
  not from PATH; `promote` checks the candidate's bytes against the verified
  hash before replacing the live binary; every subprocess has a 30-minute
  timeout reported as an error; the state directory and binaries, like the
  lock and evidence, must lie outside the workspace; a Windows `.cmd` host
  shim refuses paths with characters `cmd.exe` would reinterpret and prints
  the manual command; a requested host CLI missing from PATH is warned about
  even when another host remains; an existing registration with the right
  command but extra env, cwd or another scope is reported with a warning;
  and the overall status is an allow-list of success states.
- The SoundCraft version guard accepts only ASCII `x.y.z` followed by a space,
  parenthesis or the end, so `0.7.0-rc1` and non-ASCII digits are refused;
  `setup` treats such a pin as stale even at the manifest commit, so
  `--upgrade` rewrites the label instead of looping on the refusal.
- `setup --remove` keeps the binary, pin and evidence when a registration it
  must keep still launches that binary (for example an older launch's
  arguments) and names the `mcp remove` commands, instead of leaving the host
  entry pointing at a deleted file; a registration that differs only in its
  arguments is now reported as such, not as "a different command".
- `verify-artifact --expected-sha256 ""` fails instead of skipping the digest
  check; `setup --all --app <x>` is refused instead of quietly installing only
  `<x>`; `--timeout` accepts only the probe's (0, 120] seconds before anything
  is downloaded; a non-string workspace id or receipt path is a validation
  error, not a traceback.
- Release workflow split: the job that downloads, unpacks and signs upstream
  archives and runs repository code now holds only `contents: read` and
  `id-token: write`; a separate `publish` job holds the write token, runs
  only `git` and `gh` (through `gh auth setup-git`, so no token in a URL),
  and receives the files through the pinned `actions/upload-artifact` v7.0.1
  and `actions/download-artifact` v8.0.1. The verify jobs also run
  `scripts/build.py check` on the published commit. A test keeps the split.
- `scripts/refresh_releases.py --accept <app>` lets one app through the
  downgrade/re-publish guard after a maintainer reviewed it by hand.
- The first run of the split release workflow (run 38932488545) moved
  VectorCraft to v0.12.0 and merged pull request #6 with no failing check.
  The card was rechecked at the new tag (same flags and 32 tools; new
  `query`/`brief` discovery, stroke options, `vertical` text, `ai` export) and
  corrected: the `command_batch` tool never rolls back, even with `atomic`;
  only the engine command `command.batch` puts the documents back.
- CI: the `0b97a1f` push broke `ci.yml` (an unquoted `run:` value containing
  `:all: -r` is a YAML mapping, so GitHub could not load the workflow and the
  run failed in 0 s); the value is quoted and `make check` now refuses any
  unquoted `run:` value with `": "` in either workflow. CI's `pull_request`
  trigger ignores pull requests that change only `config/releases.json`,
  `config/signatures.json` and `plugins/storytold/**`: on the bot's
  "Refresh Craft release pins" pull requests (#1 to #5) GitHub never started a
  job and the run failed when the merge deleted `bot/releases`; the release
  workflow's own check, test and three-OS verify jobs gate them.
- The probe SDK is hash-locked: `requirements-probe.lock` (uv universal
  resolution, 28 packages, every wheel's SHA-256, `pywin32` for Windows only)
  ships with the plugin, and `setup`'s probe venv, `make setup-probe` and the
  CI SDK job install only from it with `--isolated --require-hashes
  --only-binary=:all:`, so no source build runs and no `PIP_*` variable or pip
  configuration can redirect the index. `make lock-probe` regenerates it and
  `make check` refuses a pin without a hash or an `mcp` that disagrees with
  the SDK version.
- `codex`/`claude mcp get`: only the host's own "No MCP server named" answer
  means "not registered"; any other failure is an error in `register`, an
  uninspectable entry that keeps the binary in `--remove`, and
  `registration_unknown` in `setup --list`, whose `probe_evidence` now shows
  the recorded probe status instead of "a file exists".
- `doctor`: an unreadable host config makes a server `registration_unknown`
  instead of "not registered" or "not installed"; a corrupt lock is reported
  in `host_config_errors` instead of being read as empty; the printed setup
  command quotes its path and says `python` on Windows.
- `setup`: an unacknowledged unconfined app is reported
  `needs_acknowledgement` and skipped while the other selected apps are still
  processed; lock updates are serialized with a `<lock>.writing` marker so
  parallel runs cannot drop each other's pins; `--remove` archives the
  candidate and call evidence instead of deleting it; `preflight`, `probe`
  and `configure` derive the output root from `--work-root` unless
  `--output-root` or `CRAFT_OUTPUT_ROOT` is given.
- Docs: the READMEs say what the confined apps really read (the whole
  workspace) and write (`outputs/`); operations corrects the unconfined-app
  rule, adds `not_installed` to the doctor table and documents the workflow
  guarantees and the job-less CI runs on bot pull requests; verification and
  the source ledger are brought up to date; CONTRIBUTING lists
  `make test-sdk`; the plugin README names `--acknowledge-unconfined` and
  `--replace` for upgrades; `.claude/CLAUDE.md` mentions `make github-pull`.

- `config/apps.json` launches SoundCraft with `mcp --automation-read-root
  {work} --automation-write-root {outputs}` (`read_write`), the flags its CLI
  ships since 0.7.0. `ROOTED`, the inactive launch templates, the catalog
  tests (five `read_write`, seven `os_only`), `make setup-confined` (six
  apps), the card, the safety list, the READMEs, operations and acceptance
  follow; SoundCraft no longer needs `--acknowledge-unconfined`.
- SoundCraft before 0.7.0 silently ignores unknown `mcp` flags, so the new
  launch would run an older binary unconfined. `preflight`, and with it
  `setup`, `probe` and `configure`, now refuses a SoundCraft pin older than
  0.7.0 or without a readable version and names
  `setup --app soundcraft --upgrade --replace`; a new catalog test covers it.
- Existing installs: run `setup --app soundcraft --upgrade --replace`. On the
  maintainer's Mac that moved SoundCraft from 0.6.1 to 0.7.0, probed it with
  the root arguments and replaced both host registrations (see the
  verification report). Denial of an outside path was not tested.
- The scheduled run 38717981671 merged pull request #4 (CADCraft 0.7.0,
  EffectCraft 0.10.0, FilmCraft 0.8.0, GridCraft 0.7.0, LightCraft 0.8.0,
  PhotoCraft 0.9.0, SoundCraft 0.7.0), with the real `setup` passing on the
  Linux, Windows and macOS runners; run 38883983466 merged #5, which changed
  only the review date.
- The seven cards were rechecked at the new tags; no catalog launch flag or
  smoke tool changed. CADCraft's card covers `find_text`, `--lazy`/`--launch`
  and the new AutoLISP, whose file functions reach any path, so the safety
  list now names it among scripts. GridCraft's card corrects `.xls` (partial
  BIFF8 import, not refused) and lists the new save refusals. PhotoCraft's
  covers the lossy-ORA copy rule, `dpxBits` and Krita import, LightCraft's
  `rendereddng`, and SoundCraft's the root flags 0.7.0 accepts (adopted
  above) plus `bounce_mix` overwriting. EffectCraft's and
  FilmCraft's only change their recheck dates. The source ledger records it.
- AGENTS.md and `.claude/CLAUDE.md`: pull `main` first because the workflow
  merges on its own, finish every pin move with a card recheck and a ledger
  entry, treat a launch-flag change as a catalog change with local binary
  acceptance and `--upgrade --replace`, and push, tag or release only on the
  operator's request. The Skill notes that cards describe the pinned release
  and that an older installed binary's live tool list wins.

## 1.5.1 — 2026-10-14

Documentation and pin release; no code change.

- The release workflow's run 38588658915, the first whose three-runner
  `setup` used WordCraft's root-flag launch, installed, probed and pinned
  WordCraft 0.7.0 with the root arguments on Linux, Windows and macOS, moved
  DeckCraft to 0.7.0, PdfCraft to 0.8.0 (now from its standalone Linux CLI
  tarball) and VectorCraft to 0.11.0, signed their nine archives and merged
  pull request #3.
- The three moved apps' cards were rechecked at the new tags: no `mcp`
  launch flag changed. VectorCraft's card gains the unknown-parameter
  refusal, the atomic `command_batch` mode with its 256-step and 8 MiB caps,
  the rule that a failed atomic batch restores documents but not written
  files, text overflow reporting, undecodable-image notes and the
  `[Converted]` save behaviour; PdfCraft's card notes the standalone Linux
  CLI tarball; DeckCraft's is unchanged. The source ledger records the
  findings and the verification report cites the run.

## 1.5.0 — 2026-10-14

WordCraft joins the root-confined apps. One reviewed catalog change; no new
architecture.

- `config/apps.json` launches WordCraft with `mcp --automation-read-root
  {work} --automation-write-root {outputs}` (`read_write`), the flags its CLI
  has shipped since 0.6.1: every path a command opens must lie inside the
  workspace and every save, export or print inside `outputs/`; a refused path
  is an ordinary tool error, `--connect` with the flags is an error and the
  desktop app stays unconfined. `ROOTED`, the inactive launch templates, the
  catalog tests (four `read_write`, eight `os_only`), `make setup-confined`
  (five apps), the card, the safety list and the docs follow. WordCraft no
  longer needs `--acknowledge-unconfined`.
- Existing installs: the registration `setup` writes changes, so run
  `setup --app wordcraft --upgrade --replace` (or `--all --upgrade --replace`);
  without `--replace`, `setup` reports the differing registration and leaves
  it alone. README, operations and the card say so.
- Local binary acceptance for the flag change: `preflight` and the
  official-SDK `probe` ran the pinned WordCraft 0.6.1 on the maintainer's Mac
  with the new arguments (`files confined` announced, 16 tools,
  `inspect_document` answered); then `setup --app wordcraft --upgrade
  --replace` on that Mac moved the binary to 0.7.0 and replaced both host
  registrations with the root-flag launch. Denial of outside paths was not
  tested, and the three-OS verify matrix runs the new launch on the
  workflow's next run.

## 1.4.1 — 2026-10-14

Documentation and pin release; no code change.

- The daily workflow's first run with the fixed pull-request lookup (run
  38583930461) moved eight pins (DeckCraft 0.6.1, DesignCraft 0.8.0,
  EffectCraft 0.9.2, FigCraft 0.6.0, FilmCraft 0.7.2, LightCraft 0.7.1,
  PhotoCraft 0.8.2, WordCraft 0.7.0), signed all 39 archives and ran the real
  `setup` on the Linux, Windows and macOS runners; pull request #2 merged it.
  FigCraft 0.6.0 answered its `inspect_document` smoke call on all three
  runners, its first execution anywhere.
- All eight moved apps' cards were rechecked at the new tags: no `mcp` launch
  flag changed, no tool was renamed or removed, and PhotoCraft lists four new
  document tools. Cards updated for FilmCraft's `offlineMedia`, LightCraft's
  Apple Photos export hook, `onDeleted` default and `denoise-serve` listener,
  PhotoCraft's batch and mask semantics, WordCraft's property objects and the
  root flags its CLI has shipped since 0.6.1 (not yet used by the catalog),
  DesignCraft's `spread` and EffectCraft's string ids. The source ledger
  records the findings; the verification report records the runner evidence
  and the limits that remain.

## 1.4.0 — 2026-10-14

FigCraft, the ArtCraft team's interface-design and prototyping app, becomes
the thirteenth native stdio server. Same architecture: one more catalog entry,
card, scenario and release pin; no gateway, proxy or second agent.

- `config/apps.json` gains `figcraft` (`figcraft-cli mcp`, `os_only`): the
  released CLI parser accepts only `--attach PORT` and the global
  `--no-system-fonts`, so FigCraft is installed and registered with
  `--acknowledge-unconfined` like the other eight unconfined apps. The lock
  example, the inactive launch templates, `setup --all`, `doctor`, the Skill
  table, the checks and the tests now cover thirteen apps.
- New card `skills/craft/references/apps/figcraft.md` (headless session with
  one untitled document, never `--attach`, page-unit coordinates relative to
  the parent frame, one undo step per mutation, `.figcraft` save, PNG/JPG/
  SVG/WebP/PDF export only with `path`, experimental `.fig`, Display P3 to
  sRGB on SVG/PDF export), FigCraft in the safety list of OS-user-wide apps, a
  FigCraft handoff in the cross-app workflow and a fifteenth acceptance
  scenario.
- `config/releases.json` pins FigCraft v0.5.1 (tag commit `c5830e46…`) on all
  three platforms with the hashes from the release's `SHA256SUMS.txt`
  (`reviewed` 2026-10-14). The three archives were downloaded, hash-checked
  and listed (each holds one `figcraft-cli`) and the macOS CLI was inspected
  with `codesign`/`spctl` (notarized, team `DJ6XS33FX8`) without being
  executed. No Sigstore bundle exists until the daily workflow's next run
  signs it, so a Linux or Windows `setup --app figcraft` needs that run first
  or `--trust-upstream-sums`; macOS verifies notarization as before.
- AGENTS.md and `.claude/CLAUDE.md` record the branch policy: work happens on
  `main` only (the workflow's `bot/releases` pull request is the exception),
  and upstream links point at each Craft repository's `main`, never a tag.
- Release workflow: `gh pr view bot/releases` also matches the merged pull
  request for that branch, so the 2026-10-14 run edited the merged #1 instead
  of opening a new one and the refreshed pins never reached `main`. The
  refresh and merge jobs now look up an *open* pull request for
  `bot/releases` (`gh pr list --state open`) and create one when none exists.
- Wording: the architecture and acceptance docs and the READMEs reject a
  "gateway" server where they used to say "thirteenth"; counts, the diagram,
  the app table (English, German, Turkish) and the GitHub description name
  thirteen apps. `docs/verification.md` records that FigCraft is
  source-reviewed and pinned but not executed; the twelve-app evidence from
  1.1.0 to 1.3.2 is unchanged.

## 1.3.2 — 2026-10-12

- Archived probe evidence gets a name that is never reused
  (`evidence/archive/<app>-<UTC stamp with microseconds>[-n].json`). The
  one-second stamp of 1.3.1 collided when `setup` ran twice within a second:
  Windows refused the rename and reported `promoted_unverified`, POSIX
  silently overwrote the earlier archive. Found by the 1.3.1 lifecycle tests
  on the Windows CI runners; no other behavior changes.

## 1.3.1 — 2026-10-12

Focused reliability and security hardening of the 1.3.0 lifecycle. No new
architecture: the same twelve stdio servers, Skill, SDK probe and
deterministic helpers.

- Interrupted promotion is now reconcilable. The recovery marker lives in
  `state/recovery/<app>.json`, outside staging, so the cleanup that follows a
  failure can no longer discard it. It records the candidate hash, the
  previous hash and pin, and is cleared only after the binary and the lock
  are seen to agree. The next run classifies the active binary as
  `consistent`, `completable` (lock rewritten from the marker), `reverted`
  (the replace never happened), `ambiguous` (matches neither; refused, nothing
  changed) or `corrupt` (marker unreadable; refused, marker kept), reports it
  under `recovery` and in `setup --list`, and `setup --remove` defers to that
  reconciliation first. Recovery never replaces the binary.
- Removal verifies the whole registration, not the command path: command,
  every argument, user scope and the host's own user-scope file
  (`config.toml` / `.claude.json`) must agree with what `setup` writes, the
  app must still be pinned, and the pinned binary must be owned or already
  gone. A same-name entry with other arguments or cwd/env, another scope, a
  text-only Claude entry whose arguments cannot be recovered, a missing pin or
  a modified binary keeps its registration, listed with the reason
  (`attention`, exit 1). A host CLI that is not on PATH is reported as not
  inspected, never guessed.
- `--replace` is recoverable. The old entry is removed only after it is known
  to be restorable exactly (user scope, structured arguments, no cwd/env);
  if adding the new one fails, the old one is re-added and verified. A
  restoration that also fails is reported as `registration_lost` with the
  exact `mcp add` command to run by hand. Entries that cannot be restored are
  refused before anything is removed.
- Evidence names the launch it describes. The staged probe writes
  `evidence/<app>-candidate.json` and that file is never renamed; after
  promotion the active launch is preflighted and probed again, and only that
  report becomes `evidence/<app>.json`, so `configure`'s fingerprint check
  compares like with like. A binary that passes as a candidate but fails at
  its active path is reported as `promoted_unverified` and not registered.
- The daily release workflow verifies strictly: `scripts/check_bundles.py`
  requires a Sigstore bundle for every pinned archive before the Linux,
  Windows and macOS runners run `setup` without `--trust-upstream-sums`.
  `make check` enforces that order and the absence of the flag.

## 1.3.0 — 2026-10-12

Reliability and safety fixes for `setup`, the signature store and `doctor`.
No new architecture: the same twelve stdio servers, Skill, SDK probe and
deterministic helpers.

- `setup --remove --dry-run` previously ignored `--dry-run` and removed for
  real. It is now a read-only preview (`would unregister`, `would delete`,
  `would drop`, `would archive`), and contradictory flag combinations
  (`--remove` with `--upgrade`/`--replace`/`--skip-probe`/
  `--trust-upstream-sums`/`--acknowledge-unconfined`, `--list` with anything)
  are refused before any side effect.
- Removal proves ownership first: a binary is deleted only when it is a plain,
  unlinked file at the managed path whose SHA-256 equals the lock entry; a
  registration is unregistered only when its command is that managed path.
  Anything else is kept and reported with its reason (report `attention`,
  exit 1). There is no force flag.
- Upgrades are staged: download, checksum, provenance, preflight and the
  official-SDK probe all run against a candidate in
  `state/staging/<app>/`; promotion (atomic replace), the lock rewrite and
  registration happen only after they pass, so a failed upgrade leaves the
  previous binary, pin, evidence and registrations untouched. A marker makes
  the window between replace and lock rewrite recoverable on the next run.
  Identical bytes at a new commit only move the pin. A file at the install
  path the lock cannot vouch for is never overwritten, even with `--upgrade`.
  Apps without file roots need `--acknowledge-unconfined` before anything is
  downloaded (the candidate cannot be probed without it).
- Host registration is reported per host: a failing host no longer hides the
  others' results (`partially_registered`).
- Claude Code registrations: `claude mcp get` prints `Args:` joined by spaces,
  so argument boundaries cannot be recovered from text. For user scope the
  structured entry in `.claude.json` is used; otherwise the whole `Args:` line
  is compared, never split. Output that names no command marks the
  registration as present but unreadable, and it is never modified. Codex
  JSON that fails to parse is treated the same way.
- `doctor` now also reads the Claude Code user scope
  (`$CLAUDE_CONFIG_DIR/.claude.json`, the scope `setup` writes), reports each
  scope's command only, and lists the scopes it inspected.
- Signature rotation: the daily job loaded the previous store with the strict
  runtime validator, so the first manifest advance after bundles existed on
  `main` would have failed before pruning. The previous store is now shape-
  and signer-checked, stale entries (unpinned archives, moved hashes) are
  dropped, missing ones are signed, and the complete store is strictly
  validated and published by atomic replace; any failure leaves the old file
  untouched. Malformed bundles and signer drift still fail.
- Tests: 194 offline tests, including removal previews and ownership refusals,
  failed-upgrade preservation, interrupted-promotion recovery, Claude
  parsing with paths containing spaces, doctor scopes and collisions, and
  signature rotation with injected downloads and a fake signer.

## 1.2.2 — 2026-10-12

Documentation release; no code change.

- German and Turkish READMEs (`README.DE.md`, `README.TR.md`), linked from the
  English one and checked by `make check`; English stays canonical.
- README: the two-step update (plugin, then `setup --list` /
  `setup --all --upgrade`), the remove order (`setup --remove --all` before
  `plugin uninstall`), the verified plugin cache path, and a "Where things
  live" table for the plugin, CLIs, private state, workspace and host
  registrations on macOS/Linux and Windows.
- `make github-push` pulls with rebase onto `origin/main` and re-checks the
  generated plugin before pushing, because the daily workflow merges into
  `main` on its own; `make github-pull` rebases instead of refusing.
- Verification report: first local Sigstore verification with cosign.

## 1.2.1 — 2026-10-12

Fixes the first run of the daily release workflow, which failed in its test
step, and the main CI matrix on Linux and Windows.

- The archive member `setup` extracts is now named for the archive's platform
  (`<app>-cli.exe` only inside Windows zips) while the installed file is named
  for the running OS; the tests that simulate other platforms relied on that
  distinction and failed on Windows runners. No change for real installs.
- Tests: the CLI dry-run test accepted only macOS; doctor and setup tests
  created `<app>-cli` without `.exe`, compared paths without it and read
  recorded state from `~/.local` on Windows.
- A doctor test hard-coded CADCraft's manifest tag, so the first genuine
  upstream release (CADCraft 0.6.2) failed the workflow's test step right
  after the refresh; tests now read expected versions from the manifest.
- Documentation pass: README, operations, security, architecture, contributing
  and the plugin README now describe install, update (`setup --list`,
  `--upgrade`), re-registration (`--replace`) and removal (`--remove`) as the
  code behaves, say that all twelve apps have been verified on three OSes, and
  point at `config/releases.json` instead of a release table that went stale.
- Documented the three repository settings the daily workflow needs to run
  hands-off (Actions may open pull requests, approval policy for new-to-GitHub
  accounts only, `STORYTOLD_AUTO_MERGE`); PR creation is now non-fatal.
- The workflow's first run had already refreshed the manifest (WordCraft
  0.6.1) and signed all 36 archives keyless before the test step stopped it,
  so extraction against the real macOS, Linux and Windows archives is
  confirmed; that run's signatures were discarded with the runner and are
  regenerated on the next run.

## 1.2.0 — 2026-10-12

`setup` now covers Linux x86_64 and Windows x64, and the release pins refresh
themselves daily.

- Platform support: the manifest pins one archive per platform (macOS CLI zip,
  Linux tarball, Windows portable zip); `setup` extracts exactly the one
  `<app>-cli` from zip or tar.gz, uses per-OS paths
  (`%LOCALAPPDATA%\Storytold` on Windows, `$XDG_STATE_HOME` on Linux), the
  venv's `Scripts\python.exe`, and runs `.cmd` host shims through `cmd.exe`.
- Provenance: upstream does not code-sign Linux or Windows builds, so the new
  daily workflow signs every pinned CLI keyless with Sigstore cosign under its
  own GitHub OIDC identity and commits the bundles to `config/signatures.json`;
  on Linux and Windows `setup` requires that bundle and `cosign verify-blob`
  (`--trust-upstream-sums` to proceed on the manifest and `SHA256SUMS.txt`
  alone, recorded in the lock); macOS keeps Apple notarization and verifies the
  bundle too when cosign is present.
- `.github/workflows/releases.yml`: daily `refresh_releases.py` +
  `sign_releases.py`, plugin rebuild, checks, tests, a real `setup` on Linux,
  Windows and macOS runners, and one pull request on `bot/releases`; optional
  auto-merge via the `STORYTOLD_AUTO_MERGE` repository variable. Actions are
  commit-pinned, credentials are not persisted, only `github.token` is used.
- Manifest schema 2 with a `signers` block (Apple team, Sigstore identity and
  issuer); `make check` validates the manifest, the signature store and the
  workflow's permission rules.
- Refreshed pins: VectorCraft 0.10.0, PdfCraft 0.7.1, SoundCraft 0.6.1.
- Tests: 169 offline tests, including the setup flow on three simulated
  platforms.

## 1.1.0 — 2026-10-12

One command now takes a plugin user from "tools aren't connected" to twelve
registered native servers on macOS.

- `storytold.py setup --app <app> | --all [--acknowledge-unconfined]`: downloads
  the CLI release pinned in the new reviewed manifest `config/releases.json`,
  verifies the archive against the manifest and the release's `SHA256SUMS.txt`,
  requires Apple notarization by the ArtCraft team, installs to
  `~/.local/opt/craft/bin`, pins the hash in the private lock, runs `preflight`
  and the official-SDK probe (initialize, tools/list, one read-only call), and
  registers the server with `codex mcp add` / `claude mcp add --scope user`.
  Downloads are limited to GitHub release hosts; one registration per name;
  `--dry-run`, `--list`, `--upgrade`, `--replace`, `--skip-probe`, `--remove`.
  macOS only in this release; Windows/Linux installers already ship the CLI.
- Apps without file roots are installed but registered only with
  `--acknowledge-unconfined`, matching the existing preflight policy.
- `config/releases.json` pins all twelve latest releases (tag, commit, zip
  hash, size, smoke tool); `make refresh-releases` regenerates it for review
  and `make check` enforces its shape. Chosen paths are recorded in
  `~/.local/state/storytold/setup.json`, so `preflight`, `probe`, `configure`
  and `doctor` need no exported variables afterwards.
- `doctor` prints the exact `setup` command per missing app plus manifest and
  pinned versions; the `craft` Skill proposes that command, runs it only after
  the user agrees in chat, and never installs anything unasked.
- `storytold.py` explains the Python 3.11 requirement instead of failing with
  a syntax error on macOS system Python.
- Tests: 159 offline tests (setup flow with injected network, macOS tools and
  host CLIs; manifest rules; recorded state).

## 1.0.1 — 2026-10-12

Fixes "PhotoCraft's native tools aren't connected / `photocraft-cli` isn't on
PATH" after installing the plugin and the desktop apps.

- Root cause, now documented: each MCP server is the app's `<app>-cli`, and on
  macOS the ArtCraft Launcher and `.dmg` install only the `.app`. The CLI is the
  separate `<app>-cli-<version>-macos-universal.zip` release asset (Windows
  MSI/portable ZIP and Linux `.deb`/`.rpm` include it), and it must also be
  registered with the host. Operations section 0 lists the asset and tag commit
  for all twelve apps' latest releases, with download, checksum, notarization
  and install steps; the README setup steps start there.
- All twelve app cards were rechecked against each app's latest release tag
  (CLI parser, MCP docs, packaging) and now link docs pinned to that tag.
  Corrections include: GridCraft refuses legacy `.xls` (XLSB/ODS import values
  only); FilmCraft 0.6.0 renders offline media silently as a slate and reports
  success; DeckCraft 0.5.0 now exposes PDF export options; CADCraft
  `inspect_drawing` returns up to 200 entities unless `entities` is false;
  VectorCraft batch steps undo individually; SoundCraft 0.5.0 ignores unknown
  `mcp` flags; PdfCraft in-place saves are incremental except after redaction.
  Each card lists its release's main MCP tools.
- WordCraft keeps no root flags in the catalog: upstream `main` adds
  `--automation-read-root`/`--automation-write-root`, but the 0.5.0 CLI rejects
  them. All other catalog launch flags are accepted by the released CLIs.
- The `craft` Skill's missing-server report now names the fix (install the CLI
  asset, register it, start a new session) instead of only stating the gap.
- All twelve app cards state where the CLI comes from.
- `storytold.py doctor` adds a read-only `connections` report: per app, the
  desktop app, a CLI in `CRAFT_BIN_DIR`/PATH, Codex (`$CODEX_HOME`, `./.codex`)
  and Claude project registrations, whether the registered command exists, and
  the next step. Nothing is executed or edited.
- Codex registration guidance covers `~/.codex/config.toml` as well as a
  trusted project's `.codex/config.toml`, with backup and new-session steps.
- First native evidence: PhotoCraft 0.7.0 passed initialize, discovery and a
  read-only `doc_inspect` smoke call on macOS arm64; see `docs/verification.md`.

## 1.0.0 — 2026-10-12

First public release of devsolux/storytold, installable from GitHub as
`storytold@devsolux-storytold` in Claude Code and Codex. Released under the MIT
License.

- One `craft` Skill (`/storytold:craft`), twelve source-linked app cards, and
  single-app and file-handoff playbooks.
- Deterministic helpers: binary inventory and preflight without execution,
  private working-copy staging, limited artifact checks, an optional official
  MCP SDK 2.3.0 probe, and evidence-bound local Claude/Codex config generation.
- Guarded, reproducible plugin and source packaging with marketplace identity,
  install-command and generated-file ownership checks.
- One portable root `plugin.json` carries the OpenAI/Codex metadata under
  `extensions.com.openai`; Claude Code reads `.claude-plugin/plugin.json`. No
  `.codex-plugin` compatibility overlay is shipped.
- File hashing reads raw bytes on every OS (binary mode on Windows); corrupt
  containers, including damaged compressed OOXML members, fail as validation
  errors rather than tracebacks.

The default runtime has inactive launch templates only; it never starts Craft
apps by itself. Native app and host acceptance gates (M0–M4) remain operator
steps; see `docs/verification.md` for what this release actually ran.
