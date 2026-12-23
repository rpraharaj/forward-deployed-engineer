---
name: dependency-upgrade
description: "Plan and execute fixed-scope EOL, runtime, framework, or CVE major upgrades using a compatibility matrix, CVE reachability triage, internal mirror and license checks, OS/ABI audits, codemods, dual-version CI, and state-rollback guards. Use for runtime EOL, major framework jumps, or cascading security bumps. Not for system cutovers (cutover-plan), live table DDL (db-change-management), monolith extraction (refactor-seams), or trivial patch bumps."
---

# Dependency upgrade

Handling fixed-scope, deadline-driven upgrades where the real work is transitive fallout, not the version bump.

## Why this exists

End-of-life runtimes, major framework jumps, and urgent CVE upgrades behave nothing like feature delivery: the scope is fixed, the deadline is external, and the cost hides in transitive dependencies, abandoned libraries, blocked internal artifact mirrors, license changes, native ABI/OpenSSL shifts, and subtle runtime behavior changes that still compile cleanly. Building a compatibility matrix up front — and separating mechanical codemod commits from semantic changes — turns unbounded surprises into a bounded, verifiable sequence.

## When this applies / when it doesn't

- **Applies:** Runtime/OS/framework/DB-driver EOL deadlines; major-version jumps; cascading CVE/security upgrades; blocked transitive dependency trees.
- **Doesn't apply:** Routine Dependabot/Renovate patch bumps that pass CI cleanly; full stateful system replacement (`cutover-plan`); live production table schema DDL (`db-change-management` if `fde-data` is installed); replacing a component's architecture (`refactor-seams`).

## Prerequisites

