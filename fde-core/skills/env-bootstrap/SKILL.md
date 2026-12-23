---
name: env-bootstrap
description: "Establish a verified local build, test, and run loop in an unfamiliar repository — reading CI as ground truth, checking devcontainers/Nix/mise/asdf, Git LFS/submodules, ARM64/x86_64 architecture mismatches, registries/proxies, and recording exact test baselines and workarounds. Use on day one in a repo or when builds/tests fail locally. Not for code-only recon (repo-recon) or CI-only failures after a green local build (ci-forensics)."
---

# Environment bootstrap

Getting to a verified green build and test baseline in someone else's repository.

## Why this exists

You cannot safely change or characterize code you cannot build and test. In enterprise repos, bootstrap routinely eats days because knowledge is scattered across CI workflows, version pins, private registries, LFS assets, and tribal workarounds. Recording every command, pin, baseline failure, and workaround in `01-environment.md` turns a three-day ritual into a ten-minute quickstart for every subsequent session and teammate.

## When this applies / when it doesn't

**Applies:** First day in a repository; build or tests fail locally; "it works on my machine"; onboarding docs are missing or stale.
**Does not apply:** Build and tests already pass locally; read-only code mapping (`repo-recon`); CI fails after local tests pass (`ci-forensics` *(fde-operate)*).

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and `../_shared/okf-conventions.md`. Read `../_shared/stack-detection.md`, `../_shared/enterprise-constraints.md`, and `../_shared/agent-context.md`.

- `<workspace>/00-engagement.md` — confirms which module/service matters so you do not over-invest
- `<workspace>/00b-access.md` — a missing registry token or proxy allowlist is an access blocker, not a compiler bug

## Procedure

### 1. Read CI configuration as ground truth

CI is the only build specification verified continuously. Use `../_shared/stack-detection.md` to locate the real build workflow and copy verbatim: exact build/test commands + flags/profiles, pinned toolchain versions, required service containers, env var and secret *names* (never values), and pre-build setup scripts.

### 2. Audit stack pins, dev-env managers, LFS/submodules, and CPU architecture

Run the three-layer pin survey in `../_shared/stack-detection.md` (pin file -> manifest field -> CI setup action) and additionally check four common silent traps:
- **Reproducible env managers:** `.devcontainer/devcontainer.json`, `flake.nix` / `shell.nix`, `mise.toml`, `.tool-versions` (`asdf`), `Brewfile`, `Makefile` bootstrap targets.
- **Git LFS & submodules:** check `.gitmodules` and `.gitattributes` (`filter=lfs`) — missing LFS pulls leave pointer stub files that cause baffling parser/test errors.
- **CPU architecture (`ARM64` vs `x86_64`):** inspect `uname -m` against native dependencies, prebuilt binaries, and Docker base images (`--platform linux/amd64` or Rosetta/QEMU requirement).
- **Repo wrappers & lockfiles:** always use `./mvnw`, `./gradlew`, and the exact package manager matching the committed lockfile so you never dirty the lockfile.

### 3. Check registries, proxies, services, and local config

If resolution fails or hangs, check internal registry configs (`../_shared/stack-detection.md`) and proxy/CA cert settings (`../_shared/enterprise-constraints.md`). Missing credentials belong in `00b-access.md`. **Never disable TLS verification** to get past a corporate proxy.

Start required local services (`docker-compose.yml` / CI services) or confirm the team's non-Docker stub/dev profile. Record config/secret *locations* only (`.env.example`, Vault paths — never values).

### 4. Climb the build ladder — with a 2–3 attempt blocked-loop stop rule

Work upward and log deviations **as they happen**: (1) dependencies resolve -> (2) compiles -> (3) unit tests -> (4) integration tests -> (5) starts -> (6) responds.

**Blocked-loop stop rule (2–3 attempts):** If the same toolchain, registry, container, or arch failure persists after **2–3 distinct diagnostic attempts** without isolating a local fix, **stop looping immediately**. Record the exact command, stderr excerpt, hypotheses ruled out, and missing prerequisite in `01-environment.md` (and `00b-access.md` if network/credential-gated), then escalate or pivot to unblocked work.

### 5. Record a `[confirmed]` test baseline & stop at "good enough"

Run the test command required for your engagement scope (skip heavy 6-container E2E suites if your task is unit-scoped, and state the limit explicitly). **Every test baseline claim must be `[confirmed]` with the exact command run and observed output summary** (passed / pre-existing failures / skipped / runtime).

### 6. Persist into the working guide (and qualify repo doc fixes)

Copy verified build/test/run commands into the working guide selected by `../_shared/agent-context.md` (existing project guide or `<workspace>/repo-guide.md`). If you found a stale `README` or missing `.env.example`, record it under `Gaps worth fixing` — **only edit repository files or open a fix PR when repository edits are explicitly authorized**.

