# Storytold review style guide

Review changed lines only, and only for high-severity defects in correctness,
security, packaging or source provenance. [AGENTS.md](../AGENTS.md) is the
authority on repository rules; this guide names what to look for, not new rules.

## Flag

- A hand edit under `plugins/storytold/` that `make build` would not produce from
  the source change in the same pull request.
- A hand edit to `config/releases.json` or `config/signatures.json` outside the
  release workflow's `bot/releases` pull request.
- An active `.mcp.json`, `mcp.json` or `.vscode/mcp.json`, a manifest with
  `mcpServers` or `hooks`, or Skill frontmatter with `allowed-tools`.
- A `.plugin/`, `.antigravity-plugin/` or `.codex-plugin/` manifest, a
  reverse-domain client folder in the plugin, or a `chat.agentSkillsLocations`
  setting: each shadows the portable `plugin.json` or uses a deprecated route.
- A Craft upstream link in an app card, the catalog or the docs that points at a
  release tag instead of the repository's main branch.
- A workflow action not pinned to a full commit SHA, a checkout that persists
  credentials, or `pull_request_target`.
- A Python file under `storytold_tools/`, `scripts/` or `tests/` missing from
  `packaging/files.json`.
- A test that reaches the network, launches a native Craft binary or writes host
  settings.

## Do not flag

- The committed generated runtime in `plugins/storytold/`.
- The missing `.codex-plugin/`: `plugin.json` carries `extensions.com.openai`.
- `$schema` in `plugin.json`, and the pinned schema under `packaging/schemas/`.
- Standard-library-only helpers; third-party packages are kept out on purpose.
- `make` targets that change host state; each is an explicit operator command.

## Comments

Open with one sentence that states the defect and one that states the fix. Add
a suggestion block only when committing it fixes the defect completely.
