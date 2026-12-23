---
name: data-readiness
description: "Assess whether available data is technically fit, leakage-free, and legally permitted for an analytics, ML, or AI use case, producing a segment-level readiness verdict and governance matrix. Use before a pilot, model training, RAG/LLM workflow, or automation relies on coverage, labels, or DPAs. Not for schema discovery (data-archaeology), test fixtures (test-data-strategy), metric contracts (semantic-modeling), or opportunity ranking (use-case-selection)."
---

# Data readiness

Proving the data is legally permitted, observable at decision time, and representative before building on it.

## Why this exists

Most analytics, ML, and AI pilots fail after weeks of modeling for reasons visible on day one: a high-completeness export turns out to contain post-decision fields unavailable at inference time (target leakage), labels exist only for previously approved cases (selection bias), 98% overall coverage hides 0% coverage on a critical channel, or reporting permission was mistakenly assumed to authorize ML training or LLM processing under customer DPAs. Measuring fitness, point-in-time availability, and purpose limitation **before** building turns silent downstream failure into an explicit go, restrict, or block decision.

## When this applies / when it doesn't

- **Applies:** Pre-pilot or pre-build readiness check for one selected analytics, prediction, ML training, RAG/LLM, or operational automation use case; verifying label latency, subgroup coverage, drift, and purpose-limitation permissions.
- **Doesn't apply:** Reconstructing an undocumented physical schema (`data-archaeology`); designing permitted test fixtures (`test-data-strategy` if `fde-core` is installed); defining shared business entity/metric semantics (`semantic-modeling`); comparing competing use cases (`use-case-selection` if `fde-core` is installed).

## Prerequisites

- **Workspace & OKF v0.3 conventions:** Use `FDE_WORKSPACE` if set (stop if unavailable). Otherwise check only `.fde/` at the repo root and exact sibling `../<repo-name>-fde/`; ask if both exist, verify charter Repository/Location, or agree a workspace (via `fde-orient` if `fde-core` is installed). Write valid OKF v0.3 YAML frontmatter (`type: Data Model`, `title`, `description`, `tags`, `status` including `deprecated` + `superseded_by` when replacing, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`), preserving unknown `x-*` keys and other skills' sections. Tag claims inline with `[confirmed]`/`[inferred]`/`[unverified]` and `[^src]` footnotes. Keep raw customer rows, PII, and personal emails out of artifacts (use `team:<role>` and aggregate counts respecting disclosure floors `k`). Prepare drafts by default; never copy or export production data into ML/LLM environments without explicit written data-owner and privacy approval.
- **Inputs:** Stated business decision, decision timestamp, target population, `<workspace>/traces/data-model-<area>.md` (`data-archaeology`, if available), `<workspace>/data/semantics-<domain>.md` (`semantic-modeling`, if available), and approved aggregate query access.

## Procedure

### 1. Define decision unit, denominator, and thresholds

Lock the unit of analysis, eligible denominator, critical subgroups (channel, region, tier), exact **decision timestamp (`T_decision`)**, and failure consequence before computing any aggregate rate. Agree minimum thresholds and subgroup sample-size floors (`n >= k`, e.g., `>= 500` labeled units per evaluated segment) with the business owner; label any ownerless threshold `[inferred]` and provisional.

### 2. Audit purpose-limitation governance before inspecting fields

Reporting permission does **not** automatically authorize analytics exports, ML model training, or LLM/agent automation. Verify legal and policy basis for each intended use:

| Use class | Typical gates to verify | Blocking failure mode |
|---|---|---|
| **Internal reporting** | Internal access role, retention window | Unmasked PII exposed outside approved group |
| **Cross-domain analytics** | Purpose limitation, aggregation floor (`k`) | Re-identification via rare subgroup joins |
| **ML training / scoring** | Customer DPA/AI addendum, opt-outs, residency, automated-decision rules | Training on opted-out tenants or cross-border export |
| **LLM / RAG / automation** | Zero-data-retention vendor terms, PII redaction, human-in-the-loop gate | Customer data sent to non-approved model endpoint |

Any failed mandatory governance gate yields `blocked` for that use class regardless of technical data quality.

### 3. Trace point-in-time availability and label latency

For every candidate feature and label, establish `event_time`, `arrival_time`, and `revised_at`:
- **Eliminate leakage:** Exclude fields populated or updated *after* `T_decision` (e.g., `resolution_code`, backfilled risk tiers) unless historical point-in-time snapshots exist.
- **Measure label latency & censoring:** Compute `p50` and `p95` lag from `T_decision` to label maturity (`label_confirmed_at - decision_at`). Recent windows whose outcomes are still open must be censored from training/eval so pending cases are not mislabelled as negative.
- **Check selection bias:** Verify whether outcomes are only observed for previously approved/routed cases (reject inference gap).

### 4. Run quantitative diagnostic checks (aggregates only)

Execute approved aggregate SQL (bounded timeout, disclosure floor `HAVING COUNT(*) >= k`) and store reusable checks under `<workspace>/references/` as an `Attested Computation`:

```sql
-- 1) Join-key match rate & subgroup sample-size floor
SELECT d.channel,
       COUNT(*) AS eligible_n,
       SUM(CASE WHEN f.entity_id IS NOT NULL THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0) AS join_match_pct,
       SUM(CASE WHEN d.credit_score IS NULL THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0) AS missing_pct,
       AVG(CASE WHEN d.credit_score IS NULL THEN d.default_flag ELSE NULL END) AS outcome_when_missing,
       AVG(CASE WHEN d.credit_score IS NOT NULL THEN d.default_flag ELSE NULL END) AS outcome_when_present
