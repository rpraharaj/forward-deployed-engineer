---
name: discovery-workshop
description: "Plan, facilitate, or synthesize a multi-stakeholder discovery workshop to resolve competing definitions, exceptions, and handoffs. Use when running a cross-team alignment session, settling conflicting business rules, or synthesizing workshop notes into ratified decisions. Not for single-expert interviews (knowledge-interview), shadowing daily work (workflow-discovery), or writing formal specs (requirements-to-spec)."
---

# Discovery workshop

**Maturity:** Stable procedure for multi-group decision alignment. Verify decisions, attendance, and authority in the target engagement.

## Why this exists

Unstructured alignment meetings fail predictably: the highest-paid person anchors the room in minute three, quiet operators keep real exception paths to themselves, defensive legacy owners stall change by citing unverified constraints, and everyone leaves assuming agreement that absent decision makers later overturn. A structured workshop isolates one answerable decision, captures independent positions before debate, tests competing rules against concrete edge cases, and closes with an explicit ratification path rather than implied consent.

## When this applies / when it doesn't

Use when two or more teams disagree on scope, ownership, definitions, or exception handling and need a bounded joint decision.

- **Single expert interview** → use `knowledge-interview` *(fde-core)* when eliciting facts from one SME.
- **Observing real work** → use `workflow-discovery` *(fde-core)* when mapping step-by-step operations from live cases.
- **Writing formal specifications** → hand confirmed workshop decisions to `requirements-to-spec` *(fde-core)* rather than turning workshop notes into an unverified spec.

## Prerequisites

