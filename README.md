<img src="assets/icon.png" alt="Storytold icon: an open book with a bookmark" width="96" height="96">

# Storytold

**Local creative work. Native app engines. Verified file handoffs.**

A Claude Code and Codex plugin for the open-source ArtCraft **Craft App Suite**:
one `craft` Skill drives sixteen local, headless Craft MCP apps (photo, vector,
video, RAW, PDF, layout, spreadsheets, documents, slides, CAD, audio, motion,
interface design, procedural materials, 3D texture painting and 2D animation)
through staged copies and verified exports.

[![Latest release](https://img.shields.io/github/v/release/devsolux/storytold)](https://github.com/devsolux/storytold/releases/latest)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**English** · [Deutsch](README.DE.md) · [Türkçe](README.TR.md)

> **Thank you, ArtCraft team!** Storytold is built on the Craft App Suite, which
> the [ArtCraft](https://getartcraft.com/) team released as free, open-source
> software: sixteen creative apps, each written from scratch. We're grateful for
> their generosity. None of this integration would exist without their work.
>
> ❤️ **ArtCraft team** 💚

## Storytold Video Studio

[Storytold Video Studio](https://github.com/devsolux/storytold-video-studio) is the companion
project for video production. Your AI host (Claude Code, Codex and others)
directs the production: it turns a brief into an approved plan, then drives the
native Craft apps over direct MCP connections, with FilmCraft holding the
editable timeline and the final export. Video Studio adopts Storytold's reviewed
app catalog and launch rules, identifies each installed CLI by its SHA-256 and
verifies every file an app returns; it never installs or registers an app
itself. Install and register the apps you need with Storytold's `setup`, then
follow the Video Studio [quick start](https://github.com/devsolux/storytold-video-studio#quick-start).

## Contents

- [Overview](#overview)
- [Quick start](#quick-start)
- [Installation](#installation)
- [The Craft App Suite](#the-craft-app-suite)
- [Setting up the native apps](#setting-up-the-native-apps)
- [Updating and removing](#updating-and-removing)
- [Where things live](#where-things-live)
- [Working safely](#working-safely)
- [Development](#development)
- [Verification status](#verification-status)
- [Repository map](#repository-map)
- [License and affiliation](#license-and-affiliation)

## Overview

Storytold is Devsolux's local integration kit for the sixteen existing Craft
CLI MCP servers. One compact `craft` Skill guides the host; each app keeps its
own schemas, editing state, rendering and save semantics. Deterministic helpers
install and pin the CLIs on explicit command, stage files, generate
evidence-bound configuration and verify artifacts within stated limits.

```text
User + Claude Code / local Codex
           │  one craft Skill; native tool discovery and approvals
           ├── stdio ── PhotoCraft, VectorCraft, FilmCraft, LightCraft
           ├── stdio ── PdfCraft, EffectCraft, DesignCraft, GridCraft
           ├── stdio ── WordCraft, DeckCraft, CADCraft, SoundCraft
           └── stdio ── FigCraft, MaterialCraft, TextureCraft, AniCraft
                                │
                      native engines → durable files
```

**What it is**

- One instructional Skill, sixteen on-demand app cards and two workflow guides.
- Sixteen direct, native stdio MCP registrations, one per app and host.
- A standard-library Python CLI (`storytold.py`) that installs, verifies, pins,
  probes and registers the Craft CLIs, but only when you run it.

**What it is not**

- No gateway MCP server, daemon, router or second AI agent.
- No bundled binaries: installing the plugin adds guidance, the reviewed release
  manifest and inactive templates, never executables, permissions or running
  MCP processes.
- No remote ChatGPT connector. Local Codex support is an additive
  packaging and configuration adaptation.
- No OS sandbox. See [Working safely](#working-safely) and [SECURITY.md](SECURITY.md).

## Quick start

**1. Install the plugin** for your host:
[Claude Code](#claude-code), [Codex CLI](#codex-cli),
[Antigravity CLI](#antigravity-cli),
[DeepSeek Harness Desktop](#deepseek-harness-desktop) or
[another host](#other-hosts). [Installation](#installation) gives each host's
steps.

**2. Install the native apps.** From a clone, or from the installed plugin
directory (`<home>/plugins/cache/devsolux-storytold/storytold/<version>/` under
`~/.claude` or `~/.codex`), set up one app or all sixteen:

```bash
python3 storytold.py setup --app photocraft
```

```bash
python3 storytold.py setup --all --acknowledge-unconfined
```

**3. Start a new host session** and use the `craft` Skill: `/storytold:craft` in
Claude Code, `storytold:craft` from the Codex Skill picker, and elsewhere as
each host's subsection under [Installation](#installation) describes.

`python3 storytold.py doctor` reports, per app, the desktop app, CLI and host
registration it finds and prints the exact `setup` command for anything missing,
and the `setup --upgrade` command for an install behind its pin
(`registered_outdated`); the Skill offers the same command in chat when a server
is not connected.

## Installation

Storytold installs from the public repository
[devsolux/storytold](https://github.com/devsolux/storytold): plugin `storytold`,
marketplace `devsolux-storytold`, generated runtime `plugins/storytold/`. That
runtime is committed, so no host builds anything during installation. The hosts
below are listed in a fixed order; pick yours, none depends on another.
Installing the plugin adds the `craft` Skill, its references and the release
manifest, never Craft binaries, MCP servers or permissions. `setup` installs the
Craft CLIs and registers them with Claude Code and Codex only
([Setting up the native apps](#setting-up-the-native-apps)). The
[source ledger](docs/source-ledger.md) records each host's packaging and
installation sources.

### Claude Code

Needs the Claude Code CLI; `claude plugin validate --strict` last passed with
Claude Code 2.1.282. Claude Code takes **plugin@marketplace** and installs in
user scope:

```bash
claude plugin marketplace add https://github.com/devsolux/storytold
claude plugin install storytold@devsolux-storytold
```

Start a new session; the Skill is `/storytold:craft`. To update, then to remove:

```bash
claude plugin marketplace update devsolux-storytold
claude plugin update storytold@devsolux-storytold
```

```bash
claude plugin uninstall storytold@devsolux-storytold
```

From a source checkout, `make install-claude-local` installs the local
marketplace instead.

### Codex CLI

Needs a Codex CLI with `codex plugin` marketplaces. Codex also takes
**plugin@marketplace**:

```bash
codex plugin marketplace add devsolux/storytold
codex plugin add storytold@devsolux-storytold
```

Start a new session and pick `storytold:craft` in the Skill picker. Codex has no
`plugin update`: `marketplace upgrade` refreshes the Git snapshot and running
`plugin add` again installs the newer version from it. To update, then to
remove:

```bash
codex plugin marketplace upgrade devsolux-storytold
codex plugin add storytold@devsolux-storytold
```

```bash
codex plugin remove storytold@devsolux-storytold
```

From a source checkout, `make install-codex-local` installs the local
marketplace instead.

### Antigravity CLI

Needs Antigravity CLI 1.5.9 or later, the first CLI release that reads Agent
Plugins 1.0.0 packages; install it from
[Antigravity's getting started page](https://antigravity.google/docs/getting-started/?tab=cli).
Antigravity reads the portable `plugin.json`: its `$schema` selects Agent
Plugins semantics, and the Skill loads from `skills/craft/`. Storytold ships no
`.antigravity-plugin/` overlay, which would take precedence over that manifest.
`agy plugin install` takes a GitHub URL only when the plugin sits at the
repository root, and Storytold's sits in `plugins/storytold/`, so install from a
clone:

```bash
git clone https://github.com/devsolux/storytold.git
agy plugin validate --strict "$PWD/storytold/plugins/storytold"
agy plugin install "$PWD/storytold/plugins/storytold"
```

`--strict` fails on warnings as well as errors. Without an overlay there is no
shadowed manifest to warn about; whether Antigravity also warns about the other
hosts' files the plugin carries (`.claude-plugin/`, `.cursor-plugin/`,
`package.json`, `cordis.patch.yml`) is not documented, and the command has not
been run. `agy plugin validate` without `--strict` still fails on any error. The
plugin installs in user scope, in `~/.gemini/config/plugins/storytold/`;
`agy plugin list` shows it, and `agy plugin list --json` should report one
skill, `craft`, and no MCP server, agent, rule or hook. Antigravity lists the
plugin as `storytold`, without a logo: those were fields of the overlay, and the
portable manifest has none for them. Antigravity documents no update command:
pull the clone, run `agy plugin uninstall storytold`, and install again. From a
source checkout, `make install-antigravity-local` runs the same install. `setup`
does not register servers with Antigravity; add each one yourself with
`agy mcp add`, taking its command and arguments from
`config/portable.mcp.example.json` and the paths `setup --list` prints. No
Antigravity host has validated or loaded Storytold yet.

### DeepSeek Harness Desktop

[DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness) (DSH)
Desktop, from its
[releases page](https://github.com/deepseek-ai/deepseek-harness/releases),
installs plugins as npm *bundles* into its own `desktop` profile. The generated
`plugins/storytold/` is such a bundle: its `package.json` declares one patch
layer, `cordis.patch.yml`, which mounts the packaged `skills/` through DSH's own
filesystem skill provider. It holds no code, install scripts or dependencies. It
needs DSH 0.2.2-rc.5 or later, up to the 0.3.x releases (`engines.dsh` is
`>=0.2.2-rc.5 <0.4.0-0`); DSH refuses it on any other version. Every DSH release
so far is a GitHub pre-release; 0.3.0-rc.1 and 0.3.0-rc.2 were read in source.
The bundle attached to the 1.6.11 release still declares `<0.3.0-0`, so DSH 0.3.0
refuses it when it is added and skips it at startup; on DSH 0.3.0, build the
bundle from a clone as shown below.

Every [release](https://github.com/devsolux/storytold/releases/latest) since 1.6.11 carries the self-contained bundle,
`storytold-<version>-dsh.tgz`, and its checksum file. Download both into one
folder and check the tarball there:

```bash
shasum -a 256 -c storytold-<version>-dsh.tgz.sha256
```

`sha256sum -c` does the same on Linux. Or build the same bytes from a clone with
Python 3.11 or later; the last command prints the tarball's absolute path:

```bash
git clone https://github.com/devsolux/storytold.git
cd storytold
python3 scripts/build.py dsh
```

In Desktop, open **Plugins**, choose **Add plugin**, enter the tarball's absolute
path and install.
**Installed** then lists `storytold`, whose page shows one row,
`storytold-skills`; start a new session and check that the skill catalog lists
`craft`. To install without building, enter the absolute path of the clone's
`plugins/storytold` directory instead; DSH then links the clone, so keep it in
place.

Desktop's bundled `dsh` command manages the same profile, as Desktop's own
README documents: launch Desktop once, quit it fully, run
`dsh plugin --profile desktop add /absolute/path/to/storytold-<version>-dsh.tgz`
and reopen Desktop. To update, download or build the newer tarball, remove the
bundle and add the new tarball; DSH refuses to add a bundle that is already
installed. To remove it, uninstall `storytold` on the
**Plugins** page, or run `dsh plugin --profile desktop remove storytold` with
Desktop closed.

The bundle is installed per profile, and its provider reads only the package's
`skills/`, at the bundled rank: a project or user skill named `craft` in
`.dsh/skills/`, `.agents/skills/`, `~/.dsh/skills/` or `~/.agents/skills/` takes
precedence. In DSH 0.3.0, a session that runs its tools on a remote execution
host with host switching off sees no local skill root, this one included.
Opening this repository as a DSH workspace does not discover the Skill, which
lives in `skills/`. `setup` does not register the Craft MCP servers
with DSH, DSH enables no MCP server by default, and this bundle adds none. The
DSH CLI installs the same bundle into its own, separate profiles with
`dsh plugin --profile <profile> add <absolute path>`, after which
`dsh --profile <profile> --dump-config` shows its `storytold` layer (the dump
flags refuse the `desktop` profile). DSH 0.2.2-rc.5 and 0.3.0-rc.1 composed the
patch read-only; no DSH host has installed or loaded the bundle yet.

### Other hosts

**GitHub Copilot CLI** reads the same portable `plugin.json`, which takes
precedence over its other manifest locations, and the Claude catalog in
`.claude-plugin/marketplace.json`, so it also takes **plugin@marketplace**:

```bash
copilot plugin marketplace add devsolux/storytold
copilot plugin install storytold@devsolux-storytold
```

`copilot plugin list` shows it, `copilot plugin update storytold` updates it and
`copilot plugin uninstall storytold` removes it. These commands follow GitHub's
[CLI plugin reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference);
no Copilot CLI has run them.

**VS Code** with GitHub Copilot installs the same portable plugin from a folder,
in the Copilot harness, with agent plugins enabled (`chat.plugins.enabled`).
Clone the repository, run **Chat: Install Plugin from Source** from the Command
Palette and enter the absolute path of the clone's `plugins/storytold`. The
Plugins page then lists `storytold`; in a new Copilot session the Skill is
`/storytold:craft`. To remove it, open the plugin on the Plugins page and choose
**Uninstall**. VS Code's
[agent plugin documentation](https://code.visualstudio.com/docs/agent-customization/agent-plugins)
does not name the catalog files its marketplaces read, so no marketplace route is
given here, and whether a folder install is copied or linked is not documented.
The repository no longer ships `.vscode/settings.json`: its
`chat.agentSkillsLocations` mapping is deprecated and reached only VS Code's
Local harness, which is removed in February 2027. Not run in VS Code.

**Plugin ZIP.** Each GitHub release attaches `storytold-<version>-plugin.zip`
with its `.sha256` file, and `make dist` builds the same ZIP from a clone of that
release's commit, then reads it back. Unpacked, the ZIP is the `plugins/storytold`
folder itself, with both manifests at its root and no wrapping folder, so a host
that installs from a folder (Antigravity, VS Code) takes the unpacked folder in
place of the clone's `plugins/storytold`. Compare the checksum before unpacking.

**Cursor** keeps `.cursor-plugin/plugin.json` and
`.cursor-plugin/marketplace.json` unchanged, and **Windsurf** keeps
`.windsurf/rules/craft.md` and `.windsurf/workflows/craft.md`, which point a
checkout opened as the workspace at the same `craft` Skill. Their modernization
is blocked: Cursor's documentation addresses redirect to `docs.grok.com` and
Windsurf's to `docs.devin.ai`, so neither product's current format could be
read, and no Cursor or Windsurf host has loaded these files.

`setup` registers the Craft MCP servers with Claude Code and Codex only;
elsewhere, register a server yourself with `config/portable.mcp.example.json`
as the template.

`.gemini/` is not a plugin installation: it configures Gemini Code Assist
pull-request review for this repository and takes effect only where that GitHub
app is installed.

## The Craft App Suite

ArtCraft Launcher installs the **Craft App Suite**: free, open-source creative
tools from the [ArtCraft](https://getartcraft.com/) team, each written from
scratch in Rust and each able to stand on its own. The **File access** column
shows how Storytold launches each app's MCP server.

| | App | What it's for | File access | Code | Learn more |
|:-:|---|---|---|---|---|
| <img src="https://raw.githubusercontent.com/storytold/photocraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.photocraft.png" alt="" width="32" height="32"> | **PhotoCraft** | Image editing: layers, masks, type and real PSD files | Read/write roots | [GitHub](https://github.com/storytold/photocraft) | [Website](https://getartcraft.com/apps/photocraft) |
| <img src="https://raw.githubusercontent.com/storytold/vectorcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.vectorcraft.png" alt="" width="32" height="32"> | **VectorCraft** | Vector illustration | Read/write roots | [GitHub](https://github.com/storytold/vectorcraft) | [Website](https://getartcraft.com/apps/vectorcraft) |
| <img src="https://raw.githubusercontent.com/storytold/filmcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.filmcraft.png" alt="" width="32" height="32"> | **FilmCraft** | Video editing, color and sound | User-wide | [GitHub](https://github.com/storytold/filmcraft) | [Website](https://getartcraft.com/apps/filmcraft) |
| <img src="https://raw.githubusercontent.com/storytold/lightcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.lightcraft.png" alt="" width="32" height="32"> | **LightCraft** | Photo library and raw development | User-wide | [GitHub](https://github.com/storytold/lightcraft) | [Website](https://getartcraft.com/apps/lightcraft) |
| <img src="https://raw.githubusercontent.com/storytold/pdfcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.pdfcraft.png" alt="" width="32" height="32"> | **PdfCraft** | Reading, organizing and protecting PDFs | Read/write roots | [GitHub](https://github.com/storytold/pdfcraft) | [Website](https://getartcraft.com/apps/pdfcraft) |
| <img src="https://raw.githubusercontent.com/storytold/effectcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.effectcraft.png" alt="" width="32" height="32"> | **EffectCraft** | Motion graphics and visual effects | Read/write roots | [GitHub](https://github.com/storytold/effectcraft) | [Website](https://getartcraft.com/apps/effectcraft) |
| <img src="https://raw.githubusercontent.com/storytold/designcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.designcraft.png" alt="" width="32" height="32"> | **DesignCraft** | Page layout and publishing | Read/write roots | [GitHub](https://github.com/storytold/designcraft) | [Website](https://getartcraft.com/apps/designcraft) |
| <img src="https://raw.githubusercontent.com/storytold/gridcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.gridcraft.png" alt="" width="32" height="32"> | **GridCraft** | Spreadsheets and data | User-wide | [GitHub](https://github.com/storytold/gridcraft) | [Website](https://getartcraft.com/apps/gridcraft) |
| <img src="https://raw.githubusercontent.com/storytold/wordcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.wordcraft.png" alt="" width="32" height="32"> | **WordCraft** | Word processing and documents | Read/write roots | [GitHub](https://github.com/storytold/wordcraft) | [Website](https://getartcraft.com/apps/wordcraft) |
| <img src="https://raw.githubusercontent.com/storytold/deckcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.deckcraft.png" alt="" width="32" height="32"> | **DeckCraft** | Presentations and slide decks | Read/write roots | [GitHub](https://github.com/storytold/deckcraft) | [Website](https://getartcraft.com/apps/deckcraft) |
| <img src="https://raw.githubusercontent.com/storytold/cadcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.cadcraft.png" alt="" width="32" height="32"> | **CADCraft** | Computer-aided design | User-wide | [GitHub](https://github.com/storytold/cadcraft) | [Website](https://getartcraft.com/apps/cadcraft) |
| <img src="https://raw.githubusercontent.com/storytold/soundcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.soundcraft.png" alt="" width="32" height="32"> | **SoundCraft** | Audio recording and editing | Read/write roots | [GitHub](https://github.com/storytold/soundcraft) | [Website](https://getartcraft.com/apps/soundcraft) |
| <img src="https://raw.githubusercontent.com/storytold/figcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.figcraft.png" alt="" width="32" height="32"> | **FigCraft** | Interface design and prototyping | Read/write roots | [GitHub](https://github.com/storytold/figcraft) | [Website](https://getartcraft.com/apps/figcraft) |
| <img src="https://raw.githubusercontent.com/storytold/materialcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.materialcraft.png" alt="" width="32" height="32"> | **MaterialCraft** | Procedural PBR materials as node graphs | Read/write roots | [GitHub](https://github.com/storytold/materialcraft) | [Website](https://getartcraft.com/apps/materialcraft) |
| <img src="https://raw.githubusercontent.com/storytold/texturecraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.texturecraft.png" alt="" width="32" height="32"> | **TextureCraft** | 3D texture painting, baking and PBR export | Read/write roots | [GitHub](https://github.com/storytold/texturecraft) | [Website](https://getartcraft.com/apps/texturecraft) |
| <img src="https://raw.githubusercontent.com/storytold/anicraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.anicraft.png" alt="" width="32" height="32"> | **AniCraft** | 2D vector animation: timelines, keyframes and tweens | Read/write roots | [GitHub](https://github.com/storytold/anicraft) | [Website](https://getartcraft.com/apps/anicraft) |

- **Read/write roots** (twelve apps): launched with native root flags that let
  them read the workspace and write only its `outputs/` directory. PdfCraft
  also keeps its single `--root` on the workspace; both apply. TextureCraft
  loading a `.mcraft` package starts `materialcraft-cli` outside those roots,
  and MaterialCraft opening a package reads the `.sbs` files it instances
  wherever they are. AniCraft's video export and import start `ffmpeg`
  outside the roots.
- **User-wide** (four apps): launched without file-root flags, so they can
  read and write anything your OS user can. `setup` installs and registers
  them only with `--acknowledge-unconfined`; keep them for non-sensitive work
  or run them under OS isolation.

## Setting up the native apps

Each app's MCP server is its CLI, `<app>-cli`. Neither the plugin nor the
desktop app provides or registers it, so until it is set up the Skill correctly
reports that the app's native tools aren't connected. `setup` supports macOS
(universal), Linux x86_64 and Windows x64 and requires Python 3.11+.

### What `setup` does

For each selected app, `setup`:

1. Downloads the archive pinned for your platform in
   [`config/releases.json`](config/releases.json) (the macOS CLI zip, the Linux
   tarball or the Windows portable zip).
2. Checks it against that manifest **and** the release's own `SHA256SUMS.txt`,
   then extracts exactly the one `<app>-cli`.
3. Verifies provenance (see [Provenance](#provenance)).
4. Stages the candidate beside the active install and runs preflight plus the
   official MCP SDK probe against it: initialize, tools/list and one read-only
   call.
5. Promotes it only then, to `~/.local/opt/craft/bin` (or
   `%LOCALAPPDATA%\Storytold\craft\bin` on Windows), and pins the binary hash in
   a private lock.
6. Registers the server with every host CLI on PATH (`codex mcp add`,
   `claude mcp add --scope user`).

A candidate that fails any step leaves the previous binary, its pin and the
registrations untouched; an upgrade interrupted between the file replace and the
lock rewrite is reconciled by the next run. Re-running `setup` is idempotent: an
app whose installed binary matches its pin and the manifest is skipped, and a
matching registration is kept. Nothing runs unless you invoke it. Start a new
host session afterwards.

### Options

| Option | Effect |
|---|---|
| `--app <app>` / `--all` | Select one app (repeatable) or all sixteen. |
| `--acknowledge-unconfined` | Also install and register the four user-wide apps. Not evidence of isolation. |
| `--host {codex,claude}` | Register with the named host only (default: every host CLI on PATH); a named host that is not on PATH fails the run. |
| `--dry-run` | Preview what a real run would do per app (`keep`, `install`, `upgrade`, `skip` or `refuse`, a download only where one is needed, each registration) and whether it would pass (exit status 1 if not), or, with `--remove`, exactly what would be removed. Changes nothing. |
| `--list` | Show manifest, installed, pinned and registered state, and the paths in use. |
| `--upgrade` | Move an app whose pin changed to the manifest release. |
| `--replace` | Re-register a same-name server that points elsewhere; the old entry is restored if the new one cannot be added. |
| `--remove` | Unregister only the user-scope entries `setup` itself wrote (same command and arguments, app still pinned) and delete only a binary whose bytes match the lock and that no remaining registration launches, on any host; anything else is reported and left alone. |
| `--skip-probe` | Register without exercising the binary, and say so. |
| `--trust-upstream-sums` | Linux/Windows: proceed on the manifest and `SHA256SUMS.txt` when no Sigstore bundle or cosign is available; recorded in the lock. |

`python3 storytold.py setup --help` lists the remaining path and timeout
overrides. Other platforms, air-gapped machines and custom pins use the manual
chain in [operations](docs/operations.md): download, lock, `preflight`, `probe`,
`configure`, register.

### Provenance

On macOS the binary must be Apple-notarized by the ArtCraft team. Upstream does
not code-sign Linux or Windows builds, so the
[release workflow](.github/workflows/releases.yml) signs every pinned CLI keyless
with [Sigstore cosign](https://docs.sigstore.dev/) under its own GitHub identity
and commits the bundles to [`config/signatures.json`](config/signatures.json).
On Linux and Windows, `setup` verifies that bundle with `cosign verify-blob`
(install cosign first) before installing; macOS verifies it too when cosign is
present. Until a release has a bundle, or without cosign,
`--trust-upstream-sums` proceeds on the manifest and `SHA256SUMS.txt` alone and
says so in the lock.

### Release refresh on demand

`make github-run-workflow` starts the release workflow. It has no schedule, so
new Craft releases reach Storytold only when the operator runs it. The workflow
checks every app's latest release, rewrites the manifest, signs new CLIs,
rebuilds the plugin, runs the checks and the real `setup` on Linux, Windows and
macOS runners, and opens one pull request on `bot/releases` for review (set the
repository variable `STORYTOLD_AUTO_MERGE=true` to merge green runs
automatically). A run that moves a pin also bumps Storytold's patch version and
writes that release's changelog section; merging publishes the GitHub release
`v<version>` with the plugin ZIP, source ZIP and DeepSeek Harness tarball built
from the merged commit. Users receive the new pins with the next plugin update.

## Updating and removing

### Update

Updating takes two steps. First, update the plugin with your host's commands
under [Installation](#installation). A plugin update brings the Skill, docs and
the refreshed release manifest; it never touches installed CLIs or host
registrations, and the plugin directory now carries the new version number.

Second, move the Craft CLIs. `--list` shows which pins moved
(`manifest_commit_pinned: false`); `--all --upgrade` re-downloads only those
apps, verifies and re-probes them, and leaves registrations as they are:

```bash
python3 ~/.codex/plugins/cache/devsolux-storytold/storytold/<version>/storytold.py setup --list
```

```bash
python3 ~/.codex/plugins/cache/devsolux-storytold/storytold/<version>/storytold.py setup --all --upgrade --acknowledge-unconfined
```

When a release changes an app's launch arguments (WordCraft's root flags in
1.5.0, SoundCraft's in 1.5.2, and DeckCraft's, DesignCraft's, FigCraft's and
PdfCraft's in 1.5.4; `--headless` for FigCraft, PhotoCraft, TextureCraft,
WordCraft, MaterialCraft and LightCraft after 1.6.12), add `--replace` so the
differing registration is re-registered; without it `setup` reports the
difference and leaves it alone. SoundCraft honours its roots only from 0.7.0,
so an older installed SoundCraft is refused until `setup --app soundcraft
--upgrade --replace` moves it; the same holds for DeckCraft before 0.8.0,
DesignCraft before 0.9.0, FigCraft before 0.7.0 and PdfCraft before 0.9.0,
which refuse the flags, and for FigCraft before 0.19.0, PhotoCraft before
0.24.0, TextureCraft before 0.7.0, WordCraft before 0.20.2 and MaterialCraft
before 0.5.0, which refuse `--headless`. AniCraft before 0.3.0 ignores the root
flags as SoundCraft did, and an AniCraft newer than 0.3.0 may route plain `mcp`
to the open window, so only 0.3.0 is accepted until a reviewed catalog change
launches it with `--headless`. FilmCraft, PdfCraft, EffectCraft, GridCraft,
DesignCraft and CADCraft are held at their current pins for the same reason: a
newer release is refused until that change lands for them.

### Remove

```bash
python3 ~/.codex/plugins/cache/devsolux-storytold/storytold/<version>/storytold.py setup --remove --all
```

Then uninstall the plugin with your host's command under
[Installation](#installation). `setup --remove --all` first unregisters and
deletes the sixteen Storytold-managed CLIs and their pins. The workspace and its outputs stay, and so
does anything the lock cannot prove Storytold installed. Uninstalling the plugin
alone would leave the servers registered and running.

## Where things live

The plugin directory holds code, docs and the release manifest only. `setup`
keeps everything it installs outside it, so a plugin update or uninstall can
never delete, downgrade or swap a CLI, and one installed copy serves both hosts.
`python3 storytold.py setup --list` prints the paths in use.

| Where (macOS/Linux) | Windows | What | Written by |
|---|---|---|---|
| `~/.codex/plugins/cache/devsolux-storytold/storytold/<version>/`, same under `~/.claude` | same under `%USERPROFILE%` | The plugin: `craft` Skill, docs, `storytold.py`, `config/releases.json`, `config/signatures.json`. No binaries. | `codex plugin add` / `claude plugin install` |
| `~/.local/opt/craft/bin/` | `%LOCALAPPDATA%\Storytold\craft\bin\` | The sixteen Craft CLIs (`photocraft-cli` … `anicraft-cli`, 9–263 MB each, depending on the app and platform). Both hosts launch these, e.g. `…/cadcraft-cli mcp`. | `setup` |
| `~/.local/state/storytold/` (`$XDG_STATE_HOME/storytold` on Linux) | `%LOCALAPPDATA%\Storytold\state\` | Private state: `installations.lock.json` (pinned hashes), `evidence/` (probe receipts per app), `venv/` (official MCP SDK for the probe), `setup.json` (recorded paths). | `setup` |
| `~/storytold/` | `%USERPROFILE%\storytold\` | The workspace: `inputs/`, `outputs/` (exports land here), `receipts/`. | `setup` creates it; the apps fill `outputs/` |
| `~/.codex/config.toml` and `~/.claude.json` | same | One user-scope MCP registration per app and host, pointing at the absolute CLI path above. | `codex mcp add`, `claude mcp add --scope user`, run by `setup` |

The complete Unix launch templates under `config/` are examples only, not
active host configuration. Real config generation chooses `.exe` on native
Windows and emits concrete, validated paths rather than relying on environment
expansion behaving identically across hosts. Machine-specific configuration
stays out of packages.

## Working safely

Every task follows the same loop:

**Inspect → staged copy → native edit → preview → save/export → reopen/verify.**

- **App cards.** The [sixteen app cards](skills/craft/SKILL.md) describe
  app-specific pitfalls: VectorCraft headless selection, LightCraft library
  locks, PdfCraft explicit saves, DesignCraft UTF-8 byte offsets, GridCraft typed
  formulas, FigCraft page-unit coordinates, media timing and offline warnings.
  They are source-derived hints; the connected binary supplies the operative API.
- **Cross-app work.** Pass verified files, never another server's in-memory IDs.
  PhotoCraft can export a PNG for DesignCraft; DesignCraft can export a PDF for
  PdfCraft. If a stage fails, stop at the last verified artifact. No universal
  batch transaction, automatic write retry or hidden fallback is promised.
- **Confinement.** Root flags, the Skill, probe receipts and MCP configuration
  are not an OS sandbox, and other host shell and file tools need appropriate
  permissions too. Business use requires the local gates in
  [acceptance](docs/acceptance.md) and the controls in [SECURITY.md](SECURITY.md).

## Development

Python **3.11+** runs the core tools and tests; GNU Make is optional
convenience. The default checks and build need no third-party Python packages
and no network access.

```bash
make check
make test
make build
make verify-build
```

| Target | Purpose |
|---|---|
| `make help` | List every target; installs and starts nothing. |
| `make doctor` | Report installed capabilities without starting hosts or native apps. |
| `make check` | Validate source, links, identities, catalog, examples and inactive packaging. |
| `make test` | Run all core tests in an isolated source copy; no network or native binaries. |
| `make build` / `make verify-build` | Generate the shared plugin from allowlisted canonical files, then check it for drift. |
| `make dist` | Build the installable plugin ZIP, `dist/storytold-<version>-plugin.zip`, with a checksum, then read it back: byte for byte the committed plugin, both manifests at its root. |
| `make package` / `make source` | Create the deterministic plugin ZIP and the complete source ZIP, each with a checksum. |
| `make package-dsh` | Create the deterministic DeepSeek Harness bundle tarball, `dist/storytold-<version>-dsh.tgz`, with a checksum. |
| `make release` | Ordered checks, core tests and reproducible packaging; no publishing or native acceptance claim. |
| `make ci` | Local CI on this host: checks, core tests, plugin drift, the three packages and the SDK contract. |
| `make ci-linux` | The core suite and packages on Linux in Docker, without network, under Python 3.11 and 3.13. |
| `make security` | gitleaks over the git history, trivy over the tree and the probe lock, actionlint and zizmor over the release workflow. |
| `make audit` | `make ci`, `make ci-linux` and `make security` in order; `make github-release` runs it on the commit it tags. |
| `make hooks` | Install the git hooks: `make check`, `make verify-build` and gitleaks before each commit, `make ci` and `make security` before each push. |
| `make setup` / `make setup-probe` | Create a local `.venv`; then, as an explicit network opt-in, install the hash-locked official MCP SDK (`mcp==2.3.0`). |
| `make test-sdk` | Exercise the real SDK against a synthetic stdio fixture, not the Craft apps. |
| `make refresh-releases` / `make sign-releases` | The network steps the release workflow runs (signing needs cosign). |
| `make setup-confined` | Install, pin, probe and register the twelve root-confined apps on this machine. |
| `make clean` | Remove only marked `.build/` and `dist/`; workspaces and `.venv` stay. |

GitHub Actions runs only the on-demand release workflow: no workflow starts on
a branch push, pull request or schedule, and `make check` refuses one that
would. Continuous integration runs on the maintainer's machine instead, through
the targets above and the git hooks. The scanners (gitleaks, trivy, actionlint,
zizmor, pre-commit) and Docker are local tools these targets use but never
install. Windows is not covered locally: only the release workflow's verify job
runs `setup` there.

Builds and tests never commit, push or install; only the explicitly named
`make github-*` targets commit or push. The [Makefile](Makefile) lists every
target, and [CONTRIBUTING.md](CONTRIBUTING.md) describes the contribution rules.

## Verification status

The offline core suite, the official MCP SDK contract test, strict Claude
manifest validation, and Claude Code and Codex installation with Skill
discovery have been run. `setup` has installed, probed and Sigstore-verified
the first fifteen Craft CLIs on macOS, Linux and Windows runners, and on a
developer Mac as well; AniCraft, added last, has passed `setup` and its probe once,
on macOS. That is
protocol-level evidence, not native acceptance:
the gates in [acceptance](docs/acceptance.md) remain the operator's to run. No
Antigravity, DeepSeek Harness, Cursor, Copilot, VS Code or Windsurf host has
loaded the plugin yet. The
[verification report](docs/verification.md) separates what was executed for
each release from documentary evidence.

## Repository map

| Path | Responsibility |
|---|---|
| `skills/craft/` | One instructional Skill, sixteen app cards and two workflows |
| `config/` | Reviewed launch catalog, release manifest and Sigstore bundle store, inactive templates, example lock and env |
| `storytold_tools/`, `storytold.py` | Deterministic CLI and optional short-lived SDK probe |
| `scripts/`, `Makefile`, `.pre-commit-config.yaml` | Offline checks, tests, guarded builds and packaging; the local CI, security and git-hook gates |
| `tests/` | Core regression tests, synthetic SDK fixture, native acceptance scenarios |
| `docs/` | Architecture, operations, acceptance, sources and verification |
| `plugins/storytold/` | Generated shared runtime and DeepSeek Harness bundle, with the portable, Claude and Cursor manifests; never edit it directly |
| `.claude-plugin/`, `.agents/plugins/`, `.cursor-plugin/` | Claude Code (also read by Copilot CLI), Codex and Cursor marketplaces for that one runtime |
| `.windsurf/`, `.gemini/` | Windsurf workspace pointers to the `craft` Skill; pull-request review settings |
| `packaging/` | Version, file allowlists, the plugin README template and the pinned Agent Plugins schema |
| `.github/workflows/` | The on-demand release refresh, signing and three-OS verification; no CI workflow |

[Architecture](docs/architecture.md) records why the native plan takes
precedence over the older gateway reference and which component owns what.

## License and affiliation

Released under the [MIT License](LICENSE). Native apps, SDKs, fonts and media are
not bundled and keep their own licenses; see the
[license notice](LICENSE-NOTICE.md).

Storytold is a Devsolux integration. No affiliation with or endorsement by the
upstream `storytold` organization, Anthropic or OpenAI is asserted.
