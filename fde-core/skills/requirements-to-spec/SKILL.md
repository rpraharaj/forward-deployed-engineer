---
name: requirements-to-spec
description: "Convert a vague ask, ticket, or meeting notes into a testable specification (03-requirements.md) separating verbatim ask from underlying need, with observable acceptance criteria, forbidden-actor permissions, out-of-scope boundaries, and top-surfaced assumptions. Use before estimating, designing, or grounding a feature. Not for mapping human workflows (workflow-discovery), picking which problem to solve (use-case-selection), or active incidents (incident-triage)."
---

# Requirements to spec

Converting ambiguous prose into something two engineers would build the same way and anyone can verify.

## Why this exists

FDEs rarely hear requirements directly from the user with the problem — asks arrive relayed through tickets or meeting notes, silently dropping context at every hop. "Add currency to refunds" sounds clear and conceals five unmade decisions.

This skill surfaces those decisions **before** code makes them silently, producing the testable contract that `feasibility-probe` grounds in code, `nfr-baseline` and `security-architecture-review` bound with non-functional/security controls, and `verification-plan` proves.

## When this applies / when it doesn't

Use for vague or one-line asks, relayed requirements, meeting notes needing structure, or before estimating/designing anything.

Skip for tickets with clear, testable acceptance criteria already written (verify testability and move on), active incidents (`incident-triage`), or pure read-only investigations.

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and follow `../_shared/okf-conventions.md`.

- `<workspace>/00-engagement.md` — sponsor, goal, and constraints
- `discovery/workflow-*.md`, `discovery/opportunities.md`, `outcomes/<initiative>.md` *(optional)* — read when present; if no problem is selected yet run `use-case-selection`, or `workflow-discovery` if the human process is unclear

## Procedure

### 1. Capture the ask verbatim with provenance

Record the exact original wording (redacting restricted data and labeling omissions) **before** interpreting it, along with role, channel, and date. A sponsor's written requirement and a corridor recollection carry different authority.

### 2. Uncover the underlying need

Ask: **what happens if we do not build this?** Often the real need is adjacent to the ask ("make the export faster" → "we need totals before the 09:00 standup"). Record both, and flag explicitly where they diverge.

### 3. Define permitted actors, forbidden actors, and observable change

For every requirement complete: **who** triggers it, **who is explicitly forbidden** (unauthorized roles, cross-tenant callers, unapproved actors), and **what is observably different outside the system**.

If you cannot name an observable external outcome (API field, persisted record, report line, emitted event, rejected 403), you cannot test it. Explicitly naming forbidden actors and tenant boundaries prevents authorization bugs from being treated as an afterthought.

### 4. Write testable acceptance criteria (happy, unhappy, and permission paths)

Match existing repo conventions (e.g., Gherkin) if present; otherwise use `Given / When / Then`. Each AC must be **observable, unambiguous, independent, and bounded** (no "etc.").

Deliberately specify **unhappy paths** (partial refund, unsupported currency, missing FX rate, pre-migration record) and **forbidden-actor paths** (wrong role or cross-tenant refund attempt returns HTTP 403 with zero state change). **Undecided unhappy paths stay in Open Questions — never invent business rules to make the table look complete.**

### 5. Write down what is explicitly out of scope

Scope disputes happen over unstated assumptions ("historical refunds will not be backfilled"). List adjacent features, channels, historical backfills, UI work, and environments excluded — with who agreed.

### 6. Separate requirements from pre-packaged designs

Unpack pre-designed asks ("add a Kafka topic" → "downstream finance needs refund notifications"). Distinguish real organizational constraints (platform standards, published contracts) from one person's design preference (push preferences to `solution-design`).

### 7. Surface assumptions and open questions near the top

Classify every unresolved point as either an **Assumption** (proceeding on a stated default — show impact if wrong and who confirms) or a **Blocking Open Question** (named answerer + asked date). **Place both sections right under `## Underlying need`** so skimming stakeholders see them immediately rather than buried at the bottom.

### 8. Confirm and hand off downstream

Draft the confirmation request for requester and sponsor (send only with explicit authorization), asking specifically about **Assumptions** and **Out of Scope**. Hand off explicitly to `nfr-baseline` (performance/data/audit targets), `security-architecture-review` (pre-build trust boundaries & threat model when touching sensitive data, auth, or external calls), and `feasibility-probe` (code grounding).

**Stop** once the verbatim ask, underlying need, top-surfaced assumptions/open questions, observable happy/unhappy/forbidden-actor ACs, out-of-scope boundaries, and confirmation status are written. Do not estimate effort or pick implementation architecture here.

## Output template

Write to `<workspace>/03-requirements.md`:

```markdown
---
type: Specification
title: Requirements Specification — Multi-Currency Refunds
description: Testable functional specification, top-surfaced assumptions, forbidden-actor rules, and scope boundaries for multi-currency refunds.
tags: [requirements, specification, acceptance-criteria, payments]
status: draft
generated:
  by: fde-skills/requirements-to-spec
  at: "2026-03-14T10:30:00Z"
sources:
  - id: ask-ticket
    resource: "Ticket PAY-418 submitted by Product Lead (team:payments-product), 2026-03-11"
    title: Original Feature Request PAY-418
  - id: charter
    resource: /00-engagement.md
    title: Engagement Charter
x-fde-engagement: payments-modernization
x-fde-source-revision: payments-api@a3f9c1
x-fde-confidence: "Happy-path ACs and out-of-scope list aligned with Product Lead [inferred]; pre-migration backfill and partial-FX rounding remain [unverified] pending sponsor confirmation."
x-fde-owner: "team:payments-product"
x-fde-skill: requirements-to-spec
---

# Requirements — Multi-Currency Refunds

## Executive Verdict
This spec decomposes PAY-418 ("add currency to refunds") into 4 testable acceptance criteria covering EUR/GBP refunds, pre-migration compatibility, and strict cross-tenant/role denial `[inferred]`[^ask-ticket]. **Two load-bearing items need confirmation before build:** Assumption A1 (no historical backfill) and blocking Open Question Q1 (FX rate date on partial refunds). Route next to `nfr-baseline`, `security-architecture-review`, and `feasibility-probe`.

## The Ask (Verbatim)
> "Add a currency field to refunds so Finance stops fixing EUR/GBP refund mismatches manually at month-end."

**From:** Product Lead (`team:payments-product`) · **Via:** Ticket PAY-418 · **Date:** 2026-03-11

## Underlying Need
Month-end finance reconciliation currently takes 14+ minutes per EUR/GBP refund exception because refunds inherit default USD regardless of original order currency `[inferred]`[^ask-ticket]. Without this change, reconciliation discrepancies scale linearly with EU expansion.

## Assumptions (Review First)
| # | Assumption | Impact if Wrong | Confirmer |
|---|---|---|---|
| A1 | Historical refunds prior to go-live will **not** be backfilled | Requires data-recovery project (original currency absent in legacy rows) | `team:finance-ops` |
| A2 | Supported currencies match existing order allow-list (`USD`, `EUR`, `GBP`) | Requires new FX vendor onboarding | `team:payments-product` |

## Open Questions (Review First)
| # | Question | Answerer | Blocking? | Asked On |
|---|---|---|---|---|
| Q1 | For partial refunds on foreign-currency orders, use original order FX rate or refund-date rate? | `team:finance-ops` | **Yes** | 2026-03-14 |

## In Scope & Actor Permissions
| ID | Requirement | Permitted Actor | Forbidden Actor | Observable Outcome |
|---|---|---|---|---|
| R1 | Persist & return original order currency on refund | `ROLE_REFUND_WRITE` (same tenant) | Read-only users, other tenants | Refund record & API response contain `currency` matching order |
| R2 | Reject unsupported currencies | `ROLE_REFUND_WRITE` | Any caller bypassing validation | HTTP 422 with structured error; zero DB write |

## Acceptance Criteria
| ID | Req | Criterion (`Given / When / Then`) | Verification Method |
|---|---|---|---|
| AC-1 | R1 | Given a settled EUR order, when `ROLE_REFUND_WRITE` (same tenant) issues a full refund, then persisted refund & response carry `currency: EUR` and original charge amount. | Automated integration test |
| AC-2 | R2 | Given a refund request with unsupported currency `JPY`, when submitted, then API returns HTTP 422 (`UNSUPPORTED_CURRENCY`) and writes no row. | Automated unit/API test |
| AC-3 | R1 | Given a pre-migration order with `currency = NULL`, when refunded, then refund defaults to `USD` without error. | Automated + staging check |
| AC-4 | R1 | Given a valid EUR order belonging to Tenant A, when a `ROLE_REFUND_WRITE` caller from Tenant B (or a `ROLE_REFUND_READ` caller from Tenant A) attempts a refund, then API returns HTTP 403 and writes no row or event. | Automated authz test |

## Explicitly Out of Scope
| Excluded Item | Rationale | Agreed By |
|---|---|---|
| Backfilling historical refund rows | Original currency not stored on pre-change rows | Pending (`team:finance-ops`) |
| Daily finance warehouse report schema redesign | Separate reporting phase | `team:payments-product` |

## Constraints & Pushed-Down Designs
- **Real constraint:** `refund.processed` event must remain backward-compatible for existing consumers.
- **Pushed to `solution-design`:** Ticket suggested a new Kafka topic; underlying need is notifying finance recon (evaluate additive field vs new topic in ADR).

## Gaps and unknowns
- Sponsor sign-off on A1, Q1, and Out of Scope is `[unverified]` — owner `team:payments-product` (target 2026-03-18).

## Related concepts
- Charter: [00-engagement.md](/00-engagement.md)
- Downstream: `nfr-baseline`, `security-architecture-review`, `feasibility-probe`, `verification-plan`

[^ask-ticket]: Ticket PAY-418 submitted by `team:payments-product` on 2026-03-11.
```

## Common traps

- **Burying assumptions and open questions at the bottom** where skimming sponsors miss them.
- **Omitting forbidden-actor / cross-tenant criteria** or inventing answers to undecided unhappy paths.
- **Paraphrasing away the verbatim ask**, skipping Out of Scope, or estimating effort before `feasibility-probe`.