FROM decision_log d
LEFT JOIN feature_snapshot f ON d.entity_id = f.entity_id AND f.as_of_ts <= d.decision_ts
WHERE d.decision_ts >= DATE '2025-10-01'
GROUP BY d.channel
HAVING COUNT(*) >= 50;

-- 2) Label-latency distribution (days from decision to confirmed outcome)
SELECT PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY label_lag_days) AS p50_lag_days,
       PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY label_lag_days) AS p95_lag_days
FROM confirmed_outcomes
WHERE decision_ts BETWEEN DATE '2025-10-01' AND DATE '2026-01-31';
```

- **MCAR vs MNAR missingness:** Compare `outcome_when_missing` vs `outcome_when_present` (and missingness by channel/tier). Large divergence signals **Missing Not At Random (MNAR)** — naive imputation or row-dropping will bias the model.
- **Covariate drift (PSI):** Compute Population Stability Index (`PSI = SUM((actual_pct - base_pct) * LN(actual_pct / base_pct))`) across consecutive time windows (`< 0.10` stable, `0.10–0.25` watch, `> 0.25` material drift requiring investigation).

### 5. Decide per segment and use class with explicit fallback

Issue a granular verdict (`ready`, `restricted`, `blocked`, or `unknown`) separating **governance permission**, **technical quality**, and **operational freshness**. For any `restricted` or `blocked` segment, define the mandatory fallback path (e.g., rule-based queue or human review), remediation owner, and exact re-check criterion.

**Stop** when every intended use class and segment has a cited verdict, fallback, and remediation owner — or an explicit `[unverified]` gap blocking promotion. Do not pull raw rows outside approved scope.

## Output

Write to `<workspace>/data/readiness-<use-case>.md`:

```markdown
---
type: Data Model
title: "Data Readiness — Claim Triage Scoring (Synthetic Example)"
description: "Fitness, point-in-time leakage, drift, and purpose-limitation verdict for automated claim triage."
tags: [data-readiness, governance, ml-readiness, claim-triage]
status: draft
generated:
  by: fde-skills/data-readiness
  at: "2026-04-10T11:00:00Z"
sources:
  - id: agg-diag
    resource: "/references/check-readiness-claim-triage.sql"
    title: "Attested aggregate readiness diagnostics (2026-04-09)"
  - id: dpa-matrix
    resource: "policy:DPA-2025-Annex-B"
    title: "Customer DPA data processing schedule"
x-fde-engagement: acme-claims-triage
x-fde-source-revision: acme/claims-ml@9c8d7e6
x-fde-confidence: "Online/broker aggregates [confirmed]; EU residency DPA addendum for LLM summarization [unverified]."
x-fde-owner: "team:claims-analytics"
x-fde-skill: data-readiness
---

# Data readiness — Claim Triage Scoring

