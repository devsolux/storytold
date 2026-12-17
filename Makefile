# Offline defaults; explicit operator targets for setup and installation.
SHELL := /bin/sh
.SHELLFLAGS := -eu -c
.DEFAULT_GOAL := help
.NOTPARALLEL:
PYTHON ?= $(if $(wildcard .venv/bin/python),$(CURDIR)/.venv/bin/python,python3)
export PYTHONDONTWRITEBYTECODE := 1
PLUGIN := storytold@devsolux-storytold
REPOSITORY := devsolux/storytold

.PHONY: help setup setup-probe lock-probe doctor refresh-releases sign-releases release-metadata setup-confined check lint test test-sdk build verify-build publish-check dist package package-dsh source release clean host-validate install-claude install-codex install-claude-local install-codex-local install-antigravity-local

help: ## Show maintenance targets; no tools installed or started
	@awk 'BEGIN {FS = ":.*## "} /^[a-zA-Z_-]+:.*## / {printf "  %-23s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

setup: ## Explicitly create a local .venv (core has no third-party dependencies)
	@if [ -L .venv ] || { [ -e .venv ] && [ ! -f .venv/pyvenv.cfg ]; }; then \
		echo 'Refusing to adopt an unrecognized or symlinked .venv' >&2; exit 1; fi
	python3 -m venv .venv

setup-probe: setup ## Explicit network opt-in: install the reviewed optional MCP client SDK (hash-locked wheels only)
	.venv/bin/python -m pip install --isolated --require-hashes --only-binary=:all: -r requirements-probe.lock

lock-probe: ## Maintainer network step: re-resolve requirements-probe.lock for every platform with hashes (uv, PyPI's current index, not uv's cache), then review the diff
	uv pip compile --refresh --universal --python-version 3.11 --generate-hashes --custom-compile-command 'make lock-probe' \
		--index-url https://pypi.org/simple requirements-probe.txt -o requirements-probe.lock

doctor: ## Report installed capabilities without starting hosts or native apps
	"$(PYTHON)" storytold.py doctor

refresh-releases: ## Maintainer network step: rewrite config/releases.json from the latest GitHub releases, then review the diff
	"$(PYTHON)" scripts/refresh_releases.py

sign-releases: ## Workflow step: download pinned CLIs and sign them keyless with cosign into config/signatures.json
	@command -v cosign >/dev/null || { echo "cosign is required (https://docs.sigstore.dev/cosign/system_config/installation/)" >&2; exit 1; }
	"$(PYTHON)" scripts/sign_releases.py

release-metadata: ## Write dist/storytold-release-metadata.json from the reviewed pins (unsigned locally; the workflow signs it with SIGN=1); publishes nothing
	"$(PYTHON)" scripts/publish_metadata.py --output dist/storytold-release-metadata.json $(if $(SIGN),--sign)

setup-confined: ## Explicit host/app-state change: install, pin, probe and register the twelve root-confined apps
	"$(PYTHON)" storytold.py setup --app photocraft --app vectorcraft --app effectcraft --app wordcraft --app soundcraft --app pdfcraft --app deckcraft --app designcraft --app figcraft --app materialcraft --app texturecraft --app anicraft

check: ## Validate source, links, identities, catalog, examples and inactive packaging
	"$(PYTHON)" scripts/check.py

lint: check ## Alias for the offline source checks

test: ## Run all core tests in an isolated source copy; no network/native binaries
	"$(PYTHON)" scripts/test.py

test-sdk: ## Explicit optional-SDK test with synthetic stdio fixture, not Craft apps
	"$(PYTHON)" scripts/test_sdk.py

build: ## Generate the shared plugin from allowlisted canonical files
	"$(PYTHON)" scripts/build.py build

verify-build: ## Read-only generated-runtime drift check
	"$(PYTHON)" scripts/build.py check