**Standalone workspace, OKF v0.3, evidence, and authority rules** (self-contained when `fde-core` is absent):
- **Workspace resolution:** Use `FDE_WORKSPACE` if set (an unavailable explicit path blocks fallback). Otherwise check only `.fde/` at the repo root and exact sibling `../<repo-name>-fde/` (ask if both exist; verify charter repository/location before use). If neither exists, agree a workspace and create a minimal charter (or run `fde-orient` when installed).
- **OKF v0.3 contract:** Open the artifact with valid YAML frontmatter (`type: Discovery Record`, `title`, `description`, `tags`, `status` — `draft | reviewed | stable | approved | deprecated` with `superseded_by` when deprecated, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`). Preserve existing sections and `x-*` keys on updates.
- **Evidence & privacy:** Tag claims inline with `[confirmed]`, `[inferred]`, or `[unverified]` plus `[^src]` footnotes pointing to `sources[]`. Use team roles (`team:ops`) and approved reviewer IDs (`human:rev-104`); never write secrets, credentials, personal emails/PII, or candid remarks about colleagues.
- **Authority & fallback:** Prepare drafts by default; send invitations, agendas, or ratification packets only after explicit user authorization. If another pack is unavailable, record missing upstream context in `x-fde-confidence` and proceed without inventing facts.

**Skill-specific inputs:** Identify the active **mode** (**Plan**, **Facilitate**, or **Synthesize**), the target decision, available timebox, participant roles, decision rights (decider, recommender, ratifier, consultee), and permitted case summaries.

## Procedure

### 1. Select mode and run 48h pre-work + decision-rights check

Declare the mode explicitly so planned items never read like completed events:
- **Plan mode:** Produce a timed facilitation script, pre-work packet, and blank decision/ratification record. Leave attendance, statements, and decisions `pending`.
- **Facilitate mode:** Guide live prompts, enforce the timebox and parking lot, and capture verbatim positions, dissent, and read-back.
- **Synthesize mode:** Reconcile supplied notes/transcripts into decisions, unresolved dissent, and an async ratification packet without inventing missing statements.

At **T-48h**, confirm three prerequisites before inviting the room: (a) one answerable decision statement and explicit out-of-scope list, (b) named decision rights — if the authorized decider cannot attend, downgrade the room's mandate to a *recommendation with explicit options* and identify the ratifier, and (c) a neutral 1-page pre-read containing 2–3 sanitized contrasting cases (one normal, two exceptions).

### 2. Run anti-anchoring 5-minute silent pre-writes

Never open debate by asking "What does everyone think?" — the senior-most voice anchors the room immediately. Start the core decision block with **5 minutes of silent, independent written input** (sticky notes, shared doc columns, or structured prompts) where each role records:
1. Their team's current rule or timestamp/trigger for the neutral case.
2. The single biggest failure mode if another team's rule wins.
3. One concrete piece of evidence that would change their position.

Read all silent responses aloud neutrally before opening discussion so quiet operators and dissenting teams land on equal footing.

### 3. Drive concrete exception walkthroughs

Abstract principles ("orders should be clean") hide conflict; concrete exceptions expose it. Walk every group through the **exact same edge case** using targeted prompts:
- *"When [Event X] arrives after [Step A] but before [Step B], what exact action does your team execute today, and in which system?"*
- *"Which timestamp, status, or artifact do you treat as authoritative — and where is that rule written or enforced?"*
- *"If we adopt Team B's cutoff, what breaks in your queue, SLA, or audit trail?"*
- *"Is this constraint a hard regulatory/system invariant, a historical habit, or a staffing workaround?"*

Classify every disagreement into one of four buckets: **definition**, **policy/authority**, **missing evidence**, or **competing objective**. Never use a room vote to settle policy or missing evidence; a vote only surfaces preference unless the voter holds formal authority.

### 4. Enforce the parking lot and handle defensive legacy owners

- **Parking-lot enforcement:** Whenever a topic drifts outside the single decision statement, capture it immediately in the **Parking Lot** table (topic, raising role, target owner, follow-up date) and return to the clock within 30 seconds. Do not promise to solve parked items in-session.
- **Defensive legacy owners:** Legacy owners often resist because they carry 2am operational risk for undocumented workarounds. Validate their institutional memory first (*"Your team catches the failure today — help us capture the exact edge case so any change doesn't break you"*), separate *what the system currently does* (`[confirmed]` via code/logs or `[unverified]` pending check) from *whether the constraint is permanent*, and avoid putting personal blame or team friction into the artifact.

### 5. Close with read-back and an async ratification packet

Reserve the final 10 minutes for verbatim read-back: exact decision or options, named dissent, unresolved evidence checks, owners, and due dates. When any required decider is absent or needs review time, issue a draft **Async Ratification Packet** containing:
- Exact proposed decision and the rejected alternative(s) with trade-offs.
- Named ratifier (`human:<id>` or `team:<role>`) and an explicit **escalation deadline** (e.g., 72 business hours).
- **Never treat silence as consent:** state explicitly that no response by the deadline flips the decision to `blocked — escalated to <sponsor role>`, not `approved`.

Route confirmed scope and accepted rules to `requirements-to-spec` *(fde-core)* when installed.

**Stop** at the timebox with every material disagreement resolved or assigned a named owner, evidence check, and escalation deadline (or in Plan mode, with a ready-to-run agenda and blank decision tables). Never record an absent owner's approval without documented evidence.

## Output template

Write `<workspace>/engage/workshop-<topic>.md` (example populated with synthetic data):

```markdown
---
type: Discovery Record
title: Discovery workshop — Order cancellation cutoff alignment
description: Multi-team workshop aligning warehouse and support on post-pick order cancellation authority and timestamps.
tags: [engage, workshop, order-cutoff]
status: draft
generated:
  by: fde-skills/discovery-workshop
  at: "2026-06-10T15:00:00Z"
sources:
  - id: pre-read
    resource: /discovery/workflow-order-fulfillment.md
    title: Order fulfillment workflow notes
  - id: wms-code
    resource: "src/wms/dispatch_gate.py:42-78"
    title: WMS dispatch lock logic
x-fde-engagement: acme-fulfillment
x-fde-source-revision: fulfillment-svc@a1b2c3d
x-fde-confidence: "WMS lock behavior [confirmed]; support SLA exception policy [inferred] pending Ops Director ratification."
x-fde-owner: "team:fde-delivery"
x-fde-skill: discovery-workshop
---

# Discovery workshop — Order cancellation cutoff alignment

**Executive Verdict:** Warehouse (`team:wms-ops`) and Support (`team:customer-support`) provisionally aligned on treating `pack_sealed_at` as the hard cancellation cutoff [inferred: workshop consensus, 2026-06-10], replacing an undocumented 15-minute phone workaround. Final policy authority sits with `team:ops-director` (absent); an async ratification packet is drafted with a 2026-06-13 17:00 UTC escalation deadline (silence escalates — never approves).

## Mode, scope, and decision rights

- **Mode:** Facilitate (live 60-min session) · **Decision question:** Which timestamp makes an order non-cancellable without physical restock?
- **Out of scope:** Carrier label refund automation (parked) · **Authorized ratifier:** `team:ops-director` (absent — recommendation only).

## Timed agenda and anti-anchoring plan

| Window | Block | Method & prompts | Evidence captured |
|---|---|---|---|
| 00–05m | Frame & rules | Confirm single question, out-of-scope boundary, and ratification path | Scope check |
| 05–10m | Silent pre-write | Independent written rule, top failure risk, and falsifier per role | Unanchored positions |
| 10–35m | Exception walkthrough | Walk Synthetic Case #2 (cancel received after pick, before pack seal) | Concrete actions & citations |
| 35–50m | Option trade-offs | Classify conflicts (definition / policy / evidence / objective) | Decision & dissent log |
| 50–60m | Read-back & close | Confirm wording, parking lot, owners, and ratification deadline | Agreed next steps |

```mermaid
flowchart LR
  Pre["T-48h Pre-read & Rights Check"] --> Silent["5m Silent Pre-Write"]
  Silent --> Case["Exception Walkthrough"]
  Case --> Classify["Classify Conflict"]
  Classify --> Readback["Read-back & Parking Lot"]
  Readback --> Ratify["Async Ratification (No Silent Consent)"]
```

## Decision, dissent, and ratification log

| Issue | Conflict type | Positions & evidence | Disposition / dissent | Ratifier & deadline |
|---|---|---|---|---|
| Hard cancel cutoff | Policy / definition | `team:wms-ops`: `pick_started_at` avoids unpack labor; `team:customer-support`: `carrier_handoff_at` cuts refund calls. Code locks edits at `pack_sealed_at` [confirmed: `src/wms/dispatch_gate.py:42-78`][^wms-code]. | Recommend `pack_sealed_at` + automated restock ticket. Dissent: `team:wms-ops` flags peak-hour unpack load [inferred]. | `team:ops-director` by 2026-06-13 17:00 UTC (silence = escalate to `team:vp-ops`) |

## Parking lot

| Parked topic | Raised by | Target owner | Revisit date |
|---|---|---|---|
| Automated carrier label voiding | `team:customer-support` | `team:integrations` | 2026-06-24 |

## Gaps and unknowns

- Peak-hour post-pick cancellation volume is `[unverified]` — `team:wms-ops` to export 30-day synthetic count before 2026-06-12 so `team:ops-director` can ratify with volume evidence.

## Related concepts

- [Engagement Charter](/00-engagement.md)
- [Order Fulfillment Workflow](/discovery/workflow-order-fulfillment.md)
- [Requirements Specification](/03-requirements.md) *(downstream target after ratification)*
```

## Common traps

- **Opening with an open floor:** Letting the senior-most sponsor speak first anchors every subsequent role; always run the 5-minute silent pre-write first.
- **Treating silence as consent:** Sending notes with "approved unless you object by Friday" creates phantom sign-off that breaks mid-build; silence must trigger escalation.
- **Debating abstract principles:** Teams agree on "fast and accurate" while holding incompatible edge-case rules; force every debate through one concrete exception.
- **Conflating Plan, Facilitate, and Synthesize modes:** Filling in anticipated decisions during Plan mode produces fabricated evidence; leave outcome tables blank until observed.
- **Arguing with defensive legacy owners:** Dismissing manual workarounds alienates the people holding real risk knowledge; document the underlying hazard first, then separate current habit from hard invariant.
- **Letting the parking lot stay vague:** Parking a topic without an owner and revisit date guarantees the same argument hijacks the session 15 minutes later.
- **Recording colleague commentary:** Writing candid opinions about uncooperative teams into a durable workspace artifact damages trust; record only positions, constraints, and decision rights.
