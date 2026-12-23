---
name: ai-workflow-design
description: "Allocate each step of a chosen business workflow across deterministic rules, classical ML, bounded LLM calls, or human judgment with exception paths and trial design. Use when deciding what to automate, where AI adds value, or when a workflow must abstain. Not for picking competing business problems (use-case-selection), agent loops (agent-design), or full benchmarking (ai-evaluation)."
---

# AI workflow design

Put deterministic code where rules are exact, bounded models where interpretation adds value, and humans where authority or ambiguity belongs.

**Maturity:** Experimental — verify allocations, baseline metrics, and trial results in the target engagement.

## Why this exists

Teams routinely wrap an entire business process in a single LLM prompt when 70% of the steps are deterministic lookups, policy validations, or simple classifiers — creating fragile, expensive workflows that fail silently on edge cases. Conversely, inserting an AI suggestion without designing the abstention path or checking unit economics often *lengthens* total handling time because reviewers must reconstruct missing evidence from scratch. This skill forces step-by-step allocation, a no-AI baseline, an early cost/latency sanity check, and clean downstream handoffs before engineering starts.

## When this applies / when it doesn't

Use once a target business workflow is selected and you must decompose it into deterministic rules, classical ML, bounded LLM calls, and human review, define exception/abstention paths, and design a measurable pilot trial.

Not for choosing between competing business opportunities (use core `use-case-selection`), designing multi-step stateful tool loops and crash recovery (use `agent-design`), deep token/latency/quota modeling (use `ai-economics-and-latency`), or running versioned release benchmarks (use `ai-evaluation`).

## Prerequisites

- Current end-to-end process (at least one normal case and one messy exception), decision authority per step, data-use limits, and a measurable business baseline (accuracy, turnaround, rework cost).
- If baseline metrics are missing, mark expected benefit `[unverified]` and make baseline capture part of the trial.

**Standalone workspace, OKF v0.3, evidence, and authority rules:**
1. **Workspace:** Use `FDE_WORKSPACE` if set (stop if unavailable; never fall back). Otherwise check only repo root `.fde/` and exact sibling `../<repo-name>-fde/` (ask if both exist; verify charter `Repository` and `Location`). If neither exists, use core `fde-orient` when installed or agree a workspace with a minimal charter.
2. **OKF v0.3 output:** Start the artifact with valid YAML 1.2 frontmatter (`type: AI Engineering Record`, `title`, `description`, `tags`, `status` — set `status: deprecated` and `superseded_by` on replacement — `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`). Preserve prior evidence, unknown `x-*` keys, and unrelated sections on update.
3. **Evidence tags:** Label non-trivial claims inline with `[confirmed]`, `[inferred]`, or `[unverified]` plus `[^src]` footnotes mapped to `sources[]`.
4. **Privacy:** Use team roles (`team:<role>`) and approved reviewer IDs (`human:<approved-id>`) only. Use synthetic cases in the artifact; keep customer PII, credentials, and candid remarks about colleagues out.
5. **Authorization:** Produce a design draft by default. Obtain explicit user authorization before running live data trials, paid model calls, or production workflow changes.
6. **Optional packs:** Core skills (`use-case-selection`, `requirements-to-spec`, `outcome-measurement`) are optional; if unavailable, record the handoff gap in `## Gaps and unknowns`.

## Procedure

### 1. Map decisions, not screens — and capture a no-AI baseline

Trace one representative happy path and one high-cost exception from intake to verifiable end state. Separate **reading**, **interpreting**, **validating**, and **acting**. Record what facts exist at each step and who holds decision authority.

Establish what deterministic lookups, business rules, or the current manual workflow already achieve (throughput, error rate, rework rate, unit cost, turnaround). Keep a no-model alternative on the table wherever added judgment delivers marginal lift.

### 2. Allocate every step using the 4-way Decision Matrix

Assign each decision step to the cheapest, most deterministic method that meets error tolerances:

| Method | Best fit | Avoid when | Required check |
|---|---|---|---|
| **Deterministic rules / code** | Exact math, policy thresholds, schema/lookup checks, state transitions | Unstructured free text with unbounded phrasing | Unit & contract tests |
| **Classical ML / structured scorer** | High-volume tabular risk/fraud/ranking/routing with labelled history and tight latency (< 50 ms) | Cold-start text synthesis or sparse labels | Calibration & drift monitor |
| **Bounded LLM** | Free-text extraction, grounded synthesis, nuance classification, draft generation with testable schema | Exact arithmetic, authoritative policy gating, or ungrounded facts | Schema + groundedness eval |
| **Human judgment** | High-consequence approvals, ambiguous disputes, policy exceptions, legal/regulated sign-off | High-volume repetitive formatting or trivial lookups | Sized queue & audit trail |

Distinguish **proposing a candidate value** (safe for a bounded LLM) from **committing a record or external action** (deterministic gate + authorized owner).

### 3. Design abstention, exception paths, and unit-economics sanity checks

Define explicit triggers that route a case out of automation into a named fallback queue: missing required fields, conflicting sources, schema failure, downstream timeout, or contested user appeal. Specify what context survives handoff and how duplicate processing is prevented. Never invent arbitrary model-confidence cutoffs without empirical calibration (`ai-evaluation`).

Run a quick **unit-economics and latency sanity check**: estimate LLM calls per case, rough token cost (including retries and human rework), and whether end-to-end latency fits synchronous UX vs async batch. If cost per task threatens ROI or volume/SLA is non-trivial, route immediately to `ai-economics-and-latency`.

### 4. Route components to downstream skills and define a bounded trial

