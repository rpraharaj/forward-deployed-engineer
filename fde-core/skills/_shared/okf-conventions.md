# OKF v0.3 Output Conventions

FDE workspace artifacts follow the **Open Knowledge Format (OKF) v0.3** specification so every engagement workspace is both human-readable Markdown and a portable, machine-verifiable knowledge bundle across coding agents, search/RAG pipelines, graph viewers, and customer catalogs.

## Why OKF v0.3 + FDE Evidence Discipline

OKF v0.3 and FDE evidence discipline solve complementary layers:

- **OKF frontmatter = document-level provenance, trust tier, freshness, and lifecycle.** It tells consumers *what* the concept is (`type`), *where* it came from (`sources`), *who* generated or reviewed it (`generated`, `verified`), *when* it expires (`stale_after`), and *where* it moved (`superseded_by`).
- **Inline tags = claim-level confidence.** A single system map or feasibility probe mixes confirmed code lines and unverified production assumptions. Keep `[confirmed]`, `[inferred]`, and `[unverified]` inline alongside `[^source-id]` footnotes pointing to `sources[]`.

## Bundle Structure

Treat the resolved engagement workspace (`<workspace>/`) as an OKF v0.3 bundle root:

- **`<workspace>/index.md`** — bundle manifest and progressive-disclosure directory listing. Its YAML frontmatter declares `okf_version: "0.3"`, `title`, `description`, and `license` (for example `Proprietary — Customer Confidential`). Regenerate listings with `scripts/fde-okf.py index <workspace> --write` while preserving its frontmatter.
- **`<workspace>/log.md`** — chronological engagement update log (no frontmatter; `## YYYY-MM-DD` headings, newest first).
- **Non-concept working files** — `STATUS.md` and `repo-guide.md` intentionally omit `type:` in frontmatter; OKF v0.3 §3.2 skips `.md` files without `type`, so they coexist cleanly inside the bundle.
- **Dot-directory note (OKF v0.3 §3.2):** Directories starting with `.` are skipped when an OKF consumer scans a *parent* directory. Pointing an OKF tool directly at `.fde/` works as a standalone bundle root. If the customer mounts the entire repository into an org-wide OKF catalog, agree on a non-dot workspace path in `fde-orient` (for example `docs/fde/` or `knowledge/engagement/`).

## Standard Frontmatter Contract

Every FDE concept document starts with valid YAML 1.2 frontmatter (`---` delimiters, no duplicate keys, quote values that look like numbers or booleans such as `okf_version: "0.3"`):

```yaml
---
type: <Governed FDE Type>
title: <Human-readable title>
description: <One-sentence summary for index.md routing and search>
tags: [<domain>, <topic>]
status: draft # draft | reviewed | stable | live | rehearsed | approved | deprecated
# superseded_by: ./replacement.md        # include only when status: deprecated
# stale_after: "2027-01-15T00:00:00Z"    # include only when a review/expiry date is known
generated:
  by: fde-skills/<skill-name>
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
# verified:
#   - by: "human:<approved-reviewer-id>" # only human:<id> earns human-reviewed
#     at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: <short-slug>
    resource: <relative-bundle-path, /bundle-root-path, URL, or scope descriptor>
    title: <Human label>
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA> # or "no repository yet"
x-fde-confidence: "<one-line summary of what is confirmed vs inferred vs unverified>"
x-fde-owner: "team:<owner-role>"
x-fde-skill: <skill-name>
---
```

### Trust Tiers, Actors & Privacy

- **Auto-degrading trust (OKF v0.3 §5.3):** Only `verified` entries with `at >= generated.at` count toward the current trust tier (`human:` → `human-reviewed`; `process:` or `team:` → `machine-confirmed`; none → `unverified`). When an agent later edits a human-reviewed concept and updates `generated.at`, keep prior `verified` entries as history — the tier automatically drops until a human re-confirms.
- **Privacy compliance:** Never write personal emails or unapproved PII into `verified[].by` or `x-fde-owner`. Use approved corporate/directory handles or ticket-linked reviewer IDs (`human:rev-sec-412`) when recording a real human sign-off, and `team:<role>` for group ownership.
- **Preserve unknown extensions:** When updating an existing concept, preserve any `x-*` or consumer keys added by other tools, and never overwrite another skill's appended sections.
- **Path resolution (OKF v0.3 §6.2):** Use standard Markdown relative paths (`./sibling.md`, `../02-system-map.md`) or bundle-root paths (`/02-system-map.md`). Never use absolute local filesystem paths.

## Governed FDE Concept Types

