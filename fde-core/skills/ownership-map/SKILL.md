---
name: ownership-map
description: "Produce an evidence-based ownership and decision-rights map combining CODEOWNERS, filtered git activity, PR reviews, on-call rotations, and orphan detection for in-scope components. Use when finding a reviewer, approver, or SME, when a change crosses team boundaries, or when code looks unowned. Not for a single obvious owner or business-only sponsorship questions in the charter."
---

# Ownership map

Who to ask, who runs it at 02:00, and who can actually say yes.

## Why this exists

The most common way an FDE's work stalls is not technical: a correct PR sits unmerged because the real reviewer was never identified, or a downstream team learns about a breaking change from release notes.

The org chart shows reporting lines, not who maintains the batch job or whose objection stops a deploy. Repository history, review records, and on-call ownership reflect what is currently true.

## When this applies / when it doesn't

Use when you need a reviewer, approver, or `knowledge-interview` subject; when a change crosses team boundaries; or when a component appears unowned.

Skip when you already know the team and approval paths, on a solo repository with one obvious owner, or for pure business sponsorship questions (recorded in `00-engagement.md`).

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and follow `../_shared/okf-conventions.md`.

- `<workspace>/00-engagement.md` — engagement scope and stakeholders
- `<workspace>/02-system-map.md` *(recommended)* — defines the in-scope component roots to map

## Procedure

### 1. Read declared ownership as a hypothesis

```bash
git ls-files | grep -E '(^|/)(CODEOWNERS|OWNERS)$'
```

Also inspect service catalogs (`catalog-info.yaml`), `docs/owners.md`, and CI/CODEOWNERS rules. Treat declared ownership as a **hypothesis** — teams reorg and leave files stale. Verify against recent activity.

### 2. Derive active maintenance from history (with bot, shallow-clone, and privacy guards)

First check whether the checkout is shallow — a shallow clone silently truncates history and creates false orphans:

```bash
# Check shallow clone first; if "true", tag history metrics [unverified] or deepen history if authorized
git rev-parse --is-shallow-repository

# Recent maintainers (recency beats total lifetime volume), filtering automation bots
git log --format="%an" --since="12 months ago" -- <in-scope-path> \
  | grep -viE '(^|\[)(bot|dependabot|renovate|github-actions|gitlab-ci|release-bot|snyk)' \
  | sort | uniq -c | sort -rn | head -10

# Original authorship (historical context, not necessarily current approver)
git log --format="%an" --reverse -- <in-scope-path> | head -5

# Review trailers, if the repo uses them
git log --format="%b" --since="12 months ago" -- <in-scope-path> \
  | grep -iE "reviewed-by|approved-by" | sort | uniq -c | sort -rn | head
```

If git trailers return empty (standard on GitHub/GitLab squash-merge repos), inspect recent merged PR/MR reviews via the team's approved CLI/UI (e.g., `gh pr list --state merged --limit 30 --json number,reviews,files`) where permitted, or record review patterns as `[unverified]` until confirmed.

**Role-aggregation privacy rule:** Use raw git author counts only to determine active maintenance locally. **Never copy personal names or emails into `<workspace>/02b-ownership.md`** — aggregate contributors into team/role aliases (`team:payments-eng`, `Payments Maintainer (34 commits/12mo)`).

Distinguish three roles: **Original author** (often moved on — useful for `git-archaeology`), **Current maintainer** (recent commits — your reviewer), and **Occasional contributor** (drive-by fixes — not an owner).

### 3. Map ownership boundaries across in-scope modules

Run authorship per in-scope module root from `02-system-map.md`. Where the active maintainer group changes between sibling directories, you have found a real team boundary and a coordination cost.

### 4. Detect orphaned areas safely

Scope orphan detection to the in-scope module roots from `02-system-map.md` (not arbitrary monorepo trees) using safe `while IFS= read -r` iteration:

```bash
# Scope paths to in-scope module roots from 02-system-map.md (example: services/ jobs/)
find services jobs -mindepth 1 -maxdepth 1 -type d \
  -not -name '.git' -not -name 'node_modules' 2>/dev/null \
| while IFS= read -r d; do
    last=$(git log -1 --format=%ad --date=short -- "$d" 2>/dev/null)
    printf '%s %s\n' "${last:-unknown}" "$d"
  done | sort
```

Flag components with no active maintainer (>12 months untouched or departed owner) early — orphaned code is a deceptive cost in `feasibility-probe` because securing a merge reviewer takes days.

### 5. Establish decision rights AND operational/on-call ownership

Knowledge is not authority, and build ownership is not runtime ownership. For each in-scope area establish:

- **Merge reviewer** (enforced by branch protection vs convention)
- **Exception / freeze / schema approver** — feed lead times directly into `change-control-navigation`
- **Operational / on-call owner** — which rotation gets paged at 02:00 and owns production rollback/monitoring (frequently a different team from the feature developers)
- **Consulted vs Informed** — and anyone whose informal objection blocks release

### 6. Capture contact channels and review etiquette

