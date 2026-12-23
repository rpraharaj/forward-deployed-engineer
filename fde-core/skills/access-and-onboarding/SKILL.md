---
name: access-and-onboarding
description: "Produce a tracked access register and critical-path onboarding plan covering credentials, PAM/JIT elevation, AI-agent egress allowlists, smoke-tests, workarounds, and revocation impact. Use on day one at a new client, when blocked on VPN/repos/DB/CI grants, or when someone says 'I am still waiting for access'. Not for app login bugs (incident-triage), CAB approvals (change-control-navigation), or stakeholder time blockers (escalation-and-renegotiation)."
---

# Access and onboarding

The most reliably underestimated part of an enterprise engagement.

## Why this exists

FDEs routinely lose one to two weeks to access — not because approvals are slow in aggregate, but because they are discovered **serially**: request repo access, wait three days, discover you also need the artifact registry, wait four more days, then find the database grant requires a training module and a ticket in a system you lack an account for. Requested in parallel on day one, the same set often lands in under a week. This skill front-loads discovery, verifies grants actually work, and keeps unblocked work moving while approvals clear.

## When this applies / when it doesn't

**Applies:** First days at a new organization or system; blocked on any permission, credential, network/egress allowlist, or environment; widening scope into new systems; waiting on an item without a named approver or expected date.
**Does not apply:** You already have every verified grant for a short task; the blocker is a person's time or priority rather than a permission (`escalation-and-renegotiation`); a deploy is held by a change board (`change-control-navigation`); application login code is broken (`incident-triage`).

## Prerequisites

Resolve `<workspace>` before reading or writing artifacts: read `../_shared/workspace-conventions.md` and `../_shared/okf-conventions.md`. Preserve existing sections when appending.

- `<workspace>/00-engagement.md` — the archetype filters what access is needed. If missing, offer `fde-orient` first; without the archetype you request either too much (slowing security review) or too little.
- `<workspace>/02b-ownership.md` — if present, names system owners and approvers.

## Procedure

### 1. Enumerate what this engagement needs (least privilege first)

Work from the candidate list and mark each **needed / not needed / unsure**, filtered by the charter archetype. Request read-only before write; requesting unjustified prod-write on day one slows every approval.

- **Foundation & egress:** VPN / VDI / jump host; SSO + MFA; chat channels; **AI-agent / tool egress allowlists** (proxy rules, approved model gateway, package mirrors, MCP or API endpoints permitted under customer policy).
- **Source & build:** Repo read on every touched repo; write/fork rights and branch protection rules; CI/CD view/trigger and secret *names* (never values); artifact registry read/publish; code-quality or license gates.
- **Runtime, data & elevation:** Environments (dev/test/staging/prod); read-only DB grants; vault/secrets paths (locations only); cloud console scoped to project; APM/logs/metrics; brokers/queues; feature flags; **PAM / JIT ephemeral elevation** (CyberArk, AWS SSO/PIM, Teleport, break-glass workflow and session duration).
- **Organizational & human:** Ticket project, wiki space, service catalogue, change-control tooling, on-call/vendor portals; introductions to system owners (`02b-ownership.md`), an onboarding buddy, and decision ceremonies.

### 2. Map approver, lead time, chained prerequisites, and revocation impact

For every needed item record: **approver role** (specific role/team, never "IT"), **request path** (portal/ticket/form), **lead time with confidence tag** (`[confirmed]` from recent ticket/new joiner, `[inferred]` from org norm, `[unverified]` if guessed), **chained prerequisites** (manager sign-off, compliance training, prerequisite account), and **revocation impact** (what breaks or loses ownership when this grant expires at offboarding — feeds `handover-pack`).

### 3. Sequence by descending lead time

Order draft requests by longest lead time first, even if needed weeks later (e.g., prod read-only DB grant requiring training + dual approval starts day one). Prepare independent requests in parallel. Submit only through the approved route with explicit authorization for the action and recipients.

### 4. Verify grants with a smoke-test (`granted-verified`)

A closed ticket is **not** working access. IAM propagation, IP allowlists, MFA groups, or missing DB schema grants fail silently until tested. Run a read-only smoke-test (e.g., `git ls-remote`, `SELECT 1`, read-only API `GET`, PAM checkout dry-run) before promoting status from `granted-untested` to `granted-verified`.

### 5. Find workarounds and maintain an unblocked queue

For each blocked item ask: *what gives eighty percent of this safely?*

| Blocked on | Frequently available workaround |
|---|---|
| Production DB | Read replica, staging with representative shape, or owner-run sanitized query |
| Prod deploy / PAM | Pair with an authorized deployer — faster than approval and builds trust |
| Repository | Mirror in internal registry or colleague walkthrough |
| Monitoring / logs | Exported dashboard JSON or owner-shared panel snapshots |
| Real data | Synthesized fixtures via `test-data-strategy` |

Record the workaround *and* keep the primary request open. Maintain a visible queue of unblocked work (`../_shared/enterprise-constraints.md`): reading available code, drafting specs, preparing interview questions.

### 6. Track, chase on the date, and stop