## Executive verdict
**Verdict: `restricted`.** Data is **`ready`** for supervised ML scoring on `web_portal` claims (98.4% join match, 42k labeled rows, `PSI = 0.06`) `[confirmed]`[^agg-diag], **`blocked`** on `broker_phone` claims (31% MNAR missingness where missing rows default at 2.4x rate) `[confirmed]`[^agg-diag], and **`blocked`** for LLM narrative summarization pending EU DPA approval `[unverified]`[^dpa-matrix]. Launch pilot for `web_portal` only; keep `broker_phone` on manual adjuster routing.

```mermaid
flowchart TD
  IN["Intake Claim (T_decision)"] --> GOV{"DPA + Residency Approved?"}
  GOV -->|No: LLM path| BLK1["BLOCKED: Hold LLM until DPA signed"]
  GOV -->|Yes: ML path| CH{"Channel Segment?"}
  CH -->|web_portal| RDY["READY: Score (p95 label lag 21d)"]
  CH -->|broker_phone| BLK2["RESTRICTED/FALLBACK: Manual queue (MNAR 31%)"]
```

## Purpose-limitation governance matrix
| Use class | Legal / DPA basis | PII & residency constraint | Status | Owner |
|---|---|---|---|---|
| Reporting / BI | MSA §4.2 internal ops | Aggregate views only; EU-West | Approved `[confirmed]`[^dpa-matrix] | `team:privacy-legal` |
| ML scoring (tabular) | DPA Annex B (non-genAI) | Tokenized `claim_id`; EU-West only | Approved `[confirmed]`[^dpa-matrix] | `team:privacy-legal` |
| LLM narrative triage | External model addendum | Requires zero-retention EU endpoint | **Blocked** `[unverified]` | `team:privacy-legal` |

## Segment diagnostics & point-in-time checks
| Segment / Check | Eligible `n` | Join match | Missingness (MCAR/MNAR) | Drift (PSI) / Latency | Verdict |
|---|---|---|---|---|---|
| `web_portal` | 42,180 | 98.4% | 1.8% (MCAR: outcome 4.1% vs 4.0%) | `PSI = 0.06`; label lag p50=6d / p95=21d | **Ready** `[confirmed]`[^agg-diag] |
| `broker_phone` | 6,410 | 74.2% | 31.0% (**MNAR**: outcome 9.8% vs 4.1%) | `PSI = 0.29` (Q1 broker portal change) | **Blocked** `[confirmed]`[^agg-diag] |
| `adjuster_code` feature | 48,590 | 100% | 0.2% | Populated **after** intake (`T_decision + 4h`) | **Excluded (leakage)** `[confirmed]`[^agg-diag] |

## Gaps and unknowns
- EU DPA addendum for LLM summarization is `[unverified]` — owner: `team:privacy-legal`, target 2026-04-24.
- Root cause of `broker_phone` 25.8% unmatched policy keys is `[unverified]` — owner: `team:broker-integration`.

## Related concepts
- Physical model: [/traces/data-model-claims.md](/traces/data-model-claims.md) (`data-archaeology`)
- Semantic definitions: [/data/semantics-claims.md](/data/semantics-claims.md) (`semantic-modeling`)

[^agg-diag]: `/references/check-readiness-claim-triage.sql` (`Attested Computation`)
[^dpa-matrix]: `policy:DPA-2025-Annex-B`
```

## Common traps

- **Headline completeness hiding subgroup collapse.** 95% overall coverage easily conceals 0–40% coverage on a minority channel or region.
- **Point-in-time target leakage.** A column that is 100% populated in a historical export may be populated hours or weeks after `T_decision`.
- **Treating MNAR missingness as MCAR.** Dropping or mean-imputing rows whose missingness correlates with the outcome systematically biases predictions.
- **Ignoring label maturity latency.** Training on the most recent 2–4 weeks treats still-open cases as negative outcomes.
- **Assuming reporting permission covers ML or LLM use.** Purpose limitation, tenant opt-outs, and data residency rules are separate legal gates.
- **Evaluating on random splits instead of time-aware / entity-grouped splits.** Random splits leak future trends and repeat entities across train and test.
- **Skipping the subgroup sample-size floor.** Reporting accuracy on 14 rows produces noise masquerading as validation.