Map each allocated component to its downstream engineering owner/skill (retrieval -> `rag-engineering`, prompt/schema -> `prompt-engineering`, stateful tool loop -> `agent-design`, review queue -> `human-in-the-loop`, action gates -> `agent-action-safety`, non-agentic policy/security -> `ai-red-teaming-and-guardrails`, cost/latency -> `ai-economics-and-latency`, release evidence -> `ai-evaluation`).

Define a small comparable pilot trial against the no-AI baseline on equivalent cases — counting end-to-end **net completed accuracy including manual rework**, latency, and cost — with explicit veto criteria and a named go/no-go owner.

**Stop** when every step has an allocation, verifiable check, owner, fallback, sanity-checked economics, and downstream routing (or missing baseline/authority is logged as a blocker).

## Output template

Write `<workspace>/ai/workflow-<name>.md`:

````markdown
---
type: AI Engineering Record
title: AI workflow design — <scope>
description: Four-way step allocation, exception paths, economics sanity check, and downstream component routing for <scope>.
tags: [ai, ai-workflow-design, architecture, <workflow>]
status: draft # draft | reviewed | stable | live | deprecated
# superseded_by: ./workflow-<name>-v2.md
generated:
  by: fde-skills/ai-workflow-design
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: ops
    resource: /discovery/workflow-<name>.md
    title: Current manual workflow baseline
  - id: policy
    resource: /03-requirements.md
    title: Workflow requirements and SLA
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA> # or "no repository yet"
x-fde-confidence: "<confirmed rules/baseline vs inferred rework savings vs unverified token spend>"
x-fde-owner: "team:<product-or-ops-role>"
x-fde-skill: ai-workflow-design
---

# AI workflow design — <scope>

## Executive Verdict

<2-4 sentences: proceed / stay-deterministic / investigate verdict, split of automated vs human steps, biggest risk or missing baseline, and next downstream skill.>

## Workflow allocation diagram

```mermaid
flowchart LR
    In["Free-Text Dispatch Request"] --> LLM["1. Bounded LLM: Parse Address & Intent (Strict JSON)"]
    LLM -->|null / parse fail| Queue["Human Dispatcher Queue"]
    LLM -->|structured fields| Rules["2. Deterministic Lookup: Zone & SLA Eligibility"]
    Rules -->|unserviced / missing unit| Queue
    Rules -->|exact match| Act["3. Deterministic Commit: Create Route Ticket"]
```

## Baseline and step allocation

- **No-AI baseline:** 420 requests/day handled manually; avg 4.2 min/case (\$2.80 labor/case), 6.5% misroute rate `[confirmed]`[^ops].
- **Economics & latency sanity check:** 1 small LLM call (~1.2k in / 200 out tokens, ~\$0.002/case, ~1.1s p95) leaves > \$2.50/case headroom even with 15% human escalation; full quota/waterfall check routed to `./economics-<workflow>.md` `[inferred]`[^policy].

| Step & available facts | Allocation & rationale | Output check | Authority | Fallback & owner |
|---|---|---|---|---|
| 1. Parse free-text address | **Bounded LLM** — unstructured phrasing varies widely | Strict JSON schema with nullable `unit` | Proposes only | Missing field -> `team:dispatch-ops` queue |
| 2. Check serviced zone | **Deterministic rules** — authoritative GIS/zip table | Exact lookup match (`zone_id`) | Authoritative `[confirmed]`[^policy] | Ambiguous zone -> `team:dispatch-ops` |
| 3. High-value rush override (> \$500) | **Human judgment** — financial exception risk | Logged approval reason | `team:dispatch-lead` | Hold pending decision (never auto-approve) |

## Downstream component routing

| Component | Target skill | Key handoff artifact | Priority |
|---|---|---|---|
| Address extraction contract & nulls | `prompt-engineering` | `./prompt-<name>.md` | P0 |
| Cost waterfall & peak RPM sizing | `ai-economics-and-latency` | `./economics-<workflow>.md` | P0 |
| Dispatcher exception queue & SLAs | `human-in-the-loop` | `./review-<name>.md` | P1 |
| Release benchmark vs manual baseline | `ai-evaluation` | `./evaluation-<workflow>.md` | P1 |

## Trial design and veto gates

- **Comparison:** 200 paired historical/shadow cases scored end to end (correct route including rework time).
- **Veto criteria:** Any unserviced address auto-dispatched (0 tolerance); net handling time worse than manual baseline. Decision owner: `team:ops-director`.

## Gaps and unknowns

- Exact peak-hour burst arrival rate for dispatcher queue not yet measured `[unverified]` — Owner: `team:dispatch-ops`.

## Related concepts

- [AI economics and latency](./economics-<workflow>.md)
- [Prompt engineering](./prompt-<name>.md)
- [Human-in-the-loop review](./review-<name>.md)
````

## Common traps

- **Using an LLM for deterministic policy or arithmetic:** Letting a language model compute discounts, SLA eligibility, or date math introduces avoidable hallucinations when 10 lines of code are 100% reliable.
- **Inventing uncalibrated confidence thresholds:** Shipping `"auto-approve if model confidence >= 0.85"` treats uncalibrated logprobs or self-reported scores as real probabilities.
- **Ignoring reviewer reconstruction overhead:** A fast AI draft that omits source links forces reviewers to re-read every underlying record, making the "assisted" process slower than manual work.
- **Skipping the no-AI baseline:** Without measuring what simple rules, lookups, or classical ML already achieve, teams cannot tell whether the LLM actually justifies its latency and operational complexity.
- **Conflating proposal with execution authority:** Allowing a bounded generation step to mutate records directly bypasses deterministic validation and approval ownership.
- **Forgetting exception and abstention paths:** Designing only for clean inputs leaves ambiguous, missing, or malformed cases either crashing silently or forcing fabricated answers.
- **Deferring unit economics until after build:** Discovering post-pilot that retries, long RAG contexts, or specialist rework erase the margin wastes weeks of engineering.
