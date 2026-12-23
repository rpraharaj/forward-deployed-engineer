---
name: business-rule-extraction
description: "Reverse-engineer undocumented legacy logic from COBOL, PL/SQL, ERP monoliths, stored procs, or Excel macros into certifiable Given/When/Then Decision Tables with path:line provenance, dead-branch filtering, and Keep/Change/Retire owner sign-off. Use when porting opaque rules or auditing hidden pricing, tax, or eligibility code. Not for request tracing (trace-the-flow), physical schemas (data-archaeology), greenfield specs (requirements-to-spec), or KPIs (semantic-modeling)."
---

# Business rule extraction

Turning decades of undocumented legacy branches into certifiable, owner-signed Decision Tables before porting a single line.

## Why this exists

Legacy COBOL programs, PL/SQL packages, 15-year Java/ERP monoliths, and sprawling Excel/VBA workbooks accumulate hundreds of undocumented `IF`/`EVALUATE`/`CASE` branches — half of which are vital statutory or contractual policy, and half of which are dead 2009 customer workarounds, obsolete tax codes, or unreachable defensive hacks. Porting legacy code line-for-line reproduces twenty years of accidental complexity; guessing what the rules "probably do" triggers billing disputes and regulatory breaks on day one. Extracting every branch into a plain-language **Decision Table** with exact `path:line` provenance and forcing a named business owner to mark each rule **`Keep` / `Change` / `Retire`** turns archaeology into an auditable migration specification.

## When this applies / when it doesn't

- **Applies:** Reverse-engineering pricing, eligibility, tax, underwriting, compliance, or routing logic from COBOL, PL/SQL, legacy Java/C#/.NET monoliths, stored procedures, rule engines, or Excel/VBA macros; separating active policy from dead workarounds before replatforming or strangler extraction.
- **Doesn't apply:** Tracing one end-to-end runtime request path across services (`trace-the-flow` if `fde-core` is installed); profiling physical database schemas and column eras (`data-archaeology` if `fde-data` is installed); writing greenfield specs from user interviews (`requirements-to-spec` if `fde-core` is installed); defining cross-system reporting KPIs (`semantic-modeling` if `fde-data` is installed).

## Prerequisites