Give every pending item an **expected-by date**. When it passes, draft one polite chase citing the ticket ref (send only when authorized). Two unanswered chases past the date become factual evidence for `escalation-and-renegotiation`.

**Stop** for today when every *needed* item has: an approver role, request path, ticket ref (or explicit reason it cannot be filed), lead time tagged `[confirmed]`/`[inferred]`/`[unverified]`, expected-by date, revocation impact, and either a verified smoke-test (`granted-verified`) or a workaround + unblocked work item. Granted is not the stop — requested, verified-where-landed, and tracked is.

## Output template

Write to `<workspace>/00b-access.md`:

````markdown
---
type: Access Register
title: Access register — <engagement>
description: Tracked credentials, PAM/JIT elevation, egress allowlists, workarounds, and offboarding revocation impact.
tags: [onboarding, access, critical-path]
status: live
generated:
  by: fde-skills/access-and-onboarding
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: charter
    resource: ./00-engagement.md
    title: Engagement charter
  - id: tickets
    resource: "ITSM/IAM access queue (TICKET-102, DBA-441, SEC-209)"
    title: Access requests and smoke-test logs
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA>
x-fde-confidence: "Repo read confirmed via smoke-test; DB and PAM lead times inferred from recent team tickets; egress proxy unverified"
x-fde-owner: "team:fde-delivery"
x-fde-skill: access-and-onboarding
---

# Access register — <engagement>

## Executive verdict
One of four required grants is `granted-verified` `[confirmed]`[^tickets]. Critical path is the read-only production DB grant (~10 business days `[inferred]`[^tickets]), chained behind mandatory data-privacy training. Staging replica workaround and code review keep week-one delivery unblocked.

## Critical-path dependencies

```mermaid
flowchart LR
  T["Privacy training (2d, confirmed)"] --> DB["Prod DB RO grant (10d, inferred)"]
  SSO["SSO + MFA (granted-verified)"] --> Repo["Repo read: billing-service (granted-verified)"]
  SSO --> PAM["Staging PAM/JIT role (pending, 3d inferred)"]
  SSO --> Egress["AI-agent model gateway allowlist (blocked, unverified)"]
```

## Register

| # | Access | Scope / PAM / Egress | Status | Approver | Ref | Expected | Lead time | Workaround | Revocation impact |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Repo read: `billing-service` | Read-only SSH | `granted-verified` | Platform Lead (`team:platform`) | TICKET-102 | 2026-03-04 | 2d `[confirmed]` | — | None; personal grant |
| 2 | Prod DB read-only | Read replica, 2h JIT | `pending` | DBA Lead (`team:dba`) | DBA-441 | 2026-03-18 | ~10d `[inferred]` | Staging replica (24h stale) | Transfer saved queries to `team:payments-eng` |
| 3 | Staging deploy (PAM/JIT) | Ephemeral 1h elevation | `workaround-in-use` | Release Lead (`team:release`) | PAM-88 | 2026-03-10 | ~3d `[inferred]` | Pair with Release Engineer (`team:release`) | Ensure >=2 permanent holders in `09-handover.md` |
| 4 | Model gateway egress | Approved LLM proxy allowlist | `blocked` | SecOps (`team:secops`) | SEC-209 | 2026-03-14 | unknown `[unverified]` | Local deterministic scripts | Remove temporary IP/egress rule at offboarding |

**Statuses:** `granted-verified` · `granted-untested` · `pending` · `workaround-in-use` · `blocked` · `not-needed`

## Smoke-test verification log

```bash
# Item #1 verified 2026-03-04 [confirmed]
git ls-remote origin HEAD   # -> 4f8a1c9 refs/heads/main (exit 0)
```

## Chained prerequisites
- **Item #2 (Prod DB RO):** Requires Privacy Module PRV-101 completion before `team:dba` queue begins `[confirmed]`[^tickets].

## Unblocked work queue
1. Run `repo-recon` and `requirements-to-spec` on `billing-service` (unblocked).
2. Draft `03c-test-data.md` using staging schema shapes (unblocked).

## Chase log
| Date | Item | Action | Outcome |
|---|---|---|---|
| 2026-03-04 | #4 | Confirmed ticket routed to `team:secops` queue | Awaiting proxy policy owner |

## Gaps and unknowns
- Exact SLA for `team:secops` egress allowlist (`SEC-209`) is `[unverified]` — owner: Platform Lead (`team:platform`).
- Whether PAM session logs satisfy CAB audit trail is `[unverified]` — verify in `08b-change-control.md`.

## Related concepts
- [Engagement charter](./00-engagement.md)
- [Ownership map](./02b-ownership.md)
- [Handover pack](./09-handover.md)
````

## Common traps

- **Requesting serially** instead of filing independent requests in parallel ordered by descending lead time.
- **Trusting a closed ticket without a smoke-test** — `granted-untested` hides missing RBAC roles, VPN routes, and egress blocks until launch week.
- **Forgetting PAM/JIT and AI-agent egress** until the first automated tool or deployment hits a silent proxy timeout.
- **Letting workarounds become permanent** or omitting **revocation impact**, leaving broken access on the Monday after handover.
