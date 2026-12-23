---
name: feasibility-probe
description: "Ground each specification requirement in real code — establishing whether it exists, exact core/ripple/contract change sites, change shape, deceptive costs (shared callers, large-table DDL, async/idempotency, 3rd-party rate limits, backfills), unknowns, and cheaper alternatives. Use after a spec exists and before estimation or committing to dates. Not for effort ranges (estimation), deep 6-ring consumer audits (blast-radius), or full execution traces (trace-the-flow)."
---

# Feasibility probe

Grounding a specification in the actual codebase before anyone puts a number on it.

## Why this exists

Estimation failures rarely come from bad arithmetic — they come from sizing work nobody looked at. The dangerous requirement is the "one-line field addition" that touches a shared DTO, a published contract, an idempotency key, and a nightly backfill. This skill is deliberately **timeboxed** (hours, not weeks) so real code evidence arrives while the plan is still soft.

## When this applies / when it doesn't

**Applies:** A spec exists and someone is about to estimate; "how hard would it be to…?"; a proposed date feels optimistic; assessment engagements.
**Does not apply:** No requirements exist yet (`requirements-to-spec`); single genuinely local edit; deep execution trace of one path (`trace-the-flow`); full 6-ring consumer/cache-skew enumeration (`blast-radius` — this skill identifies contract/shared-caller risk at the requirement level, while `blast-radius` audits every downstream ring in depth before coding).
**Fast-path / Timeboxed mode (60 min):** For a rapid pre-meeting triage, probe only the top 3 highest-risk requirements (<= 5 files read each), assign shape + deceptive costs + confidence, and mark remaining requirements `[unverified]`.

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and `../_shared/okf-conventions.md`. Detect active languages/extensions via `../_shared/stack-detection.md`.

- `<workspace>/03-requirements.md` — exact requirements being probed
- `<workspace>/02-system-map.md` — module boundaries (if missing, run `repo-recon` first or note the gap in confidence)

## Procedure

Work requirement by requirement (Steps 1–5), enforcing a **strict 10–15 file read cap per requirement** — if a requirement needs more than 15 files to understand, stop reading, classify it as `cross-cutting` or `[inferred]`, and log the remaining area as a `trace-the-flow` follow-up or unknown.

### 1. Check whether it already exists

Search domain vocabulary via `git grep` (never unpruned `grep -r .`):

```bash
# Bind EXT from stack-detection. Search domain terms, feature flags, and git history.
git grep -inE "<termA>.*<termB>" -- "*.$EXT" "*.sql" | head -20
git grep -nE "featureFlag|toggle|isEnabled|LaunchDarkly|unleash" | head -20
git log --all --oneline --grep="<term>" -i | head -20
```

Classify: **Exists & works** (free scope reduction — report loudly), **Exists partially** (extend), **Existed & removed** (run `git-archaeology` to learn why), or **Doesn't exist**.

### 2. Pin exact change sites (`path:line`)

```bash
git grep -nE "RefundService|interface Refund|IRefund" -- "*.$EXT" | head -20
git grep -l "RefundRequest" -- "*.$EXT" | head -20
```

Separate **Core sites** (new logic), **Ripple sites** (DTOs, mappers, serializers, tests), and **Contract sites** (published schemas/APIs).

### 3. Classify the change shape

| Shape | Meaning | Relative cost |
|---|---|---|
| **Configuration** | Flag/value/mapping only (verify env reachability!) | Lowest |
| **Extend existing** | New case in an existing extension point | Low, predictable |
| **New component** | Self-contained behind a clear boundary | Moderate |
| **Modify shared** | Shared utility/type with many callers | High (cost is in callers) |
| **Cross-cutting** | Touches many layers/modules (new field, auth, tenant) | Highest & most underestimated |

### 4. Run the deceptive-cost checklist (especially on "easy" items)

- **Shared callers:** `git grep -l "RefundService" -- "*.$EXT" | wc -l`
- **Large / replicated schema:** `git grep -nE "(CREATE|ALTER) TABLE.*refunds|\brefunds\b" -- "*.sql" "*.$EXT" | head -30` (`db-change-management` *(fde-data)*; else tag lock risk `[unverified]`)
- **Published contracts:**
```bash
find . \( -name .git -o -name node_modules -o -name vendor -o -name .venv -o -name target -o -name dist -o -name build \) -prune -o \
  -type f \( -name "*.proto" -o -name "openapi*.y*ml" -o -name "swagger*.json" -o -name "*asyncapi*.y*ml" \
  -o -name "*.graphql" -o -name "*.avsc" -o -name "*schema*.json" -o -name "*.thrift" -o -name "*.wsdl" \) -print | head -20
```
- **Missing historical data & Backfill / Dual-write:** field never stored before, historical backfill volume, or dual-write consistency checks across old/new stores.
- **Async / Idempotency & Retry semantics:** duplicate queue/webhook deliveries, outbox/DLQ handling, or ordering guarantees.
- **3rd-party sandbox, quotas & rate limits:** vendor sandboxes lacking prod parity, strict API quotas, or long credential lead times.
- **Zero test coverage** (`characterization-tests` prerequisite), **Unowned code** (`git log --format="%an" --since="18 months ago" -- path/to/area | sort | uniq -c | sort -rn | head`), **Unreachable config** (`00b-access.md`), **Auth/compliance surface**, **Long batch feedback loops**, **COTS upgrade fragility** (`cots-configuration`).
- **Duplicated logic & Generated code (never hand-edit generated files):**
```bash
git grep -nE "amount \* rate|convertCurrency|applyFxRate" -- "*.$EXT" | head -20
git grep -lE "DO NOT EDIT|auto-generated|@Generated" | head -20
```