- **Workspace & OKF v0.3 conventions:** Use `FDE_WORKSPACE` if set (stop if unavailable). Otherwise check only `.fde/` at the repo root and exact sibling `../<repo-name>-fde/`; ask if both exist, verify charter Repository/Location, or agree a workspace (via `fde-orient` if `fde-core` is installed). Write valid OKF v0.3 YAML frontmatter (`type: Runbook`, `title`, `description`, `tags`, `status` including `deprecated` + `superseded_by` when replacing, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`), preserving unknown `x-*` keys and other skills' sections. Tag claims inline with `[confirmed]`/`[inferred]`/`[unverified]` and `[^src]` footnotes; keep credentials and personal emails out of artifacts (use `team:<role>`). Prepare drafts by default; obtain explicit approval before publishing shared internal libraries or deploying runtime cutovers.
- **Inputs:** `<workspace>/01-environment.md` and `<workspace>/02-system-map.md` *(if `fde-core` is installed)*, working build & tests (`characterization-tests` first where coverage is thin), plus lockfiles, `Dockerfile`/base images, and CI config.

## Procedure

### 1. Verify the true deadline, extended support, and CVE reachability

Classify the deadline (`feature EOL` vs `security patch EOL` vs `vendor support cutoff` vs `hard service shutdown`) and check whether **extended support** can buy runway (`escalation-and-renegotiation` if `fde-core` is installed). For security-driven upgrades, perform **CVE reachability & exploitability triage**: confirm whether the vulnerable symbol/code path is actually reachable at runtime (via call graph, SBOM/VEX, or runtime profile) vs an unused test/optional transitive so highest-risk exposures are prioritized first without skipping compliance gates.

### 2. Build the compatibility matrix (dependencies, mirrors, licenses, OS/ABI)

Inspect the **actual dependency tree** for the detected stack (run only the tool matching your build manifest; if unavailable, list direct dependencies and tag transitives `[unverified]`):

| Manifest / Lockfile | Tree / Audit Command |
|---|---|
| `pom.xml` / `build.gradle*` | `./mvnw dependency:tree` · `./gradlew dependencies` |
| `package.json` | `npm ls --all` · `pnpm list --depth=Infinity` |
| `pyproject.toml` / `requirements*.txt` | `uv tree` · `poetry show --tree` · `pipdeptree` |
| `go.mod` / `Cargo.toml` / `*.csproj` | `go mod graph` · `cargo tree` · `dotnet list package --include-transitive` |

Audit five blocker classes in week one:
- **Abandoned libraries & internal shared packages:** Flag libraries needing replacement or owned by another team.
- **Air-gapped Artifactory / Nexus mirror lead time:** Verify target packages and new transitives exist in the customer's internal registry; if InfoSec vetting/mirroring takes 2–4 weeks, submit the allowlist request immediately.
- **License changes:** Check major bumps for source-available or copyleft shifts (**BSL**, **SSPL**, **AGPL**, Elastic/Redis/HashiCorp/Akka-style changes) that Legal may prohibit.
- **Container base-OS, OpenSSL 3, glibc, and native-wheel ABI drift:** Check `Dockerfile` base upgrades (e.g., Debian/Ubuntu/Alpine bumps) for OpenSSL 3 legacy cipher/TLS removals, glibc vs musl binary incompatibilities, and C/Rust/Python native wheels requiring rebuilt toolchains.
- **Test-framework compatibility:** Upgrade test runners first — never upgrade application code blind.

### 3. Order the upgrade and add a CI dual-version matrix

Sequence **bottom-up**: (1) mirror/license approvals & test framework → (2) abandoned library replacements & internal shared libs → (3) intermediate major version if it ships migration tooling → (4) target major version. Add a **CI dual-version build/test matrix** (running old + target runtime/framework side-by-side on every PR) until cutover completes so main-branch feature work cannot silently re-introduce incompatibilities.

### 4. Separate mechanical codemods from semantic changes

Keep two strictly separate commit streams:
- **Mechanical commits:** Use automated codemods (**OpenRewrite** for Java/Spring, **jscodeshift** for JS/TS, **Rector** for PHP, `ruff`/`pyupgrade` for Python) for package renames and signature moves — high volume, easy to review.
- **Semantic commits:** Read migration guides specifically for silent behavior shifts (strict date/JSON parsing, timezone/locale defaults, map ordering, retry/timeout defaults, TLS cipher defaults) that pass compilation and break production. Triage noise explicitly: fix build breaks and real test regressions; defer unrelated deprecation warnings to a separate backlog.

### 5. Guard serialized-state rollback compatibility and cut over incrementally

Before deploying, check **serialized-state wire compatibility** across rolling deploys and rollbacks: HTTP sessions, Redis/Memcached payloads (Java serialization, Pickle, MsgPack), Kafka/Protobuf/Avro schemas, and encrypted cookies/tokens. If the new version writes a serialized format the old version cannot deserialize, **a standard rollback crashes the old pods** — stage a reader-compatible intermediate release or isolate cache key prefixes (`v2:*`) first. Roll out canary → percentage → full (`deploy-runbook` if `fde-core` is installed) or compare live outputs via `refactor-seams` parallel run.

**Stop** when every direct/transitive blocker, mirror/license/ABI check, upgrade order, CI dual-version plan, semantic-change checklist, and serialized-state rollback guard is documented and owned — or logged `[unverified]`.

## Output

Write to `<workspace>/05c-upgrade-matrix.md`:

```markdown
---
type: Runbook
title: "Upgrade Matrix — Java 11 / Spring Boot 2.7 to Java 21 / Spring Boot 3.3 (Synthetic Example)"
description: "Compatibility matrix, CVE reachability, mirror/license/ABI audit, OpenRewrite plan, and session-rollback guard."
tags: [dependency-upgrade, eol, java21, spring-boot, compatibility-matrix]
status: draft
generated:
  by: fde-skills/dependency-upgrade
  at: "2026-04-10T18:00:00Z"
sources:
  - id: dep-tree
    resource: "cmd:./mvnw dependency:tree (2026-04-09)"
    title: "Resolved Maven dependency tree"
  - id: dockerfile
    resource: "repo:Dockerfile:1-28"
    title: "Container base image and OpenSSL runtime"
x-fde-engagement: acme-payments-eol
x-fde-source-revision: acme/payments-api@e5f6a7b
x-fde-confidence: "Maven tree & Dockerfile [confirmed]; Nexus mirror ETA for 3 artifacts [unverified] pending InfoSec."
x-fde-owner: "team:payments-eng"
x-fde-skill: dependency-upgrade
---

# Upgrade matrix — Java 11 / Spring Boot 2.7 → Java 21 / Spring Boot 3.3

## Executive verdict
PCI security-patch EOL hits `2026-07-31` (extended vendor support quoted at `$48k/yr`, escalated to `team:eng-leadership`). Compatibility analysis surfaced **3 hard blockers** — an abandoned XML library, an internal auth lib owned by `team:platform`, and a **BSL license change** on a caching client — plus a **Redis session-serialization rollback hazard** (`javax` → `jakarta` class names) requiring keyspace prefixing before canary `[confirmed]`[^dep-tree][^dockerfile].

```mermaid
flowchart TD
  G1["1. Nexus Mirror Allowlist + License Swap"] --> G2["2. Upgrade JUnit/Testcontainers + CI Dual Matrix (11 & 21)"]
  G2 --> G3["3. Replace legacy-xml + Wait internal-auth-lib 3.0"]
  G3 --> G4["4. OpenRewrite Mechanical Commit (javax->jakarta) to Boot 3.0 -> 3.3"]
  G4 --> G5["5. Redis Keyspace v2 Prefix + Canary Rollout"]
```

## Compatibility, license, mirror & ABI matrix
| Dependency / Layer | Current | Target | Mirror / License / ABI Check | Status & Owner |
|---|---|---|---|---|
| `spring-boot-starter-parent` | 2.7.18 | 3.3.4 | In Nexus; Apache-2.0 | Direct via 3.0 intermediate (`team:payments-eng`) `[confirmed]`[^dep-tree] |
| `internal-auth-lib` | 1.4.2 | 3.0.0 | Internal repo; Jakarta migration in progress | **Blocker** — `team:platform`, ETA `2026-05-15` |
| `legacy-xml-parser` | 1.1.0 | — | Abandoned 2019; **CVE-2025-XXXX reachable** at `XmlImport.java:84` | **Blocker — replace** with Jackson XML (`team:payments-eng`) |
| `cache-client-pro` | 4.2 | 6.0 | **License changed Apache-2.0 → BSL 1.1** | **Blocked by Legal** — swap to OSS alt (`team:legal`) |
| Container base OS | `debian:11` | `debian:12-slim` | **OpenSSL 3.0 drops TLS 1.0/1.1 & legacy MD5**; native `tcnative` wheel rebuild needed | Verify partner TLS endpoints (`team:infra-ops`) `[confirmed]`[^dockerfile] |

## Mechanical vs semantic changes & rollback guard
- **Mechanical (automated):** Run **OpenRewrite** `UpgradeSpringBoot_3_3` in isolated PR; CI runs dual-version matrix (`temurin-11` + `temurin-21`) until cutover.
- **Semantic changes to verify:** Trailing-slash URL matching disabled by default (`4` public endpoints); `jakarta.servlet` filter ordering; strict ISO date parsing.
- **Serialized-state rollback guard:** Spring Session Redis payloads store class names (`javax.servlet` vs `jakarta.servlet`) — rolling back to Boot 2.7 crashes on 3.3 session blobs. **Mitigation:** Switch to JSON serializer (`GenericJackson2JsonRedisSerializer`) and key prefix `sess:v2:` in a pre-upgrade release.
- **Deferred noise:** 112 deprecation warnings logged in backlog ticket `PAY-910` (excluded from upgrade PRs).

## Gaps and unknowns
- Internal Nexus mirror approval lead time for 3 new Jakarta artifacts is `[unverified]` (typical SLA 10 business days) — owner: `team:infosec`.
- Whether 2 legacy banking partners still negotiate OpenSSL-3-deprecated ciphers is `[unverified]` — owner: `team:partner-ops`.

## Related concepts
- Environment setup: [/01-environment.md](/01-environment.md) *(if `fde-core` installed)*
- Incremental routing: [/06b-change-log.md](/06b-change-log.md) (`refactor-seams`)

[^dep-tree]: `cmd:./mvnw dependency:tree (2026-04-09)`
[^dockerfile]: `repo:Dockerfile:1-28`
```

## Common traps

- **Estimating the direct bump instead of transitive fallout.** Abandoned libs, internal shared packages, and mirror approvals dominate elapsed time.
- **Ignoring air-gapped Artifactory/Nexus approval lead time.** A two-week InfoSec vetting queue discovered mid-sprint blows the deadline.
- **Missing license shifts (BSL/SSPL/AGPL) or base-OS OpenSSL 3 / glibc ABI breaks.** Both block release late if omitted from the matrix.
- **Rolling back across incompatible serialized state.** New Redis sessions, Kafka payloads, or Java/Pickle blobs can crash old pods on rollback.
- **Mixing codemod noise with semantic fixes and deprecation cleanups.** Unreviewable diffs hide the one silent behavior change that causes an outage.
- **Upgrading before the test runner works on the target runtime.** Removes the only safety net.