publish-check: ## Offline gate before any push: source checks and committed-plugin drift
	"$(PYTHON)" scripts/check.py >/dev/null
	"$(PYTHON)" scripts/build.py check >/dev/null

dist: check build ## Build the installable plugin ZIP (dist/storytold-<version>-plugin.zip, .sha256) and verify it reads back as the committed plugin
	"$(PYTHON)" scripts/build.py dist

package: check build ## Create deterministic plugin ZIP and checksum (unverified; make dist also reads it back)
	"$(PYTHON)" scripts/build.py plugin

package-dsh: check build ## Create the deterministic DeepSeek Harness bundle tarball (dist/storytold-<version>-dsh.tgz)
	"$(PYTHON)" scripts/build.py dsh

source: check build ## Create complete source ZIP with generated plugin and checksum
	"$(PYTHON)" scripts/build.py source

release: ## Ordered core verification and packages; no publish/native acceptance claim
	$(MAKE) check
	$(MAKE) test
	$(MAKE) build
	$(MAKE) verify-build
	"$(PYTHON)" scripts/build.py dist
	"$(PYTHON)" scripts/build.py source
	"$(PYTHON)" scripts/build.py dsh

# -----------------------------------------------------------------------------
# Local CI and security gates. GitHub Actions runs only the on-demand release
# workflow; no workflow starts on a branch push, pull request or schedule, and
# scripts/check.py refuses one that would. What CI used to run on GitHub-hosted
# runners runs here: by name, from the git hooks (make hooks) and in
# make github-release. The scanners are tools installed on this machine; these
# targets install nothing. Windows is not covered locally.
# -----------------------------------------------------------------------------
CI_PYTHONS ?= 3.11 3.13
CI_PLATFORM ?= linux/arm64
TRIVY_SEVERITY ?= HIGH,CRITICAL

.PHONY: ci ci-linux security secrets vulnerabilities workflow-lint act-release audit hooks

ci: ## Local CI on this host: check, tests, plugin drift, the three packages and the SDK contract (needs make setup-probe)
	"$(PYTHON)" scripts/check.py
	"$(PYTHON)" scripts/test.py
	"$(PYTHON)" scripts/build.py check
	@# The packages build in a throwaway copy: dist/ may hold earlier archives, which the build never replaces.
	@# set -eu here too: macOS's GNU make 3.81 ignores .SHELLFLAGS. The builder refuses a symlinked path (/var).
	@set -eu; COPY=$$(mktemp -d "$${TMPDIR:-/tmp}/storytold-ci.XXXXXX"); trap 'rm -rf "$$COPY"' EXIT; \
	COPY=$$(cd "$$COPY" && pwd -P); \
	tar --exclude=./.git --exclude=./.venv --exclude=./.build --exclude=./dist -cf - . | tar -C "$$COPY" -xf -; \
	for KIND in dist source dsh; do "$(PYTHON)" scripts/build.py $$KIND --root "$$COPY"; done
	"$(PYTHON)" scripts/test_sdk.py

# Each Python in CI_PYTHONS gets a fresh container with no network, running as an unprivileged user on a
# copy of the tree (no .git, .venv, .build or dist). The full python image carries git and GNU make, as
# GitHub's Ubuntu runners did, so the git and make tests run. CI_PLATFORM=linux/amd64 emulates x86_64.
ci-linux: ## Local CI on Linux in Docker without network: the core suite and packages under each of CI_PYTHONS (3.11 3.13)
	@command -v docker >/dev/null && docker info >/dev/null 2>&1 || { echo "error: a running Docker daemon is required" >&2; exit 1; }
	@for v in $(CI_PYTHONS); do \
		echo "== Linux ($(CI_PLATFORM)), Python $$v"; \
		docker run --rm --platform "$(CI_PLATFORM)" --network none --user 65534:65534 \
			-e HOME=/tmp/home -e PYTHONDONTWRITEBYTECODE=1 -v "$(CURDIR):/src:ro" "python:$$v" sh -euc \
			'mkdir -p "$$HOME" /tmp/work && tar -C /src --exclude=./.git --exclude=./.venv --exclude=./.build --exclude=./dist -cf - . | tar -C /tmp/work -xf - \
			&& cd /tmp/work && python scripts/check.py >/dev/null && python scripts/test.py && python scripts/build.py check \
			&& python scripts/build.py dist && python scripts/build.py source && python scripts/build.py dsh' || exit 1; \
	done

