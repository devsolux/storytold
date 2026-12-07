# Architecture decisions and responsibility boundaries

## ADR-001 — direct native MCP is authoritative

The supplied **Claude Code × Craft Apps (Local Native MCP) Project Plan** is the
implementation plan and explicitly rejects an additional gateway server, MCP
proxy and secondary agent. The older **Crafting Apps CLI and MCP Integration
Reference** proposes a remote-capable gateway. These two architecture decisions conflict.
This project follows the native plan; the reference supplies app-specific facts,
not its gateway/session/HTTP design. Both originals are preserved unchanged in
[sources](sources/README.md). Their runtime claims were not locally tested.
The plan enumerates the twelve apps that existed when it was written;
FigCraft, released upstream afterwards, is integrated the same way as a
thirteenth catalog entry with its own stdio server, not as an exception to
the architecture. MaterialCraft and TextureCraft are the fourteenth and fifteenth
on the same terms.

Not every Craft repository is a catalog candidate. An entry needs a released
`<app>-cli` with a headless stdio `mcp` server and all three platform archives
behind `SHA256SUMS.txt`, and it must fit this ADR. Craft Anything has the CLI and
the server but is left out by decision: it is a reverse-engineering and rebuild
engine of 314 tools rather than a document app, has no file roots, can run target
code and drive a coding agent (the secondary agent AGENTS.md rules out), and
registers itself with `craft-anything-cli setup`. The ArtCraft desktop app and the
ArtCraft Launcher ship no MCP CLI; AniCraft, ArtCraft-X and CraftHub have no release.

## ADR-002 — marketplace distribution, not a new runtime layer

Storytold is distributed from devsolux/storytold through Claude Code and Codex
marketplaces, which covers the plan's M4 distribution need. Native/host M0–M4
acceptance remains an operator gate. Local Codex configuration is an additive
adapter; remote ChatGPT, cloud execution and live GUI mode remain out of scope.
No interpretation of a marketplace requirement creates a gateway need.

The generated plugin carries six manifests built from `packaging/project.json`,
with one identity, version and description:
`.claude-plugin/plugin.json` for Claude Code, a portable root `plugin.json`
whose `extensions.com.openai` object holds the Codex/OpenAI presentation, the same
bytes at `.plugin/plugin.json`, where GitHub Copilot CLI looks,
`.cursor-plugin/plugin.json`, which names only the shared `skills/` and the logo,
`.antigravity-plugin/plugin.json` and the DeepSeek Harness `package.json`.
The extension replaces the older `.codex-plugin/plugin.json` overlay, so the overlay
is not generated. The Claude, Codex (`.agents/plugins/`) and Cursor marketplaces
point at the same `./plugins/storytold`, and no host gets a copy of the Skill.

Antigravity documents `.antigravity-plugin/plugin.json` as the manifest of a plugin
that also ships other tools' manifests, read before the root `plugin.json`. The
generated overlay adds only Antigravity's schema URL, `displayName` and `logo` to
the shared identity. Skills stay at the plugin root, so the overlay is the only
file in `.antigravity-plugin/`. This reverses the 1.6.9 decision to refuse the
overlay and use the root manifest as it is: with the overlay, the Storytold name
and logo reach Antigravity without a field its schema refuses in `plugin.json`.
The build still refuses a plugin-level `mcp_config.json` or `hooks.json`, and
`rules/`, `agents/`, `commands/` and `hooks/` folders, which Antigravity or
another host would load or activate without a manifest naming them.

DeepSeek Harness (DSH) installs npm bundles into a profile. The generated
`package.json` is private and has no `main`, `bin`, `scripts` or dependencies: it
declares `engines.dsh` and one patch layer, `cordis.patch.yml`. The patch inserts a
single row of DSH's own `@deepseek-ai/dsh-skill-filesystem` provider, with default
roots off, that reads the package's `skills/` at the rank DSH gives bundled skills,
below project and user skills. Its one `!!js` value resolves the package's own
directory from the profile, so the row works where the package manager links or
copies it. It adds no MCP server, hook, tool or setting, and toggles no other row.
`scripts/build.py dsh` packs the committed runtime as one deterministic npm
tarball for Desktop's **Add plugin** field; every release carries it, with the
plugin and source ZIPs and their checksums. The release workflow builds them in
a read-only job from the merged commit, and the job holding the write token only
checks their checksums and attaches them as it creates the release. Workspace `.dsh/skills` or
`.agents/skills` links were not added: a symlinked Skill would lose the
plugin-root `storytold.py`, `config/` and `docs/` its instructions name.