**Stop** when either (a) the required rung of the build/test ladder is green with a `[confirmed]` command+output baseline and working guide updated, OR (b) the 2–3 attempt blocked-loop stop triggers and the blocker is documented with exact error evidence and next owner.

## Output template

Write to `<workspace>/01-environment.md`:

````markdown
---
type: Environment Guide
title: Environment — <repo>
description: Verified local toolchain, architecture/LFS requirements, quickstart commands, confirmed test baseline, and workarounds.
tags: [environment, bootstrap, build-baseline]
status: draft
generated:
  by: fde-skills/env-bootstrap
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: ci
    resource: ".github/workflows/ci.yml"
    title: CI build and test workflow
  - id: test-run
    resource: "pytest -q tests/unit (142 passed, 2 failed, 11.4s)"
    title: Local unit test baseline execution
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA>
x-fde-confidence: "Build and unit suite confirmed via local run; integration suite blocked on internal Artifactory image (logged)"
x-fde-owner: "team:fde-delivery"
x-fde-skill: env-bootstrap
---

# Environment — <repo>

## Executive verdict
Dependencies resolve, project compiles, and unit tests run locally in 11.4s (`142 passed, 2 pre-existing failures`) `[confirmed]`[^test-run]. Integration tests are **blocked** after 2 diagnostic attempts due to an `x86_64`-only internal Docker base image requiring registry auth (`00b-access.md`).

## Readiness ladder
- [x] Dependencies resolve · [x] Compiles · [x] Unit tests (`[confirmed]`)
- [ ] Integration tests — blocked on registry auth + `linux/amd64` image (`00b-access.md`)
- [x] Local service starts with `--profile stub`

## Quickstart
```bash
# 1. Toolchain (mise.toml / .python-version)
mise install && python3 --version   # Python 3.12.7
# 2. LFS & dependencies (uv.lock)
git lfs pull && uv sync --frozen
# 3. Build & unit test
uv run pytest -q tests/unit
```

## Toolchain, env managers & host constraints
| Component | Required | Pinned in | Host check |
|---|---|---|---|
| Python | 3.12.x | `.python-version`, `ci.yml` | 3.12.7 `[confirmed]`[^ci] |
| Package manager | `uv` 0.5+ | `uv.lock` | Matches lockfile `[confirmed]` |
| Env manager / LFS | `mise.toml`; Git LFS fixtures | `.gitattributes` | LFS pulled (14 MB) `[confirmed]` |
| CPU architecture | `linux/amd64` for DB test container | `docker-compose.yml` | Host `arm64`; needs `--platform linux/amd64` `[confirmed]` |

## Configuration & services (locations only)
| Item | Local source / Command | Notes |
|---|---|---|
| App config | `config/local.yml` | Stubs external FX gateway |
| Internal registry token | Vault `secret/ci/pypi-ro` (location only) | Verified in `00b-access.md` |

## Test baseline `[confirmed]`
```bash
uv run pytest -q tests/unit
# 142 passed, 2 failed, 3 skipped in 11.42s (exit 1) [confirmed]
# Pre-existing failures: test_legacy_fx_csv_export, test_dst_rollover (also xfail/known in ci.yml)
```

## Workarounds discovered
| Problem | Symptom | Verified fix | Why |
|---|---|---|---|
| Missing LFS assets | `UnicodeDecodeError` loading fixture CSV | `git lfs pull` | Checkout only contained 130-byte LFS pointer |
| Corporate CA proxy | `SSL: CERTIFICATE_VERIFY_FAILED` | Export `SSL_CERT_FILE=/etc/ssl/corp-ca.pem` | Never disable TLS verification |

## Still blocked & gaps worth fixing
- **Integration suite:** Registry pull returns `403` after 2 attempts — tracked in `00b-access.md` (owner: Platform Lead `team:platform`).
- **Repo doc gap:** `README.md` omits `git lfs pull` — proposed 3-line patch ready once repo edits are authorized.

## Gaps and unknowns
- Local parity of the two pre-existing unit failures against `main` CI nightly run is `[inferred]` from `ci.yml` markers — confirm on first CI run.

## Related concepts
- [Access register](./00b-access.md)
- [Context strategy](./00c-context.md)
````

## Common traps

- **Looping past 2–3 failed attempts** on an access/proxy/arch blocker instead of stopping and recording it.
- **Skipping devcontainers/Nix/mise/asdf, Git LFS, or ARM64/x86_64 checks.**
- **Editing README/lockfiles without edit authorization** or **disabling TLS verification**.
- **Claiming tests pass without pasting the `[confirmed]` command and observed baseline counts.**
