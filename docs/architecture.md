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
the architecture. MaterialCraft and TextureCraft are the fourteenth and fifteenth,
and AniCraft the sixteenth, on the same terms.

Not every Craft repository is a catalog candidate. An entry needs a released
`<app>-cli` with a headless stdio `mcp` server and all three platform archives
behind `SHA256SUMS.txt`, and it must fit this ADR. Craft Anything has the CLI and
the server but is left out by decision, rechecked at v0.7.0: it is a
reverse-engineering and rebuild engine of more than 300 tools rather than a document
app, has no file roots, can run target code and drive a coding agent (the secondary
agent AGENTS.md rules out), re-exposes configured plug-in MCP servers as its own
tools (a gateway), and registers itself with `craft-anything-cli setup`; its
`--restricted` mode still reads any path, starts analysis processes and changes its
settings. The ArtCraft desktop app and the ArtCraft Launcher ship no MCP CLI;
ArtCraft-X and CraftHub have no release.

The catalog's provenance chain trusts the `storytold` organization's releases and
its Apple notarization team. Craft-named apps from other publishers were reviewed
against the same entry requirements and none meets them, so the manifest does not
grow per-publisher repositories or signers for them: SolidCraft (Tangency Labs)
has `mcp --headless`, but its desktop app writes a `solidcraft` registration that
bridges to the open window into Claude Code's and Codex's user files on every start,
its one `--allow-path` scope grants read, write and delete and is not a security
boundary by the publisher's own statement, its macOS CLI is per architecture and its
signing team is unpublished; MailCraft (UCS Labs) has a windowless `mcp` with a native
send/delete gate, but its macOS CLI is not notarized, so it cannot pass the macOS
chain without weakening it; NoteCraft (AlienTech) has no file roots, ignores unknown
`mcp` flags, and always loads and rewrites the person's own NoteCraft settings. The
[source ledger](source-ledger.md) records each review and what upstream would need to
change.

## ADR-002 — marketplace distribution, not a new runtime layer

Storytold is distributed from devsolux/storytold through Claude Code and Codex
marketplaces, which covers the plan's M4 distribution need. Native/host M0–M4
acceptance remains an operator gate. Local Codex configuration is an additive
adapter; remote ChatGPT, cloud execution and live GUI mode remain out of scope.
No interpretation of a marketplace requirement creates a gateway need.

The generated plugin carries four manifests built from `packaging/project.json`,
with one identity, version and description. The portable root `plugin.json`
(Agent Plugins 1.0.0) is the one manifest Codex, Antigravity, GitHub Copilot CLI
and VS Code read; its `extensions.com.openai` object holds the Codex/OpenAI
presentation and replaces the older `.codex-plugin/plugin.json` overlay.
`.claude-plugin/plugin.json` serves Claude Code, which reads no portable manifest,
`.cursor-plugin/plugin.json` names only the shared `skills/` and the logo, and
`package.json` makes the directory a DeepSeek Harness bundle. The Claude, Codex
(`.agents/plugins/`) and Cursor marketplaces point at the same
`./plugins/storytold`; Copilot CLI reads the Claude one. No host gets a copy of
the Skill.

No copy or overlay shadows the portable manifest. The 1.6.11 overlay,
`.antigravity-plugin/plugin.json`, took precedence over `plugin.json` in
Antigravity only to show the Storytold display name and logo; since Antigravity
CLI 1.5.9 reads Agent Plugins 1.0.0 packages, it now takes the portable route
and lists the plugin as `storytold`. The `.plugin/plugin.json` copy is gone too:
Copilot CLI and VS Code list `.plugin/` as a legacy location and read the root
manifest first. The build refuses `.plugin/`, `.antigravity-plugin/` and
`.codex-plugin/`, and `scripts/check.py` validates `plugin.json` offline against
the official schema pinned in `packaging/schemas/`. A presentation field is not
reason enough to return to a native overlay; a capability the portable contract
cannot express would be, with its precedence tested. The build still refuses a
plugin-level `mcp_config.json` or `hooks.json`, `rules/`, `agents/`, `commands/`
and `hooks/` folders, and `scripts/check.py` a reverse-domain client folder such
as `com.github.copilot/`, which a host would load or activate without a manifest
naming them.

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

Windsurf reads instructions from an open workspace instead of an installed
plugin: `.windsurf/rules/craft.md` and `.windsurf/workflows/craft.md` send it to
`skills/craft/SKILL.md`. They apply only while this checkout is the open
workspace, register no MCP server and pre-approve nothing; `setup` still
registers servers with Claude Code and Codex only. Their modernization, like
Cursor's manifest, is blocked until either product's current documentation can
be read. VS Code no longer gets a workspace pointer: `chat.agentSkillsLocations`
is deprecated and served only its Local harness, and VS Code installs the
portable plugin instead. `.gemini/` configures Gemini Code Assist pull-request review and ships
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
| Release workflow | Manifest refresh on demand, keyless signing of pinned CLIs, three-OS verify, one reviewable pull request | Changing users' machines, bypassing a red verify matrix |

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