security: ## Local security scans: gitleaks over the history, trivy over the tree and probe lock, actionlint and zizmor
	$(MAKE) secrets
	$(MAKE) vulnerabilities
	$(MAKE) workflow-lint

secrets: ## gitleaks over every commit, findings redacted (the pre-commit hook scans what is staged)
	@command -v gitleaks >/dev/null || { echo "error: gitleaks is required (brew install gitleaks)" >&2; exit 1; }
	gitleaks git --redact --no-banner --verbose .

# requirements-probe.lock is the SDK graph setup installs; trivy reads it as pip input only when named.
vulnerabilities: ## trivy over the working tree: known vulnerabilities in the probe lock, secrets, misconfigurations (fails at TRIVY_SEVERITY)
	@command -v trivy >/dev/null || { echo "error: trivy is required (brew install trivy)" >&2; exit 1; }
	trivy fs --scanners vuln,secret,misconfig --severity "$(TRIVY_SEVERITY)" --exit-code 1 \
		--skip-dirs .venv --skip-dirs .build --skip-dirs dist --file-patterns 'pip:requirements-probe\.(lock|txt)' .

workflow-lint: ## actionlint and zizmor (offline) over .github/workflows
	@command -v actionlint >/dev/null && command -v zizmor >/dev/null || { echo "error: actionlint and zizmor are required (brew install actionlint zizmor)" >&2; exit 1; }
	actionlint
	zizmor --offline .github/workflows

# The image is named so act never stops at its first-run picker; --dryrun starts no container and the
# image is not pulled. act still fetches each pinned action once into its cache to read its action.yml.
ACT_IMAGE ?= catthehacker/ubuntu:act-latest
act-release: ## List and dry-run the release workflow's jobs with act (linux/amd64): runs no step, pulls no image
	@command -v act >/dev/null || { echo "error: act is required (brew install act)" >&2; exit 1; }
	act workflow_dispatch -W .github/workflows/releases.yml --container-architecture linux/amd64 --list
	act workflow_dispatch -W .github/workflows/releases.yml --container-architecture linux/amd64 \
		-P ubuntu-latest=$(ACT_IMAGE) --pull=false --action-offline-mode --dryrun

audit: ## Every local gate before a release: make ci, make ci-linux (Docker) and make security
	$(MAKE) ci
	$(MAKE) ci-linux
	$(MAKE) security

hooks: ## Local git state: install the pre-commit (check, verify-build, gitleaks) and pre-push (ci, security) hooks
	@command -v pre-commit >/dev/null || { echo "error: pre-commit is required (brew install pre-commit)" >&2; exit 1; }
	pre-commit install

clean: ## Remove only marked .build/ and dist/; preserve workspaces and .venv
	"$(PYTHON)" scripts/build.py clean

host-validate: build ## Explicit installed-Claude manifest validation (no app binaries)
	@command -v claude >/dev/null || { echo "Claude CLI is required" >&2; exit 1; }
	claude plugin validate --strict .
	claude plugin validate --strict ./plugins/storytold

install-claude: ## Explicit host-state change: install the published Git marketplace
	@command -v claude >/dev/null || { echo "Claude CLI is required" >&2; exit 1; }
	claude plugin marketplace add https://github.com/$(REPOSITORY)
	claude plugin install $(PLUGIN)

