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

## ADR-003 — release data refreshed apart from the software

**Status:** accepted in source on 2026-12-16; nothing publishes a document yet.

**Problem.** A pin lives in `config/releases.json`, inside the software. Moving one to a
newer, compatible upstream release meant a Storytold patch release, a plugin rebuild and
a plugin update on every machine, although the integration contract (launch arguments,
roots, smoke tool, version gates) had not changed.

**Decision.** Three lifecycles stay apart. The *software* (code, `config/apps.json`, the
version gates in `storytold_tools/catalog.py`, the signer identity) changes only with a
Storytold release. *Release data* (pins, archive hashes, Sigstore bundles, revocations) may
also arrive as one signed document, `storytold-release-metadata.json`, which
`scripts/publish_metadata.py` builds from the reviewed `config/releases.json` and
`config/signatures.json` and refuses to build while the source ledger does not name each
pinned tag with its commit. *Local state* (the lock, probe evidence, the accepted
document) stays in the operator's private setup folder.

An installed build adopts a document only on `setup --release-metadata FILE`, and
`storytold_tools/release_metadata.py` checks, in this order:

1. **Identity.** `cosign verify-blob` over a private copy of the exact bytes, with the
   bundle beside the file, against the identity and issuer the *bundled* manifest pins
   (the release workflow on `main`). The bytes are parsed only after that. Keys are
   Fulcio's ephemeral per-signature keys, so they rotate with every signature; the
   identity itself is the software's trust root and changes only with a Storytold release.
2. **Schema and policy.** The same validators as the bundled files; the app set, signers
   and every smoke tool must equal the build's, and every pin must pass `launchable`
   (`ROOTS_SINCE`, `HEADLESS_SINCE`, `WINDOWLESS_THROUGH`). A row has no field for
   arguments, origins or URLs (download URLs are built in code), so a document cannot
   lift a hold, add an app, widen roots or change the trust policy.
3. **Freshness.** Issued no earlier than the bundled manifest's review date, valid for at
   most 180 days (45 by default) and not expired.
4. **Rollback and replay.** The serial must exceed the accepted one; an equal serial only
   for the identical bytes.
5. **Revocation.** A document may list archive or binary SHA-256 values. It may not pin
   what it revokes. setup never downloads, keeps or restores a revoked artifact: a revoked
   installed binary is outdated (replaced only with `--upgrade`), and a failed upgrade
   probe does not roll back onto it. Revocations accumulate: a later document that pins
   an artifact an accepted one revoked is refused, and one that merely omits the
   revocation does not lift it. They also stay in force after a newer build bundles newer
   pins.

Accepted documents are stored under the run lock. Later runs read the stored copy (its
digest must match the recorded state, or setup and doctor refuse) until a newer document
arrives or a newer build bundles a later review. An expired accepted document stops
installs until a newer one is supplied: a frozen channel is not silently trusted, and
there is no silent fallback to older pins.

**Status reporting.** `doctor` stays passive (files only, no process, no host CLI). It
reports the release-data source and, per app, independent observations (executable,
trust, eligibility, registration, active version, connection, last probe and acceptance),
each with its freshness: `observed`, `cached`, `stale`, `failed`, `not_checked` or `unknown`.
A registration is not reported as a connection, and probe evidence is not reported as
workflow acceptance. `setup --list` asks each host CLI (`claude mcp get` health-checks,
so it may start a server) and is therefore not the passive view.

**Not chosen.** TUF would add delegated roles, threshold signing and root rotation. That
earns its cost when several parties sign or the root must rotate without a software
release. Here one workflow identity signs and the trust root ships with the software, so
Sigstore keyless signing plus serial, expiry and revocation covers rollback, freeze,
mix-and-match (one signed document) and compromise of the transport. No custom
cryptography, updater service, daemon or background check was added. Nothing fetches a
document: the operator supplies the file.

**Publication (proposal, not active).** The release workflow could run
`make release-metadata SIGN=1` after its verify jobs and attach the document and bundle
to a fixed release. That changes a live release channel, so it waits for the operator's
decision. Until then a document comes only from a maintainer who runs the target in the
signing workflow.

**Consequence.** A compatible upstream release that the existing contract can launch (a
newer SoundCraft, a newer root-and-headless PhotoCraft) needs only a review, a ledger
entry and a signed document. A held app, a new flag, a new smoke tool or a new app still
needs a software change. As of 2026-12-16 no real upstream candidate exists: every pin is
the newest published release, and the seven held apps' newer `main` branches are exactly
what the holds exclude. The adoption path is therefore proven with fixtures only
(`tests/test_release_metadata.py`); the real-upstream demonstration is pending.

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
