# Storytold repository instructions

The native-MCP project plan in docs/sources is the architecture authority. The
older gateway reference supplies app facts only. Keep sixteen independent
native stdio servers (one per app in config/apps.json) and one instructional
craft Skill. No gateway, daemon, router, secondary agent, live GUI control, or
remote transport belongs in this project.

Git workflow: `main` only, one commit per logical change. There is no
development, feature or release branch and no worktree for repository changes:
commit directly to main, and push main only when the operator asks. One commit
holds one change that can be described in one subject line and reverted alone:
it passes the gates by itself and carries the plugins/storytold it regenerates,
and anything unrelated found along the way gets its own commit.
The release workflow's bot/releases pull request (when the operator runs it) is the one exception,
and it is merged into main on its own, so start with `git pull --ff-only origin
main` (or `make github-pull`) before reading or editing. Upstream references in
app cards, the catalog's documentation links and the docs point at each Craft
repository's main branch, never at a release tag or version number; release
pins belong only in config/releases.json and config/signatures.json, which the
workflow regenerates and nobody edits by hand. Signed release metadata
(scripts/publish_metadata.py, ADR-003 in docs/architecture.md) carries exactly those
two files after review: it is built only when docs/source-ledger.md names every pinned
tag with its commit, it may never carry launch arguments, origins, signers or a new
smoke tool, and publishing a document is an operator decision like a release.

A merged pin move is not finished until each moved app is rechecked at its new
tag: the CLI's `mcp` parser, MCP docs and tool definitions, the smoke tool,
packaging and release assets. Update the card (its recheck date included) and
record the findings, including "card unchanged", in docs/source-ledger.md. A
change to an app's launch arguments or confinement in config/apps.json is a
reviewed catalog change: source review plus a local `preflight` and `probe` of
the pinned binary, and because it changes the registration `setup` writes,
existing installs re-register with `setup --app <app> --upgrade --replace`.
Every launch stays out of the person's open app window: when a new pin's `mcp`
gains that route (`--when-closed`, the suite's AI-MCP flag), the same reviewed
change adds `--headless` to its launch and the release that takes the flag to
`HEADLESS_SINCE` in storytold_tools/catalog.py, and drops the app from
`WINDOWLESS_THROUGH`, which holds an app whose main branch already has the route
at its last reviewed release (`preflight`, the release refresh and `make check`
refuse a newer pin); `make check` refuses a card that documents `--when-closed`
for an app launched without `--headless`. A new app launched without
`--headless` is either held there or reviewed as keeping its launch headless.

Read relevant source, configuration, and tests before editing. Canonical sources
are skills/, config/, storytold_tools/, scripts/, and docs/. plugins/storytold/
is generated; never edit it directly. Version belongs in packaging/project.json.
The build emits .claude-plugin/plugin.json and a portable root plugin.json whose
extensions.com.openai replaces any .codex-plugin overlay; do not add one back.
Keep English as the canonical language of code and docs (README.DE.md and
README.TR.md follow README.md), current source provenance, and explicit
verification limits.

The default plugin contains guidance and inactive templates. Creating real MCP
configuration requires local pinned executables and matching discovery evidence.
Do not auto-install native apps, launch real binaries during offline tests, write
host settings, grant permissions, publish, commit, or deploy implicitly. Explicit
operator commands may create a dedicated workspace or new config file, never
silently replace user data. Installation, activation, execution, and verification
are distinct. Tests and hashes are not authorization or proof of OS confinement.

Prefer the standard library for deterministic helpers. The optional short-lived
probe uses the official Python MCP client SDK, not a custom MCP implementation.
Do not copy native command registries or reimplement rendering/document engines.
Run make check, make test, make build, and make verify-build after changes. Keep
native-host acceptance separate from offline/synthetic test results. Build input
allowlists and generated-file ownership checks must preserve unexpected edits.
CI runs locally (make ci, make ci-linux, make security, make audit and the git
hooks from make hooks): GitHub Actions runs only the on-demand release
workflow, no workflow may start on a branch push, pull request or schedule, and
no Dependabot configuration belongs here; make check refuses either.
Commit the regenerated plugins/storytold together with the source change that
produced it; public installs read it from main.

A release bumps packaging/project.json and updates CHANGELOG.md,
docs/verification.md and docs/source-ledger.md together, then passes make
release, make test-sdk and, with the Claude CLI installed, make host-validate.
Pushing main, the lightweight `v<version>` tag and the GitHub release happen
only when the operator asks, never as a side effect of a commit. The tag and
release go through `make github-release`, which publishes only the clean, pushed
main commit after `make audit` passed on it, with the plugin ZIP, source ZIP and
DeepSeek Harness tarball built at that commit. The one automated release is the
workflow's own: a refresh run that moves a pin bumps the patch version with
scripts/bump_release.py in its pull request, its merge job merges it, and its
release job tags the squash commit `v<version>` and publishes that release from
the changelog section the run wrote, with the same three files that a read-only
job built from that commit. The moved cards' recheck and its record in
docs/source-ledger.md and docs/verification.md remain the operator's work.