Use this consistent vocabulary for `type:` so consumers, filters, and graph viewers route reliably:

| `type` | Used by |
|---|---|
| `Engagement Charter` | `fde-orient` |
| `Access Register` | `access-and-onboarding` |
| `Context Strategy` | `context-strategy` |
| `Environment Guide` | `env-bootstrap`, `customer-environment-audit` |
| `System Map` | `repo-recon` |
| `Ownership Map` | `ownership-map` |
| `Discovery Record` | `workflow-discovery`, `use-case-selection`, `knowledge-interview`, `discovery-workshop` |
| `Specification` | `requirements-to-spec`, `nfr-baseline`, `test-data-strategy`, `business-rule-extraction` |
| `Feasibility Assessment` | `feasibility-probe`, `estimation`, `delivery-plan`, `prototype-to-production`, `pilot-design-and-graduation` |
| `Execution Trace` | `trace-the-flow`, `git-archaeology`, `integration-adapter`, `data-pipeline-work` |
| `Data Model` | `data-archaeology`, `data-readiness`, `semantic-modeling`, `data-reconciliation`, `historical-data-migration` |
| `Blast Radius` | `blast-radius` |
| `Decision Record` | `solution-design`, `contract-design`, `cots-configuration`, `auth-and-identity-integration`, `customization-boundary`, `field-to-product`, `reusable-pattern-extraction`, `security-architecture-review` |
| `Verification Record` | `verification-plan`, `nfr-validation`, `security-compliance-check`, `release-readiness`, `change-control-navigation`, `ci-forensics`, `observability-gap` |
| `Runbook` | `deploy-runbook`, `cutover-plan`, `decommission-plan`, `post-deploy-watch`, `deployment-replication`, `dependency-upgrade`, `refactor-seams` |
| `Incident Record` | `incident-triage`, `post-incident-review` |
| `AI Engineering Record` | `ai-workflow-design`, `rag-engineering`, `prompt-engineering`, `agent-design`, `human-in-the-loop`, `ai-evaluation`, `agent-action-safety`, `ai-failure-analysis`, `ai-economics-and-latency`, `ai-red-teaming-and-guardrails` |
| `Stakeholder Brief` | `stakeholder-brief`, `escalation-and-renegotiation`, `customer-demo`, `rapid-prototype`, `outcome-measurement`, `adoption-plan`, `handover-pack`, `enablement-handoff` |
| `Attested Computation` | Deterministic SQL/Python checks backing `verification-plan`, `outcome-measurement`, `data-reconciliation`, `semantic-modeling`, or `ai-evaluation` |

## Richness Standards by Artifact Class

"Rich and comprehensive" means **high decision-relevant signal density**, never filler prose:

1. **Technical & Knowledge Concepts** (`System Map`, `Execution Trace`, `Feasibility Assessment`, `Blast Radius`, `Data Model`, `Decision Record`, `Runbook`, `AI Engineering Record`, `Verification Record`):
   - Open with an **Executive Verdict / Headline** (2–4 sentences: decision, risk, blocker).
   - Include **structured GFM tables** for comparisons, inventories, rings, matrices, and gaps.
   - Include a **Mermaid diagram** (`flowchart`, `sequenceDiagram`, `erDiagram`, or `stateDiagram-v2`) whenever topology, request flow, data lineage, state transitions, or trust boundaries are non-trivial.
   - Include **concrete evidence blocks** (exact `path:line` citations, sanitized SQL/DDL/CLI command snippets + observed summaries, schema/contract diffs).
   - Include explicit **`## Gaps and unknowns`** (with resolution owners) and **`## Related concepts`** linking upstream/downstream bundle documents.
2. **Quantitative Checks & Reconciliations (`type: Attested Computation`):**
   - Whenever an artifact reports a repeatable metric, reconciliation tie-out, or verification check, place the deterministic script or SQL under `<workspace>/references/` and describe it with an `Attested Computation` concept (`runtime`, `parameters`, `executor`, `attester`) so downstream agents verify rather than re-invent the check.
3. **Executive & Tactical Comms (`Stakeholder Brief`, escalation drafts):**
   - Keep the OKF frontmatter minimal and keep the body **one screen (~250–350 words)** using the inverted pyramid from `comms-register.md`.

## Validation & Maintenance

Run the stdlib workspace helper after creating or updating artifacts:

```bash
python3 /path/to/forward-deployed-engineer/scripts/fde-okf.py validate <workspace>
python3 /path/to/forward-deployed-engineer/scripts/fde-okf.py index <workspace> --write
```