- **Workspace & OKF v0.3 conventions:** Use `FDE_WORKSPACE` if set (stop if unavailable). Otherwise check only `.fde/` at the repo root and exact sibling `../<repo-name>-fde/`; ask if both exist, verify charter Repository/Location, or agree a workspace (via `fde-orient` if `fde-core` is installed). Write valid OKF v0.3 YAML frontmatter (`type: Specification`, `title`, `description`, `tags`, `status` including `deprecated` + `superseded_by` when replacing, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`), preserving unknown `x-*` keys and other skills' sections. Tag claims inline with `[confirmed]`/`[inferred]`/`[unverified]` and `[^src]` footnotes; keep credentials, personal emails, and customer PII out of artifacts (use `team:<role>`, `human:<approved-reviewer-id>`, and synthetic test rows). Prepare drafts by default; **engineers extract what the code does — only the designated business owner may certify `Keep / Change / Retire` dispositions**.
- **Inputs:** Source repository (or approved macro/workbook export), `<workspace>/02-system-map.md` and `<workspace>/02b-ownership.md` *(if `fde-core` is installed)*, optional read-only production aggregate counts or execution logs to test branch activity, and named domain business owners.

## Procedure

### 1. Enumerate all entry points, lookup tables, and hidden rule surfaces

Detect the actual extensions (case-folded — e.g., `.cbl`/`.CBL`, `.cpy`, `.pls`, `.sql`, `.java`, `.vb`, `.bas`) and map **every** place rules live, not just the obvious service class:

```bash
# Detect extensions (case-folded) and locate decision surfaces across code, SQL, and config
git ls-files | awk -F/ '{f=$NF; if (index(f,".")>1) {sub(/.*\./,"",f); print tolower(f)}}' | sort | uniq -c | sort -rn | head -15
git grep -inE "EVALUATE |IF |WHEN |CASE |DECODE\(|NVL\(|SWITCH " -- "*.$EXT" "*.sql" "*.pls" | head -50
```

Check four frequently missed rule surfaces: (a) **database stored procedures, triggers, and lookup tables** (externalized rate/threshold rows), (b) **config/property overrides and hardcoded customer/SKU IDs**, (c) **exception handlers and fallback defaults** (silent `ELSE` clauses), and (d) **Excel/VBA named ranges, hidden sheets, and cell formulas**.

### 2. Separate active policy from dead legacy workarounds

Do not port dead branches blindly. For each extracted branch, triangulate activity using:
- **Production frequency evidence:** Approved aggregate DB queries (`COUNT(*)` matching the branch's input predicate over the last 12–24 months, respecting disclosure floors) or production telemetry/batch logs.
- **Historical intent:** Run `git-archaeology` *(if `fde-core` is installed)* — or inspect VCS blame/commit messages/change tickets — on suspicious hardcoded constants (e.g., `IF CUST_ID = '004192'`) to establish whether a branch is a permanent legal rule or an expired 2014 hotfix.
- **Unreachable / shadowed branches:** Flag dead branches where an earlier `IF`/`WHEN` condition completely shadows a later branch.

```sql
-- Example: verify 12-month live hit counts for extracted branch predicates (respect disclosure floor k)
SELECT
  SUM(CASE WHEN acct_type IN ('GOV','EDU') AND order_total >= 500.00 THEN 1 ELSE 0 END) AS r01_hits,
  SUM(CASE WHEN region = 'EU' AND vat_id IS NULL THEN 1 ELSE 0 END) AS r04_hits,
  SUM(CASE WHEN cust_no = '004192' THEN 1 ELSE 0 END) AS d01_legacy_hack_hits
FROM orders
WHERE created_at >= CURRENT_DATE - INTERVAL '12 months';
```

For **Excel/VBA workbooks**, extract formulas and macros programmatically (never by eyeballing rendered values): list all sheets (including `xlSheetVeryHidden`), named ranges, `VLOOKUP`/`INDEX-MATCH`/nested `IF` formulas, and exported `.bas`/`.cls` VBA modules before building the Decision Table.

### 3. Translate branches into verifiable Given/When/Then Decision Tables

Convert nested imperative logic into flat, business-readable **Decision Tables** that a non-engineer domain expert can read and challenge in 15 minutes:
- **Explicit evaluation semantics:** State whether the rule group is **First-Match (priority-ordered)**, **Unique (mutually exclusive)**, or **Accumulate/Collect (stacking discounts/fees)** — getting this wrong silently corrupts outputs.
- **Exact provenance:** Every rule row cites `path:line` (or `Workbook!Sheet!Cell`), input boundary conditions (`>=` vs `>`, null handling, rounding mode, currency/timezone), and exact output/side effect.
- **Ambiguity & gap flags:** Explicitly expose uncovered input combinations (implicit fall-through/default behavior) and contradictory overlapping branches.

### 4. Obtain business-owner disposition (`Keep / Change / Retire`) per rule

Walk the Decision Table with the domain owner and record an explicit disposition for **every** rule ID:
- **`Keep`:** Active, valid policy — port behavior identically and pin with `characterization-tests` *(if `fde-core` is installed)*.
- **`Change`:** Active policy with known defect or modernization target — link to an approved requirement/ADR specifying the new behavior (and expect an intentional variance in `data-reconciliation` if `fde-data` is installed).
- **`Retire`:** Obsolete workaround, dead era, or sunset product — drop deliberately with written owner sign-off and date.
- **`Pending`:** Unresolved owner decision — **blocks migration of that domain** until signed off.

### 5. Pair certified rules with executable boundary test vectors

Attach concrete synthetic input/output test vectors covering every `Keep` rule, boundary value (`min`, `max`, `null`), and priority tie-breaker so engineering can turn the certified table directly into automated `characterization-tests` or `refactor-seams` parity suites.

**Stop** when all in-scope entry points and branches are enumerated into Decision Tables with `path:line` provenance, active vs dead evidence, synthetic boundary vectors, and either signed `Keep/Change/Retire` dispositions or explicitly tracked `Pending` blockers with named owners.

## Output

Write to `<workspace>/traces/rules-<domain>.md`:

```markdown
---
type: Specification
title: "Business Rules — Commercial Discount & Tax Eligibility (Synthetic Example)"
description: "Extracted Decision Tables, path:line provenance, dead-branch evidence, and Keep/Change/Retire dispositions."
tags: [business-rule-extraction, decision-tables, legacy-migration, pricing]
status: draft
generated:
  by: fde-skills/business-rule-extraction
  at: "2026-04-10T20:00:00Z"
sources:
  - id: cobol-pricing
    resource: "repo:cobol/PRCCALC.CBL:140-318"
    title: "Legacy COBOL pricing and discount module"
  - id: plsql-tax
    resource: "repo:db/packages/pkg_tax_eval.pkb:88-204"
    title: "PL/SQL regional tax override package"
  - id: prod-freq
    resource: "db:billing-replica-ro (2025-04 to 2026-04, k>=20)"
    title: "12-month branch predicate frequency counts"
x-fde-engagement: acme-monolith-extraction
x-fde-source-revision: acme/legacy-erp@7f8e9d0
x-fde-confidence: "Code branches & 12m hit counts [confirmed]; R-04 VAT reverse-charge disposition [unverified] pending Tax Director."
x-fde-owner: "team:commercial-ops"
x-fde-skill: business-rule-extraction
---

# Business rules — Commercial Discount & Tax Eligibility

## Executive verdict
Extraction across `PRCCALC.CBL` and `pkg_tax_eval.pkb` uncovered **14 active rules, 3 dead legacy workarounds (0 hits in 12 months), and 1 shadowed unreachable branch** `[confirmed]`[^cobol-pricing][^prod-freq]. Business owners signed off 12 rules (`9 Keep`, `2 Change`, `1 Retire`); **1 rule (`R-04` EU VAT reverse-charge fallback) remains `Pending`** and blocks pricing cutover until `team:tax-compliance` certifies it.

```mermaid
flowchart TD
  IN["Order Line Input"] --> R1{"R-01: Gov/Edu Tier?"}
  R1 -->|Yes| OUT1["15% Flat Discount (Stop: First-Match)"]
  R1 -->|No| R2{"R-02: Qty >= 100 AND Active Contract?"}
  R2 -->|Yes| OUT2["Volume Tier Table + Stack Promo (R-03)"]
  R2 -->|No| FALL["Implicit Default: 0% Discount (Verify!)"]
```

## Decision Table — Discount Calculation (`Evaluation: First-Match except R-03 Accumulates`)
| Rule ID | Given / When (Conditions) | Then (Action & Rounding) | Provenance (`path:line`) | 12m Prod Hits | Disposition & Owner |
|---|---|---|---|---|---|
| `R-01` | `acct_type IN ('GOV','EDU')` AND `order_total >= 500.00` | Apply `15%` flat discount (`ROUND_HALF_UP`, 2dp); skip volume tiers | `PRCCALC.CBL:152-168` `[confirmed]`[^cobol-pricing] | 14,220 | **Keep** (`team:commercial-ops`) |
| `R-02` | `line_qty >= 100` AND `contract_status = 'ACT'` | Lookup tier rate in `TBL_VOL_DISC` (DB table); apply per line | `PRCCALC.CBL:171-214` `[confirmed]`[^cobol-pricing] | 88,410 | **Keep** (`team:commercial-ops`) |
| `R-03` | `promo_code IS NOT NULL` AND `order_date <= promo_exp` | Stack `promo_pct` capped at `25%` combined discount | `PRCCALC.CBL:216-248` `[confirmed]`[^cobol-pricing] | 19,805 | **Change** — cap raising to `30%` per ADR-0014 (`team:commercial-ops`) |
| `R-04` | `region = 'EU'` AND `vat_id IS NULL` | Falls back to `20%` UK legacy rate (hardcoded 2016) | `pkg_tax_eval.pkb:142-155` `[confirmed]`[^plsql-tax] | 312 | **Pending** — likely bug post-Brexit (`team:tax-compliance`) |

## Dead workarounds & unreachable branches
| Rule ID | Code Logic | Provenance | 12m Hits & Archaeology | Disposition |
|---|---|---|---|---|
| `D-01` | Hardcoded `CUST_NO = '004192'` waives freight fee | `PRCCALC.CBL:261-265` | `0` hits; 2013 ticket `INC-1182` for churned customer | **Retire** (`team:commercial-ops`) |
| `D-02` | `WHEN TIER = 'GOLD' AND QTY > 50` (shadowed by `R-02` when `QTY >= 100`) | `PRCCALC.CBL:270-281` | Partial shadow (`51–99` only: `0` hits) | **Retire** (`team:commercial-ops`) |

## Synthetic boundary test vectors (for `characterization-tests`)
| Vector | Inputs (`acct_type`, `qty`, `total`, `promo`) | Expected Rule(s) | Expected Output |
|---|---|---|---|
| `V-01` | `GOV`, `100`, `500.00`, `PROMO10` | `R-01` only (boundary `total == 500.00`) | `15%` (`$75.00` discount) |
| `V-02` | `GOV`, `100`, `499.99`, `NULL` | Falls past `R-01` → `R-02` | Volume tier rate (not `15%`) |

## Gaps and unknowns
- `R-04` post-Brexit EU missing-VAT fallback behavior is `[unverified]` — owner: `team:tax-compliance` (blocks pricing migration).
- Three Excel rate-card macros maintained by regional finance (`Q4_Rebates.xlsm`) have not been provided yet `[unverified]` — owner: `team:finance-ops`.

## Related concepts
- Refactor execution: [/06b-change-log.md](/06b-change-log.md) (`refactor-seams`)
- Data schema eras: [/traces/data-model-orders.md](/traces/data-model-orders.md) (`data-archaeology`, if `fde-data` installed)
- Parity tie-out: [/data/reconciliation-erp-billing.md](/data/reconciliation-erp-billing.md) (`data-reconciliation`, if `fde-data` installed)

[^cobol-pricing]: `repo:cobol/PRCCALC.CBL:140-318`
[^plsql-tax]: `repo:db/packages/pkg_tax_eval.pkb:88-204`
[^prod-freq]: `db:billing-replica-ro (2025-04 to 2026-04, k>=20)`
```

## Common traps

- **Porting every branch without checking production frequency.** Rebuilds dead 2011 hotfixes and hardcoded customer hacks into a brand-new platform.
- **Letting engineers decide `Keep` vs `Retire`.** Engineers own accurate extraction; named business owners own policy disposition.
- **Omitting evaluation order (First-Match vs Accumulate).** Two individually accurate rules produce wrong totals if priority or stacking order flips.
- **Missing database stored procedures, lookup tables, and Excel macros.** Half of legacy enterprise policy lives outside application source code.
- **Ignoring implicit `ELSE` / fall-through defaults and rounding modes.** Boundary conditions (`>=` vs `>`, `ROUND_HALF_UP` vs banker's rounding) drive silent reconciliation gaps.
- **Skipping `path:line` provenance.** Without exact citations, nobody can resolve disagreements when a stakeholder says "we never did that."
