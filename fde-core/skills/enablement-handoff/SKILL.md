---
name: enablement-handoff
description: "Design and verify hands-on capability transfer so the receiving technical team can operate, debug, deploy, roll back, and extend what you built unaided, using a 4-stage ladder (Shadow -> Co-drive -> Reverse-shadow -> Solo) and bus factor >= 2 for critical ops. Use from engagement midpoint when knowledge has concentrated or a team inherits unfamiliar systems. Not for written handover docs (handover-pack) or end-user workflow rollout (adoption-plan)."
---

# Enablement handoff

Leaving a technical team that can carry on without you.

## Why this exists

`handover-pack` produces documents; reading a runbook and having executed one are different states. An FDE working solo concentrates knowledge further every week until departure leaves a brittle system that decays within a month. Enablement must start at the **engagement midpoint**, deliberately shifting keyboard time to the receiving team while you are still present to watch them succeed — or hit gaps you can still fix.

## When this applies / when it doesn't

**Applies:** Engagement is approaching midpoint or close and a permanent team must maintain it; knowledge has concentrated in the FDE; a team inherits an unfamiliar stack or component; capability transfer is part of the engagement goal.
**Does not apply:** Throwaway spikes; a receiving team that already owns the domain; writing consolidated documentation (`handover-pack`); end-user business process rollout (`adoption-plan`).
**No receiving team or zero capacity?** That is an organizational blocker, not a reason to skip enablement — escalate immediately via `escalation-and-renegotiation` and record the unstaffed risk in `09-handover.md`.

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and `../_shared/okf-conventions.md`. Use role aliases, never unapproved personal PII.

- `<workspace>/02b-ownership.md` — who is inheriting the system and key partner contacts
- `<workspace>/01-environment.md` and `<workspace>/runbooks/deploy-*.md` — what they must run
- **Do not wait for `09-handover.md`.** Enablement begins at midpoint; handover links here.

## Procedure

### 1. Define the verifiable capability syllabus (and Bus Factor >= 2)

List concrete things the team must **do** — never vague "understands X":
- Run locally, pass tests, and ship a representative change
- Execute a deploy and a rollback (`deploy-runbook`)
- Diagnose and mitigate the top 1–2 failure modes
- Extend the core pattern (e.g., adding a second currency, connector, or rule)
- Recognize escalation boundaries and reach the right owner

Require **Bus factor >= 2** (at least two engineers reaching Reverse-shadow or Solo) for every critical operational capability (deploy, rollback, incident triage). One enabled person is a single point of failure.

### 2. Calibrate baseline and verify real capacity

Ask what the receiving team already knows — teaching fundamentals to seniors wastes trust, and skipping prerequisites loses newcomers. Confirm **protected calendar capacity** with their manager. If no named engineers have allocated time, raise it via `escalation-and-renegotiation` immediately rather than running performative briefings.

### 3. Climb the 4-stage transfer ladder from midpoint

Move each critical capability deliberately up four observable stages:

| Stage | Who drives | Verification standard |
|---|---|---|
| **1. Shadow** | FDE drives and narrates | Receiver observes real execution; `[inferred]` readiness only |
| **2. Co-drive** | Paired; receiver drives key steps | FDE navigates; receiver runs commands and edits code |
| **3. Reverse-shadow** | Receiver drives end-to-end | FDE stays silent unless safety-gated; fixes runbook gaps found |
| **4. Solo** | Receiver completes unaided | PR merged or staging deploy/rollback passed without FDE help -> `[confirmed]` |

From midpoint onward, leave genuine representative work for them (e.g., the 2nd and 3rd instances of a pattern). The extra time spent pairing *is* the deliverable.

### 4. Rehearse pressure paths and transfer relationships

Have the receiving team execute staging deploy + rollback (timed; satisfies `deploy-runbook` rehearsal) and diagnose one simulated failure in staging. Send written warm introductions (drafted and authorized first) to the partner contacts who unlocked you (platform, DBA, downstream teams) and record them in `02b-ownership.md`.

### 5. Confirm with evidence tags — and stop

Tag every capability strictly by evidence:
- `[confirmed]` — receiver executed Reverse-shadow or Solo while observed (cite PR, staging run, or drill date)
- `[inferred]` — completed Co-drive or analogous task, not yet solo
- `[unverified]` — only discussed, presented, or read; **never claim confirmed**

**Stop** when every critical capability has a recorded stage, bus-factor count, evidence tag, transferred relationship list, explicit escalation boundaries, and honest `Still needed` gaps (or an active escalation if unstaffed).

