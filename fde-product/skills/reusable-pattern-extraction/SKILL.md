---
name: reusable-pattern-extraction
description: "Extract a clean-room reusable component, template, or adapter from working implementations using a Rule-of-2/3 Gate, IP audit, minimal-dependency SemVer contract, and verbatim mapping tests. Use when building a permitted shared asset with a quick start across variants. Not for pitching core fixes without building (field-to-product), placing tenant rules (customization-boundary), or site rollouts (deployment-replication)."
---

# Reusable pattern extraction

**Maturity:** Stable procedure for extracting clean-room reusable engineering assets across customer deployments. Verify IP rights, dependency minimalism, and exact variant tests in the target engagement.

## Why this exists

Field teams swing between two costly extremes: copying fragile glue across five engagements without ever extracting a clean pattern, or prematurely building bloated "universal frameworks" from one customer's idiosyncratic code — often accidentally lifting client-owned IP or hiding untested substitutions behind simplified toy demos. This skill gates extraction with the **Rule-of-2/3 Generalization Gate**, enforces a **Clean-Room IP Audit**, packages minimal-dependency SemVer assets with clear stewardship, and requires **testing against every supplied mapping verbatim** so edge-case regressions never slip through.

## When this applies / when it doesn't

Use when the deliverable is a **working, permitted, independent reusable asset** (library module, CLI utility, adapter template, or parameterized IaC/config pack) proven across contrasting variants.