install-codex: ## Explicit host-state change: install the published Git marketplace
	@command -v codex >/dev/null || { echo "Codex CLI is required" >&2; exit 1; }
	codex plugin marketplace add $(REPOSITORY)
	codex plugin add $(PLUGIN)

install-claude-local: build ## Explicit host-state change: install the local marketplace
	@command -v claude >/dev/null || { echo "Claude CLI is required" >&2; exit 1; }
	claude plugin marketplace add "$(CURDIR)"
	claude plugin install $(PLUGIN)

install-codex-local: build ## Explicit host-state change: install the local marketplace
	@command -v codex >/dev/null || { echo "Codex CLI is required" >&2; exit 1; }
	codex plugin marketplace add "$(CURDIR)"
	codex plugin add $(PLUGIN)

# agy installs a GitHub URL only when the plugin sits at the repository root; Storytold's is plugins/storytold.
install-antigravity-local: build ## Explicit host-state change: install the local plugin into Antigravity
	@command -v agy >/dev/null || { echo "Antigravity CLI (agy) is required" >&2; exit 1; }
	agy plugin install "$(CURDIR)/plugins/storytold"


# -----------------------------------------------------------------------------
# GitHub — CLI auth, local repo init, gh repo create, push (override as needed)
# These maintainer targets contact GitHub or change git state. They run only when
# invoked by name; help, check, build, verify-build, package and release never
# call them. github-push and github-bootstrap run publish-check first so a stale
# or invalid marketplace is never pushed.
# Existing private repo: gh repo edit devsolux/storytold --visibility public --accept-visibility-change-consequences
# -----------------------------------------------------------------------------

# Must match project.json "repository"; the marketplace installs from this repo.
GITHUB_ORG  ?= devsolux
GITHUB_REPO ?= storytold
GITHUB_FULL ?= $(GITHUB_ORG)/$(GITHUB_REPO)
# Public, so `claude/codex plugin marketplace add devsolux/storytold` works without credentials.
GITHUB_VISIBILITY ?= public
GITHUB_DESCRIPTION ?= Claude Code & Codex plugin for the open-source ArtCraft Craft App Suite: one craft Skill drives 16 local, headless Craft MCP apps (photo, vector, video, RAW, PDF, layout, sheets, docs, slides, CAD, audio, motion, UI design, materials, textures, 2D animation) with staged copies and verified exports.
# Comma-separated; GitHub allows at most 20 lowercase topics.
GITHUB_TOPICS ?= claude-code,claude-code-plugin,codex,codex-plugin,mcp,model-context-protocol,agent-skills,ai-agents,artcraft,craft-apps,creative-tools,local-first,headless,plugin-marketplace,animation,image-editing,video-editing,pdf,cad,audio
# Fallback if you add origin by hand instead of gh repo create:
GIT_REMOTE_SSH ?= git@github.com:$(GITHUB_FULL).git

.PHONY: git-check github-check github-auth git-init git-main github-initial-commit \
	github-repo-create github-metadata github-remote-ssh github-verify github-pull github-push github-bootstrap \
	github-allow-action github-run-workflow github-release

git-check:
	@command -v git >/dev/null 2>&1 || { echo "error: git is required"; exit 1; }

github-check: git-check
	@command -v gh >/dev/null 2>&1 || { echo "error: GitHub CLI (gh) is required — https://cli.github.com"; exit 1; }

github-auth: github-check ## Interactive: authenticate gh with GitHub (once per machine)
	gh auth login

git-init: ## Local git state: initialize a repository on branch main if none exists
	@if test -d .git; then \
		echo "Git repository already initialized (.git exists)."; \
	else \
		git init -b main; \
		echo "Initialized empty Git repository (branch: main)."; \
	fi

