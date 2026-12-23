---
name: handover-pack
description: "Consolidate an engagement into a receiver-tested handover pack with refreshed working guide, citation-drift audit, OKF bundle validation/index refresh, honest open risks, expiring certs/feature flags, tacit knowledge, and access revocation plan. Use two weeks before rotating off or handing over work in progress. Not for hands-on operational capability transfer (enablement-handoff) or end-user rollout (adoption-plan)."
---

# Handover pack

Making the work — and its honest risk register — outlive you.

## Why this exists

Every FDE eventually leaves. The default handover (a rushed meeting and a branch link) decays within months because the awkward truths — untested rollbacks, unanswered downstream teams, expiring flags, tacit deploy quirks, and access that dies when you leave — get smoothed away. Starting two weeks before departure lets a real receiver test the pack while you can still close every gap they hit.

## When this applies / when it doesn't

**Applies:** Engagement ending or rotating off; someone taking over work in progress; contract/phase boundary — **start two weeks out, not in the final days**.
**Does not apply:** Short tasks where existing workspace artifacts already serve as the handover; hands-on team capability transfer (`enablement-handoff` runs in parallel from midpoint); end-user process transition (`adoption-plan`).
**Fast-path / Timeboxed mode (60 min):** For a sudden rotation, complete **What was done**, **Open risks**, **Expiring certs/flags**, **Tacit knowledge**, and **Access revocation** (`00b-access.md`) first, run `fde-okf.py validate` + `index --write`, and mark the live walkthrough `[unverified]`.

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and `../_shared/okf-conventions.md`. Read `../_shared/agent-context.md`.

- All existing `<workspace>/` artifacts, especially `00b-access.md`, `09b-enablement.md`, `STATUS.md`, and runbooks. Never include unapproved personal names or secrets — use role aliases.

## Procedure

### 1. Start two weeks out and identify the actual receiver

Establish who inherits maintenance, what they already know, and what is foreign. If no receiving owner exists yet, surface **unowned system** as Risk #1 and escalate via `escalation-and-renegotiation`.

### 2. Refresh the working guide (`../_shared/agent-context.md`)

Preserve and extend the team's existing project instruction file (or `<workspace>/repo-guide.md`) in its voice, under ~200 lines: verified build/test commands + workarounds, layout map, non-default conventions, landmines, and secret *locations*.

### 3. Audit citation drift, consolidate artifacts, and validate the OKF bundle

Sort artifacts: promote runbooks/ADRs/env-guide into repo docs (only if repo edits are authorized); keep evidence in `<workspace>/`; mark obsolete files `status: deprecated` with `superseded_by` (never silently delete).

Run the **2-command git citation-drift audit** comparing recorded artifact SHAs against `HEAD`:

```bash
git rev-list --count <recorded-SHA>..HEAD
git diff --stat <recorded-SHA>..HEAD
```

Re-verify load-bearing `path:line` citations on drifted files or flag drift explicitly. Refresh `<workspace>/STATUS.md` links, owner, remaining permissions, and exact next step. Then validate OKF v0.3 conformance, link integrity, freshness, and secret hygiene, and regenerate `<workspace>/index.md`:

```bash
python3 /path/to/forward-deployed-engineer/scripts/fde-okf.py validate <workspace>
python3 /path/to/forward-deployed-engineer/scripts/fde-okf.py index <workspace> --write
```

### 4. Document open risks, expiring certs/flags, tacit knowledge, and revocation impact

Never tidy away bad news. Explicitly capture:
- Every remaining `[unverified]` assumption, unfixed issue, fragile area, unanswered dependency, and honest *"what I'd do differently"*
- **Expiring certs, tokens, & feature flags** — expiry/removal date, owner role, and blast impact if missed
- **Tacit knowledge** — plain list of quirks only you know (deploy dwell times, tribal contacts by role)
- **Access that will be revoked** — pull every item with non-empty `Revocation impact` from `<workspace>/00b-access.md`, naming who inherits each grant and what breaks Monday if nobody does
- Links to `outcomes/`, `adoption/`, `product/`, `ai/`, `08b-change-control.md`, `STATUS.md`, and `index.md` where present

### 5. Walk a receiver through live, keep acceptance pending, and STOP

Have the receiver navigate the pack live while you watch and fix gaps immediately (if no walkthrough occurred, tag `[unverified]`). Set a real, bounded post-departure contact window and fallback owner role. **Keep receiver acceptance `pending` until explicitly confirmed by the receiving owner.**

**Stop** when `09-handover.md`, refreshed working guide + `STATUS.md`, git drift audit, `fde-okf.py validate` + `index --write`, access revocation table, and receiver walkthrough/acceptance status are recorded.

## Output template

Write to `<workspace>/09-handover.md`:

````markdown
---
type: Stakeholder Brief
title: Handover pack — <engagement>
description: Consolidated engagement state, open risks, expiring certs/flags, tacit knowledge, artifact map, and revocation plan.
tags: [handover, offboarding, governance]
status: draft
generated:
  by: fde-skills/handover-pack
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: access
    resource: ./00b-access.md
    title: Access register and revocation impact
  - id: enable
    resource: ./09b-enablement.md
    title: Enablement handoff checklist
  - id: drift
    resource: "git rev-list --count 4f8a1c9..HEAD -> 3 commits; fde-okf.py validate -> 0 errors"
    title: Citation-drift and OKF bundle validation
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA>
x-fde-confidence: "Current state and OKF validation confirmed; FinOps ETL parser tolerance remains unverified"
x-fde-owner: "team:payments-eng"
x-fde-skill: handover-pack
---

# Handover pack — <engagement>

## Executive verdict
R1 (EUR/GBP refunds) is live at 100% and `team:payments-eng` has demonstrated staging deploy/rollback `[confirmed]`[^enable]. Three open risks require active ownership (unconfirmed FinOps ETL parser, active feature flag cleanup, and Team D v1 deprecation). Receiver walkthrough: *scheduled / pending explicit acceptance*.

## Current state & citation drift
- **Drift audit:** `3` commits since `02-system-map.md` SHA (`4f8a1c9`); zero edits to core refund paths `[confirmed]`[^drift].
- **OKF bundle:** `fde-okf.py validate` passed (0 errors); `index.md` & `STATUS.md` refreshed `[confirmed]`[^drift].

| Item | Status | Notes |
|---|---|---|
| R1 multi-currency refunds | Live (2026-03-19) | Flag `refund-currency` at 100% `[confirmed]` |
| R2 contract v2 | Live | `team:checkout` still on v1; no cutoff date agreed |
| R3 reporting | Descoped | Blocked on historical data — see `./adr/0009-reporting-scope.md` |

## Open risks — read this first
| # | Risk | Impact if triggered | Resolution | Owner |
|---|---|---|---|---|
| 1 | `finops-batch` positional parsing (`[unverified]`) | Silent month-end tie-out failure | 1h code read once `DBA-441` / repo read lands | **Unowned (escalate)** |
| 2 | `team:checkout` contract compatibility unconfirmed | Coordinated release needed if strict | Confirm parser behavior before v1 sunset | Eng Lead (`team:payments-eng`) |

## Expiring certs, tokens & feature flags
| Item | Expiry / Cleanup target | Owner | Impact if missed |
|---|---|---|---|
| Flag `refund-currency` | Remove by 2026-04-20 | Eng Lead (`team:payments-eng`) | Permanent dead branch + dual-path maintenance |
| Staging FX webhook cert | Expires 2026-06-15 | Platform Lead (`team:platform`) | Staging integration tests fail silently |

## Known issues, fragile areas & tacit knowledge
- **Fragile:** `RefundClient.java:47` (`MAX_RETRIES = 3`) is an incident fix (`INC-4471`); do not lower without gateway telemetry.
- **Tacit:** Staging deploys require ~90s dwell between migration and app rollout or health checks flake; FinOps Analyst (`team:finops`) holds primary context on legacy recon macros (original author departed).

## Where everything is *(keep only rows present in this workspace)*
| Artifact | Location |
|---|---|
| Bundle index & session status | `./index.md`, `./STATUS.md` |
| Working guide | `./repo-guide.md` (or existing project guide) |
| Access & change control | `./00b-access.md`, `./08b-change-control.md` |
| Deploy/rollback & ADRs | `./runbooks/deploy-refund-currency.md`, `./adr/` |
| System map & enablement | `./02-system-map.md`, `./09b-enablement.md` |
| Outcomes & adoption *(if present)* | `./outcomes/`, `./adoption/` |
| Product & AI artifacts *(if present)* | `./product/`, `./ai/` |

## Access that will be revoked (from `00b-access.md`)
| Grant | Scope / Location | Inherits | If nobody does |
|---|---|---|---|
| Staging PAM/JIT (`PAM-88`) | Deploy role | Payments Eng #1 & #2 (`team:payments-eng`) | Team cannot run staging rollbacks `[confirmed]`[^access] |
| Prod DB RO (`DBA-441`) | Read replica queries | Saved queries moved to `team:payments-eng` | Ad-hoc settlement checks stall |

## Superseded & what I'd do differently
- **Superseded:** `./05-delivery-plan.md` (v1) replaced by post-Slice-0 revision.
- **Do differently:** Request `finops-batch` read access in Week 1 alongside `billing-service`.

## Contact & receiver acceptance
- **Support window:** FDE available for Q&A until **2026-04-10**; thereafter Eng Lead (`team:payments-eng`).
- **Receiver acceptance:** `pending` — awaiting explicit sign-off by Eng Lead (`team:payments-eng`) after live walkthrough.

## Gaps and unknowns
- Receiver walkthrough not yet completed (`[unverified]` until live navigation finishes).

## Related concepts
- [Workspace index](./index.md)
- [Access register](./00b-access.md)
- [Enablement handoff](./09b-enablement.md)
````

## Common traps

- **Writing handover in the final 48 hours** or **marking receiver acceptance complete before explicit sign-off**.
- **Skipping the git citation-drift audit or `fde-okf.py validate`**, leaving stale SHAs and broken links behind.
- **Omitting expiring certs/feature flags** or **failing to cross-check `00b-access.md` for grants that die when you leave**.