- **Proposing a core product change without building a reusable package** → use `field-to-product`.
- **Deciding whether a single tenant's variation belongs in config, hook, adapter, core, or fork** → use `customization-boundary`.
- **Adapting an entire reference deployment for a new site/region/tenant** → use `deployment-replication` (which routes here at Site #3+).

## Prerequisites

**Standalone workspace, OKF v0.3, evidence, and authority rules** (self-contained when `fde-core` is absent):
- **Workspace resolution:** Use `FDE_WORKSPACE` if set (an unavailable explicit path blocks fallback). Otherwise check only `.fde/` at the repo root and exact sibling `../<repo-name>-fde/` (ask if both exist; verify charter repository/location before use). If neither exists, agree a workspace and create a minimal charter (or run `fde-orient` when installed).
- **OKF v0.3 contract:** Open the artifact with valid YAML frontmatter (`type: Decision Record`, `title`, `description`, `tags`, `status` — `draft | reviewed | approved | deprecated` with `superseded_by` when deprecated, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`). Preserve existing sections and `x-*` keys on updates.
- **Evidence & privacy:** Tag claims inline with `[confirmed]`, `[inferred]`, or `[unverified]` plus `[^src]` footnotes pointing to `sources[]`. Use roles (`team:<role>`) and approved IDs (`human:<id>`); never copy secrets, customer PII, proprietary schemas, or colleague remarks.
- **Authority & fallback:** Extracting a local candidate asset does **not** authorize publishing to an org-wide registry, open-sourcing, or transferring customer IP; distribution requires separate explicit authorization. If other packs are absent, note missing context in `x-fde-confidence` and proceed.

**Skill-specific inputs:** Two or more contrasting permitted examples (or one example + prospective consumer), explicit IP/reuse permission records, agreed local build directory, and the exact supplied variant mappings to test.

## Procedure

### 1. Apply the Rule-of-2/3 Generalization Gate (know when NOT to extract)

Before writing shared code, test whether extraction is actually justified:
- **1 example only (Wait / Do Not Prematurely Extract):** Generality is an `[unverified]` hypothesis. Do **not** build a shared framework; either defer extraction until a second real consumer appears or build only a labeled single-consumer hypothesis validated against a contrasting synthetic counterexample.
- **2 independent examples (Candidate Thin Seam):** Extract *only* the proven common invariant with explicit parameters for the observed differences and clear unsupported boundaries.
- **3+ independent consumers (Justified Reusable Asset):** Extract a clean-room reusable package with SemVer, tests, and named stewardship — or route to `field-to-product` if the capability belongs in core product.

### 2. Complete the Clean-Room IP Audit Checklist

Verify ownership and reuse rights **separately** for every category — **sanitization alone NEVER creates license or reuse rights**:
- **Background IP (vendor/FDE pre-existing):** Confirmed owned by vendor/org and permitted for cross-customer reuse.
- **Customer work-for-hire / bespoke code:** Excluded by default unless written contract clause or legal approval explicitly grants reuse rights. Never copy-paste and rename identifiers; re-implement clean-room from the abstract specification only when permitted.
- **Third-party & OSS licenses:** Verify license compatibility (MIT/Apache-2.0 vs GPL/AGPL/proprietary SDKs) and record attribution requirements.
- **Data, prompts, schemas & branding:** Strip all customer-specific field names, prompts, sample records, and logos; replace with synthetic fixtures.

If any IP boundary is unclear, **stop** extracting that material, log the legal/permission gap, and use only independently permitted inputs.

### 3. Design a minimal-dependency seam with SemVer and stewardship

Keep the shared asset radically small and portable:
- **Minimal dependencies:** Prefer standard library / zero external runtime dependencies (never wrap a private internal library that prevents standalone testing).
- **Explicit seam:** Parameterize *only* observed variation; keep customer-specific field mappings and policies **outside** shared logic. Define strict input validation, stable output contract, explicit error classes, and non-goals.
- **SemVer & stewardship rubric:** Assign version (`0.x` experimental candidate vs `1.0` stable contract), breaking-change policy, named steward (`team:<role>`), distribution tier (`local candidate` vs `internal shared` vs `published`), and explicit **retirement trigger** (e.g., absorbed into core product or < 2 active consumers for 2 quarters).

### 4. Test explicitly against every supplied mapping (zero silent substitution)

**Anti-substitution rule:** You MUST execute the extracted asset against **every exact synthetic mapping, fixture, and variant supplied by the user or engagement** — plus at least one **counterexample / unsupported input** that proves fail-closed error semantics.
- **Never silently substitute simpler or cleaner examples** for supplied mappings.
- If a supplied variant cannot be executed (e.g., restricted dependency or blocked runtime), record the exact blocker; if any test input is adapted, document **verbatim** which differences from the supplied mapping were preserved and which remain `[unverified]`.

### 5. Deliver the runnable quick start and stewardship record

Place the asset in the agreed local path with a copy-paste quick start, exact test command, observed output, and local-adapter boundary guide.

**Stop** when the asset passes every supplied mapping + unsupported counterexample independently (or when an IP/permission blocker halts creation) and stewardship, SemVer, and retirement criteria are recorded.

## Output template

Write `<workspace>/product/pattern-<name>.md` (example populated with synthetic data):

```markdown
---
type: Decision Record
title: Reusable pattern extraction — CSV/JSON shipment unit normalizer
description: Clean-room reusable normalizer extracted across 2 permitted import variants with IP audit, zero-dependency SemVer contract, and verbatim mapping tests.
tags: [product, reusable-pattern, data-normalization]
status: draft
generated:
  by: fde-skills/reusable-pattern-extraction
  at: "2026-06-16T14:00:00Z"
sources:
  - id: pattern-src
    resource: "patterns/unit-normalizer/normalizer.py:1-74"
    title: Clean-room unit normalizer module
  - id: test-run
    resource: "python3 -m unittest patterns/unit-normalizer/test_normalizer.py"
    title: Supplied variant & counterexample test run
x-fde-engagement: field-patterns-imports
x-fde-source-revision: field-toolkit@f1e2d3c
x-fde-confidence: "Supplied Variant A/B mappings and counterexample [confirmed] via local unit run; 3rd prospective consumer [unverified]."
x-fde-owner: "team:fde-enablement"
x-fde-skill: reusable-pattern-extraction
---

# Reusable pattern extraction — CSV/JSON shipment unit normalizer

**Executive Verdict:** **Approved as `v0.1.0` local candidate (Rule-of-2 thin seam).** Extracted a zero-dependency Python 3.10+ normalizer handling weight units (`g`, `kg`, `lb`) via explicit declarative field mappings kept outside shared code [confirmed: `normalizer.py:1-74`][^pattern-src]. Passed 2/2 supplied mappings verbatim plus 2 unsupported counterexamples (`missing_unit`, `volume_liters`) [confirmed][^test-run]. Clean-room IP verified; internal registry publication pending `team:fde-enablement` review.

## Rule-of-2/3 gate & Clean-Room IP Audit

- **Generalization gate:** **2 independent permitted variants** → extract thin parameterized seam only; defer streaming/currency scope until Site #3.

| IP category | Status | Evidence / restriction |
|---|---|---|
| Background FDE logic | `[confirmed]` Permitted | Clean-room implementation from unit conversion spec; zero client code copied |
| Customer work-for-hire | `[confirmed]` Excluded | Original client import scripts kept inside restricted engagement repos |
| 3rd-party / OSS licenses | `[confirmed]` Zero external deps | Python stdlib only (`csv`, `json`, `decimal`); compatible with internal Apache-2.0 |
| Schemas, data & branding | `[confirmed]` Synthetic only | All test payloads use synthetic SKU/weight fixtures |

```mermaid
flowchart LR
  VA["Supplied Mapping A (grams CSV)"] --> Seam["Clean-Room Core (v0.1.0, stdlib)"]
  VB["Supplied Mapping B (kg/lb JSON)"] --> Seam
  VC["Counterexample (liters / missing unit)"] -->|"Fail-Closed Error"| Err["UnsupportedUnitError"]
  Seam --> Out["Normalized Canonical Weight (kg Decimal)"]
```

## Asset contract & verbatim supplied-mapping verification

- **Asset path & quick start:** `patterns/unit-normalizer/normalizer.py` · Run: `python3 -m unittest patterns/unit-normalizer/test_normalizer.py` (4 tests OK).

| Variant (verbatim) | Supplied mapping & parameter differences | Expected behavior | Observed evidence | Substitution check |
|---|---|---|---|---|
| Supplied Variant A | CSV cols `wt_g`, `uom="g"`, blank rows skipped | Convert `2500 g` → `Decimal("2.500") kg` | `[confirmed]` Pass[^test-run] | Exact supplied mapping |
| Supplied Variant B | Nested JSON `pkg.mass` + `pkg.unit="lb"` | Convert `10 lb` → `Decimal("4.536") kg` | `[confirmed]` Pass[^test-run] | Exact supplied mapping |
| Counterexample C1 | Missing `unit` field | Raise `MissingUnitError` (fail closed) | `[confirmed]` Pass[^test-run] | Required negative test |
| Counterexample C2 | Volume input `unit="L"` | Raise `UnsupportedDimensionError` (local adapter) | `[confirmed]` Pass[^test-run] | Proves scope boundary |

## Stewardship, SemVer, and retirement rubric

- **Steward:** `team:fde-enablement` · **Version:** `0.1.0` (`0.x` minor may break with 14d notice; `1.0.0` at 3rd consumer) · **Distribution:** Local candidate (not yet published) · **Retire trigger:** Core platform adds native unit normalization or < 2 active engagements for 2 quarters.

## Gaps and unknowns

- High-volume streaming (>1M rows/file) memory footprint is `[unverified]` — out of scope for `v0.1.0`; evaluate only if a 3rd consumer requires streaming.

## Related concepts

- [Deployment Replication — Canada](/product/replication-ca-montreal.md) *(upstream Site #3 trigger)*
- [Field-to-Product Proposal](/product/feedback-unit-normalization.md) *(if core product should absorb)*
```

## Common traps

- **Extracting from one example:** Building a "reusable framework" from a single customer creates speculative config flags nobody else wants and breaks on Consumer #2.
- **Silent example substitution:** Replacing the user's messy supplied mapping with a cleaner toy example hides edge-case bugs in field nesting, null handling, or unit parsing.
- **Equating sanitization with IP clearance:** Renaming customer variables does not transfer copyright or work-for-hire rights; clean-room permission must be verified per IP category.
- **Wrapping private dependencies:** Building a reusable asset that imports an internal customer SDK makes independent demonstration and cross-tenant reuse impossible.
- **Baking customer mappings into shared code:** Hardcoding tenant column names or business exceptions inside the shared module turns a pattern into a multi-tenant maintenance trap.
- **Unowned "drop-and-forget" utilities:** Extracting a module without a SemVer contract, named steward, and retirement trigger creates an orphaned internal dependency.
- **Publishing without authorization:** Pushing a local candidate to a shared org package registry before legal/steward review violates governance boundaries.