# Ensure current branch is named main (no-op if already main)
git-main:
	@git rev-parse --git-dir >/dev/null 2>&1 || { echo "error: not a git repository (run: make git-init)"; exit 1; }
	@BRANCH=$$(git symbolic-ref --short HEAD 2>/dev/null || true); \
	if [ -z "$$BRANCH" ]; then \
		git symbolic-ref HEAD refs/heads/main && echo "Default branch set to main (no commits yet)."; \
	elif [ "$$BRANCH" != "main" ]; then \
		git branch -M main && echo "Renamed branch to main."; \
	else \
		echo "Already on branch main."; \
	fi

# First commit only when there is no history yet
github-initial-commit:
	@git rev-parse --git-dir >/dev/null 2>&1 || { echo "error: not a git repository (run: make git-init)"; exit 1; }
	@if git rev-parse HEAD >/dev/null 2>&1; then \
		echo "Repository already has commits; skipping initial commit."; \
	else \
		"$(PYTHON)" scripts/build.py publishable >/dev/null && \
		git add -A && \
		if git diff --cached --quiet; then \
			echo "Nothing staged to commit; add files or adjust .gitignore, then commit manually."; \
			exit 1; \
		fi && \
		git commit -m "Initial commit" && \
		echo "Created initial commit."; \
	fi

# Skips creation when origin already exists.
github-repo-create: github-check ## Publishes: create the public GitHub repo, set origin and push main
	@if git remote get-url origin >/dev/null 2>&1; then \
		echo "Remote origin already exists:"; \
		git remote -v; \
		echo "Skipping gh repo create. Run: make github-push"; \
	else \
		gh repo create $(GITHUB_FULL) --$(GITHUB_VISIBILITY) --description "$(GITHUB_DESCRIPTION)" \
			--source=. --remote=origin --push && \
		$(MAKE) github-metadata; \
	fi

github-metadata: github-check ## Publishes: set the GitHub description and topics on the existing repo
	gh repo edit $(GITHUB_FULL) --description "$(GITHUB_DESCRIPTION)" --add-topic "$(GITHUB_TOPICS)"

# Optional: add SSH remote by hand (only if origin is missing)
github-remote-ssh: github-check
	@if git remote get-url origin >/dev/null 2>&1; then \
		echo "Remote origin already set:"; git remote -v; exit 1; \
	fi
	git remote add origin "$(GIT_REMOTE_SSH)"
	@echo "Added origin $(GIT_REMOTE_SSH) — run: git push -u origin main"

github-verify: ## Show git remotes and branches
	@echo "=== git remote -v ==="
	@git remote -v
	@echo ""
	@echo "=== git branch ==="
	@git branch -a

# Fetch origin/main and update the local main branch only when GitHub has a newer commit.
# - Same commit: no-op.
# - Local commits ahead of origin/main: no-op; use github-push when ready.
# - Remote commits ahead of local main: fast-forward only.
# - Diverged history or a dirty worktree during an update: stop without changing files.
# The release workflow merges into main on its own, so local and remote
# main diverge routinely; the fix is always a rebase of the local commits.
REBASE_HELP := "error: rebase stopped on a conflict. Resolve and git add any source files; for plugins/storytold run git checkout HEAD -- plugins/storytold, make build, git add plugins/storytold; then git rebase --continue. Then rerun this target. To abandon: git rebase --abort"