Hosts that read instructions from an open workspace instead of an installed
plugin get thin pointers in the source tree: `.vscode/settings.json` maps
`skills/` for GitHub Copilot in VS Code, and `.windsurf/rules/craft.md` and
`.windsurf/workflows/craft.md` send Windsurf to `skills/craft/SKILL.md`. They
apply only while this checkout is the open workspace, register no MCP server and
pre-approve nothing; `setup` still registers servers with Claude Code and Codex
only. `.gemini/` configures Gemini Code Assist pull-request review and ships
nowhere. The structure follows
[google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model);
the [source ledger](source-ledger.md) records what was and was not verified.
The plugin's icon lives in these manifests: `icon` in the Claude manifest, for
Anthropic's directory, and `composerIcon`, `logo` and `brandColor` in the extension.
The root manifest has no top-level icon field, and MCP's own `icons` belong to a
server's `Implementation`, which this project does not have.

The default distributed plugin deliberately contains no active `.mcp.json` or
`mcp.json`. Its source-derived examples remain `*.example.json`. Without the real
binaries, emitting an automatically activated launch config would contradict the
plan's Phase-0 warning. `configure` creates operator-requested local config only
after matching executable pins and native discovery plus a smoke-call receipt.
`setup` is the one-command form of the same chain: it installs the reviewed
release pinned in `config/releases.json`, verifies provenance, pins, runs
preflight and the probe, and registers through the host's own CLI, all on an
explicit operator command. Both create a testable candidate, not an assertion
that M0–M3 passed. The native review checklist still owns
headless/isolation/fidelity evidence.

## Ownership

| Component | Owns | Does not own |
|---|---|---|
| Host + operator | Intent, native selection, process lifecycle, approvals | Engine commands, filesystem truth |
| `craft` Skill | Workflow and on-demand guidance | Authorization, background execution, command catalogs |
| Native MCP/apps | Tool schemas, state, edits, save, export | Cross-app transactions or user approvals |
| Catalog/config helpers | Fixed headless launch candidates and host syntax | Tool semantics or running a service |
| Preflight | Local paths, workspace identity, platform and binary-hash equality | Publisher authenticity, app behavior, sandboxing |
| SDK probe | Bounded discovery and one approved conformance call | Normal host orchestration, mutation retry, production routing |
| Workspace helpers | Safe copies, no-clobber receipts, limited file checks | Rendering, editing or OS isolation |
| OS/host permissions | Actual access controls and user approval | Inferences from prompt text |
| Builder | One canonical runtime, generated manifests and archives | Installation, enablement or publishing |
| `setup` | On explicit command: download, verification, pin, probe, user-scope registration via host CLIs | Choosing versions silently, running unasked, OS isolation, editing host files itself |
| Release workflow | Manifest refresh every third day, keyless signing of pinned CLIs, three-OS verify, one reviewable pull request | Changing users' machines, bypassing a red verify matrix |

Probe fingerprints bind catalog entry, binary, source pin, workspace id, paths,
arguments, platform and working directory. Configuration rejects stale, synthetic,
future-dated, incomplete, mismatched or failed probe evidence. Receipts are local
consistency data, not signatures and not permissions. A user who controls the
files can edit them; no security claim depends on their authenticity.

## Upstream/downstream continuity

Approved product or business decisions arrive as intent and constraints; the
Skill uses them to guide native artifact work rather than repeating research.
Changes to native engines or to this integration are ordinary software changes
made in their own repositories with their own tests; Storytold does not embed a
software-engineering workflow. Native files remain the cross-app interface, with
one owner per transformation and no secondary model.

## Deliberate limits

No native binaries, vendored SDK, full static registries, MCPB, gateway, agent
router, queue, database, daemon, live bridge, hidden approval allowlist, or
file-level host configuration merger (registration goes through `codex mcp
add` / `claude mcp add`). The release workflow updates the repository's pins; a
user's machine changes only when the operator runs `setup --upgrade`. No preflight wrapper runs on
every host tool call: once configured, the host launches native binaries directly.
Re-run preflight before sessions and after changes; use OS ownership/permissions
for continuous enforcement. A hash check cannot prevent replacement after it.