### 5. Assign un-averaged confidence, capture unknowns & alternatives, and STOP

Tag each requirement `[confirmed]`, `[inferred]`, or `[unverified]` (`../_shared/evidence-discipline.md`) — **never average away one `[unverified]` item** across five requirements. Record every unknown with resolution owner/effort, and surface cheaper alternatives for `solution-design`.

**Stop** when every requirement has an existence verdict, `path:line` sites (within the 10–15 file/req read cap), change shape, deceptive-cost scan, confidence tag, and tracked unknowns. **Do not produce an effort/date estimate here** — hand off to `estimation` and speak in *shapes* if pressed in a meeting.

## Output template

Write to `<workspace>/04-feasibility.md`:

````markdown
---
type: Feasibility Assessment
title: Feasibility — <feature>
description: Code-grounded existence check, change sites, shapes, deceptive costs, unknowns, and cheaper alternatives.
tags: [feasibility, architecture, risk]
status: draft
generated:
  by: fde-skills/feasibility-probe
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: reqs
    resource: ./03-requirements.md
    title: Requirements specification
  - id: sysmap
    resource: ./02-system-map.md
    title: System map
  - id: scans
    resource: "git grep scans on services/payments/ (cap <=12 files/req)"
    title: Codebase feasibility searches
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA>
x-fde-confidence: "R1 confirmed in code; R2 inferred across 11 ripple sites; R3 unverified pending reporting schema access"
x-fde-owner: "team:fde-delivery"
x-fde-skill: feasibility-probe
---

# Feasibility — <feature>

## Executive verdict
R1 is a clean `extend-existing` change `[confirmed]`[^scans], while R2 is `cross-cutting` across 11 files + a published contract `[inferred]`, and R3 requires historical FX data not currently stored (`[unverified]`). Schedule risk sits entirely in R2 contract coordination and R3 backfill feasibility — resolve both before locking dates in `estimation`.

## Summary
| Req | Exists? | Shape | Sites | Confidence | Key deceptive cost |
|---|---|---|---|---|---|
| R1 | Partial | Extend existing | 3 | `[confirmed]`[^scans] | Needs idempotency key on FX retry |
| R2 | No | Cross-cutting | 11 | `[inferred]`[^scans] | Published `openapi.yml` + 4 callers; hand off to `blast-radius` |
| R3 | No | New component | 2 | `[unverified]` | Needs backfill + 3rd-party FX sandbox rate limit (60 req/m) |

## Per-requirement findings
### R1 — EUR refund calculation
- **Exists:** Partial — `src/refunds/RefundService.java:88` handles USD only `[confirmed]`[^scans].
- **Sites:** `RefundService.java:88-120` (core), `RefundRequest.java:14` (ripple), `api/openapi.yml:142` (contract).
- **Shape & deceptive costs:** `extend-existing`; retry path lacks currency-scoped idempotency key `[confirmed]`.

## Deceptive costs & alternatives spotted
| Req | Deceptive cost / Alternative | Evidence | Consequence |
|---|---|---|---|
| R2 | `RefundResponse` is published (`openapi.yml`) + generated stubs | `git grep -lE "@Generated"` | Edit spec + regenerate; run `blast-radius` for full rings |
| R3 | Alternative: read FX rate from existing settlement ledger table | `02-system-map.md`[^sysmap] | Eliminates backfill if `team:finops` confirms coverage |

## Already satisfied
- Audit logging for refund amounts is already emitted at `RefundAudit.java:44` `[confirmed]` (no new work).

## Gaps and unknowns
| # | Unknown | Impact | To resolve | Effort | Owner |
|---|---|---|---|---|---|
| 1 | Does `finops-batch` parse `refunds` positionally? | Silent month-end break | Read `finops-batch` after `00b-access.md` | 1h | FDE |
| 2 | Vendor FX sandbox rate limit & parity | Slows integration tests | Confirm with Vendor Portal (`team:payments-eng`) | 30m | Eng Lead |

## Related concepts
- [Requirements specification](./03-requirements.md)
- [System map](./02-system-map.md)
- [Blast radius](./06-blast-radius-refund-currency.md)
````

## Common traps

- **Exceeding the 10–15 file per-requirement read cap** instead of stopping and logging `[inferred]` / `trace-the-flow`.
- **Averaging confidence** across confirmed and unverified requirements, or **giving an effort estimate inside feasibility**.
- **Hand-editing generated code** or **missing async idempotency, backfill, and vendor sandbox rate limits**.