github-pull: git-check ## Bring main up to date with origin/main (fast-forward, or rebase local commits onto it)
	@git rev-parse --git-dir >/dev/null 2>&1 || { echo "error: not a git repository"; exit 1; }
	@git remote get-url origin >/dev/null 2>&1 || { echo "error: no origin remote (run: make github-repo-create or github-remote-ssh)"; exit 1; }
	@BRANCH=$$(git symbolic-ref --quiet --short HEAD 2>/dev/null || true); \
	if [ "$$BRANCH" != "main" ]; then \
		echo "error: github-pull expects branch main (current: $${BRANCH:-detached})"; \
		exit 1; \
	fi
	@# Never break a lock that a running git process may still own.
	@if test -f .git/index.lock; then \
		echo "error: .git/index.lock exists; finish or stop the other git process, then remove a verified stale lock yourself"; \
		exit 1; \
	fi
	@git fetch origin main
	@REMOTE=$$(git rev-parse --verify refs/remotes/origin/main 2>/dev/null || true); \
	LOCAL=$$(git rev-parse --verify HEAD 2>/dev/null || true); \
	if [ -z "$$REMOTE" ]; then \
		echo "No commit found on origin/main; nothing to pull."; \
	elif [ -z "$$LOCAL" ]; then \
		if [ -n "$$(git status --porcelain)" ]; then \
			echo "error: local repository has no commit and the worktree is not clean; refusing to overwrite files"; \
			exit 1; \
		fi; \
		git checkout -B main origin/main && \
		echo "Updated main to remote commit $$REMOTE."; \
	elif [ "$$LOCAL" = "$$REMOTE" ]; then \
		echo "Already up to date ($$LOCAL); no committed change on GitHub."; \
	elif git merge-base --is-ancestor "$$REMOTE" "$$LOCAL"; then \
		echo "Local main contains origin/main and has committed changes; nothing to pull."; \
	elif git merge-base --is-ancestor "$$LOCAL" "$$REMOTE"; then \
		if [ -n "$$(git status --porcelain)" ]; then \
			echo "error: origin/main has a newer commit, but the worktree is not clean; commit or stash local changes first"; \
			exit 1; \
		fi; \
		git merge --ff-only origin/main && \
		echo "Updated main: $$LOCAL -> $$REMOTE"; \
	else \
		if [ -n "$$(git status --porcelain)" ]; then \
			echo "error: local main and origin/main have diverged and the worktree is not clean; commit or stash local changes first"; \
			exit 1; \
		fi; \
		git rebase origin/main || { echo $(REBASE_HELP); exit 1; }; \
		echo "Rebased local commits onto origin/main ($$REMOTE)."; \
	fi

# Stages all changes, commits with message = short local datetime (YYYYMMDD-HHMMSS) if needed, then pushes.
# Custom message: make github-push GITHUB_COMMIT_MSG='wip'
GITHUB_COMMIT_MSG ?=

# Refuses to push a stale committed marketplace, which would break public installs.
# Order: commit local changes → pull --rebase onto origin/main → re-check the
# generated plugin → push. Equivalent to: git pull --rebase origin main && git push origin main
github-push: github-check publish-check ## Publishes: commit all changes (timestamp message), pull --rebase onto origin/main, push main
	@git rev-parse --git-dir >/dev/null 2>&1 || { echo "error: not a git repository"; exit 1; }
	@git remote get-url origin >/dev/null 2>&1 || { echo "error: no origin remote (run: make github-repo-create or github-remote-ssh)"; exit 1; }
	@# Never break a lock that a running git process may still own.
	@if test -f .git/index.lock; then \
		echo "error: .git/index.lock exists; finish or stop the other git process, then remove a verified stale lock yourself"; \
		exit 1; \
	fi
	@# git add -A below commits every untracked file: only allowlisted ones may reach the public repository.
	@"$(PYTHON)" scripts/build.py publishable >/dev/null
	@STAMP=$$(date +%Y%m%d-%H%M%S); \
	git add -A; \
	if git diff --cached --quiet; then \
		echo "No changes to commit; pushing."; \
	else \
		if [ -n "$(GITHUB_COMMIT_MSG)" ]; then \
			git commit -m "$(GITHUB_COMMIT_MSG)" && echo "Committed (custom message)."; \
		else \
			git commit -m "$$STAMP" && echo "Committed: $$STAMP"; \
		fi; \
	fi
	@git pull --rebase origin main || { echo $(REBASE_HELP); exit 1; }
	@"$(PYTHON)" scripts/build.py check >/dev/null || { echo "error: the rebase changed generated plugin inputs; run make build, commit, then make github-push again"; exit 1; }
	git push -u origin main