Record approved team channels (`#payments-eng`), timezones, ticket vs DM preference, and whether the team expects an early heads-up before a PR opens. Sending an unannounced PR to a team that expects pre-review burns goodwill you cannot regain.

**Stop** once every in-scope component from `00-engagement.md` / `02-system-map.md` has either a confirmed/inferred current maintainer and on-call owner or an **orphan** flag, plus merge/exception decision rights and team etiquette. Do not map out-of-scope monorepo teams.

## Output template

Write to `<workspace>/02b-ownership.md`:

```markdown
---
type: Ownership Map
title: Ownership Map — Payments & Reconciliation Scope
description: Evidence-based maintainer, on-call, orphan, and decision-rights map for in-scope payment components.
tags: [ownership, governance, reviewers, on-call, payments]
status: draft
generated:
  by: fde-skills/ownership-map
  at: "2026-03-14T10:15:00Z"
sources:
  - id: codeowners
    resource: "repo:payments-api/.github/CODEOWNERS"
    title: Declared CODEOWNERS
  - id: git-hist
    resource: "git log (12-month window, non-shallow, bots filtered) @ a3f9c1"
    title: 12-Month Commit & PR Review Activity
  - id: sys-map
    resource: /02-system-map.md
    title: System Map
x-fde-engagement: payments-modernization
x-fde-source-revision: payments-api@a3f9c1
x-fde-confidence: "Commit activity and CODEOWNERS [confirmed]; on-call handoff for jobs/reconciliation [unverified] pending Ops confirmation."
x-fde-owner: "team:fde-delivery"
x-fde-skill: ownership-map
---

# Ownership Map — Payments & Reconciliation

## Executive Verdict
Two of three in-scope modules have active maintainers and clear CODEOWNERS alignment (`team:payments-eng`) `[confirmed]`[^git-hist]. **`jobs/reconciliation` is an active production orphan** (no non-bot commits in 19 months, no CODEOWNERS entry) `[confirmed]`[^git-hist], creating a review and rollback bottleneck that must be routed through `change-control-navigation` and `feasibility-probe` before editing.

## Component Ownership
| Component | Declared Owner | Active Maintainers (12mo, bots filtered) | On-Call / Ops Owner | Last Activity | Status / Confidence |
|---|---|---|---|---|---|
| `services/billing` | `team:payments-eng` (CODEOWNERS) | `team:payments-eng` (34 non-bot commits, 22 PR reviews) | `team:payments-oncall` | 3 days ago | Active `[confirmed]`[^git-hist] |
| `services/fx-adapter` | `team:core-platform` (CODEOWNERS) | `team:core-platform` (11 commits) | `team:platform-sre` | 14 days ago | Active `[confirmed]`[^git-hist] |
| `jobs/reconciliation` | None | **None** (0 non-bot commits in 19mo) | `team:finops-ops` `[inferred]` | 19 months ago | **Orphan** `[confirmed]`[^git-hist] |

## Decision Rights & Governance Gates
| Decision | Approver | Consulted | Mechanism & Lead Time |
|---|---|---|---|
| Merge to `main` (`services/billing`) | 1 `team:payments-eng` CODEOWNER | — | Branch protection (same day) |
| Schema migration (`payments-db`) | `team:dba` | `team:payments-eng` | DBA ticket (~3–5d; see `change-control-navigation`) |
| Non-standard prod release / freeze waiver | `team:release-cab` | `team:payments-oncall` | CAB submission (5 business days) |

## Team Channels & Etiquette
*(Role aliases and approved group channels only — keep individual contacts in the corporate directory.)*

| Team / Role | Scope | Channel | Timezone | Etiquette |
|---|---|---|---|---|
| `team:payments-eng` (Review Lead) | `services/billing` | `#payments-eng` | UTC+0 | Post design summary before opening PR |
| `team:payments-oncall` | Live refund runtime & alerts | `#payments-oncall` | Follow-the-sun | Notify 24h before flag flips or deploys |
| `team:dba` | `payments-db` migrations | `#dba-reviews` | UTC-5 | Attach `EXPLAIN` plan to migration ticket |

## Gaps and unknowns
- Operational on-call escalation path for orphaned `jobs/reconciliation` is `[unverified]` — owner `team:delivery-lead` to confirm with `team:finops-ops` before any change touching `OrderPlaced`.
- Informal veto holders outside `CODEOWNERS` for Q4 freeze exceptions are `[unverified]` — verify during `change-control-navigation`.

## Related concepts
- System map: [02-system-map.md](/02-system-map.md)
- Governance schedule: `change-control-navigation`
- SME interviews: `knowledge-interview`

[^git-hist]: Non-shallow `git log` (12mo, bots filtered) and merged PR reviews at `payments-api@a3f9c1`.
```

## Common traps

- **Trusting `CODEOWNERS` or the org chart** without verifying recent non-bot commit/PR activity.
- **Running history checks on a shallow clone** and mistaking missing history for orphaned code.
- **Mapping merge reviewers while forgetting the 02:00 on-call/operational owner.**
- **Writing individual names or personal emails** into `02b-ownership.md` instead of aggregated team/role aliases.