## Output template

Write to `<workspace>/09b-enablement.md` (`09-handover.md` links here; do not merge them):

````markdown
---
type: Stakeholder Brief
title: Enablement handoff — <engagement>
description: Four-stage technical capability transfer checklist, bus-factor coverage, transferred relationships, and remaining gaps.
tags: [enablement, handoff, operations]
status: draft
generated:
  by: fde-skills/enablement-handoff
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: own
    resource: ./02b-ownership.md
    title: System ownership map
  - id: runbook
    resource: ./runbooks/deploy-refund-currency.md
    title: Production deploy and rollback runbook
  - id: drills
    resource: "PR #431, staging deploy/rollback drill (2026-03-19), fault drill (2026-03-20)"
    title: Observed enablement exercises
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA>
x-fde-confidence: "5 of 6 capabilities confirmed via Reverse-shadow/Solo drills; prod deploy bus factor = 1 (gap flagged)"
x-fde-owner: "team:payments-eng"
x-fde-skill: enablement-handoff
---

# Enablement handoff — <engagement>

## Executive verdict
`team:payments-eng` has reached **Solo / Reverse-shadow** on local changes, staging deploy/rollback, and failure diagnosis `[confirmed]`[^drills]. Two gaps remain before full independence: zero engineers have executed a **production** deploy (SoD-paired first run planned), and FinOps reconciliation context sits at **bus factor = 1** (`[inferred]` risk).

## Capability checklist (4-stage ladder)
| # | Capability | Highest stage | Bus factor | Evidence & confidence | Notes |
|---|---|---|---|---|---|
| 1 | Local build, test & code change | **Solo** | 2/2 | PR #431 merged unaided `[confirmed]`[^drills] | Payments Eng #1 & #2 (`team:payments-eng`) |
| 2 | Deploy to staging | **Reverse-shadow** | 2/2 | 2026-03-18, 12m `[confirmed]`[^drills] | Found & fixed step 4 typo in runbook |
| 3 | Execute rollback | **Reverse-shadow** | 2/2 | 2026-03-19, 4m 10s `[confirmed]`[^drills] | Matches `deploy-refund-currency.md` |
| 4 | Diagnose pool exhaustion | **Reverse-shadow** | 2/2 | 2026-03-20 drill, 15m `[confirmed]`[^drills] | Located alert + runbook branch |
| 5 | Extend to new currency (GBP) | **Solo** | 1/2 | PR #431 `[confirmed]`[^drills] | Pair Eng #2 on next currency for BF >= 2 |
| 6 | Escalation boundaries & FinOps recon | **Co-drive** | 1/2 | Walkthrough only `[inferred]` | Written checklist pending drill |

## Work completed by receiving team
- Added GBP currency rule end-to-end (PR #431, zero FDE edits) `[confirmed]`[^drills].
- Authored runbook verification steps 4–8 after staging rehearsal `[confirmed]`[^runbook].

## Relationships transferred
| Contact role | Scope | Introduction status |
|---|---|---|
| Platform Lead (`team:platform`) | Artifact registry, CI runners, PAM | Introduced 2026-03-15 in `#payments` `[confirmed]` |
| DBA Lead (`team:dba`) | Schema lock reviews, `V219` migration | Introduced 2026-03-17 `[confirmed]` |

## Escalation boundaries
- Escalate schema locks on >10M-row tables to `team:dba`; escalate cross-team contract breaks to `team:checkout` + `team:release-mgmt`.

## Gaps and unknowns
- **Prod deploy untested by team (`[unverified]`):** Pair first prod release with On-Rota Release Engineer (`team:release-mgmt`).
- **Bus factor = 1 on FinOps reconciliation (`[inferred]`):** Schedule Reverse-shadow with Payments Eng #2 before handover close; escalate capacity block via `escalation-and-renegotiation` if unscheduled by 2026-03-26.

## Related concepts
- [Ownership map](./02b-ownership.md)
- [Deploy runbook](./runbooks/deploy-refund-currency.md)
- [Handover pack](./09-handover.md)
````

## Common traps

- **Starting enablement in the final week** after months of solo delivery.
- **Counting a slide demo or walkthrough as `[confirmed]`** — only Reverse-shadow or Solo proves capability.
- **Accepting bus factor = 1** on deploy/rollback, or failing to escalate an unstaffed receiving team via `escalation-and-renegotiation`.