# Full flow (sequential — safe with make -j): check → init → main → commit → gh create → verify
github-bootstrap: ## Publishes: validate, git init, first commit, create public repo, push
	@$(MAKE) github-check
	@$(MAKE) publish-check
	@$(MAKE) git-init
	@$(MAKE) git-main
	@$(MAKE) github-initial-commit
	@$(MAKE) github-repo-create
	@$(MAKE) github-verify

github-allow-action: github-check ## Repo setting: let the release workflow open pull requests with github.token
	gh api -X PUT repos/$(GITHUB_FULL)/actions/permissions/workflow -f default_workflow_permissions=read -F can_approve_pull_request_reviews=true

github-run-workflow: github-check ## Start the release refresh, which runs only on demand (refresh, sign, three-OS verify, PR, auto-merge if enabled)
	gh workflow run releases.yml --repo $(GITHUB_FULL)

# A release names one commit that the gates have already passed: tagging before CI on main finished
# left v1.6.10 on a commit whose Windows tests failed. CI now runs here, so make audit runs on exactly
# the clean, pushed commit before the tag; Windows is not part of it. Same tag, title and notes as the
# release workflow. The audit is called through AUDIT_MAKE, never a literal $(MAKE): make -n runs every
# recipe line that names $(MAKE) directly, which here would publish the release during a dry run.
AUDIT_MAKE = $(MAKE)
github-release: github-check publish-check ## Publishes: tag the pushed main commit v<version> and create its GitHub release with the built files, only after make audit passed on it
	@BRANCH=$$(git symbolic-ref --quiet --short HEAD 2>/dev/null || true); \
	if [ "$$BRANCH" != "main" ]; then echo "error: github-release expects branch main (current: $${BRANCH:-detached})"; exit 1; fi; \
	if [ -n "$$(git status --porcelain)" ]; then echo "error: the working tree has changes; release only a pushed commit"; exit 1; fi; \
	git fetch --quiet origin main; \
	SHA=$$(git rev-parse HEAD); \
	if [ "$$SHA" != "$$(git rev-parse origin/main)" ]; then echo "error: HEAD is not origin/main; push main first"; exit 1; fi; \
	VERSION=$$("$(PYTHON)" -c "import json; print(json.load(open('packaging/project.json', encoding='utf-8'))['version'])"); \
	if git ls-remote --exit-code --tags origin "refs/tags/v$$VERSION" >/dev/null 2>&1; then \
		echo "error: tag v$$VERSION already exists; a new release needs a new version in packaging/project.json"; exit 1; \
	fi; \
	NOTES=$$(awk -v v="$$VERSION" '/^## /{p=($$2==v)} p' CHANGELOG.md); \
	if ! printf '%s\n' "$$NOTES" | grep -q "^## $$VERSION "; then echo "error: CHANGELOG.md has no $$VERSION section"; exit 1; fi; \
	$(AUDIT_MAKE) audit || { echo "error: make audit failed on main at $$SHA; release after it passes"; exit 1; }; \
	if [ -n "$$(git status --porcelain)" ] || [ "$$(git rev-parse HEAD)" != "$$SHA" ]; then \
		echo "error: the tree changed while make audit ran; release only the commit it checked"; exit 1; \
	fi; \
	for KIND in dist source dsh; do "$(PYTHON)" scripts/build.py $$KIND >/dev/null; done; \
	DIST=dist/storytold-$$VERSION; \
	printf '%s\n' "$$NOTES" | gh release create "v$$VERSION" --repo $(GITHUB_FULL) --target "$$SHA" --title "v$$VERSION" --notes-file - --latest \
		"$$DIST-plugin.zip" "$$DIST-plugin.zip.sha256" "$$DIST-source.zip" "$$DIST-source.zip.sha256" "$$DIST-dsh.tgz" "$$DIST-dsh.tgz.sha256"