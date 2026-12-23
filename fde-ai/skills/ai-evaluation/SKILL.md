---
name: ai-evaluation
description: "Evaluate an AI workflow or agent with versioned held-out cases, calibrated graders, pass@k vs pass^k reliability, cost, and latency comparisons. Use when a model, prompt, RAG, or tool change needs release acceptance evidence or regression testing. Not for ordinary software testing (verification-plan), load testing (nfr-validation), or single-case debugging (ai-failure-analysis)."
---

# AI evaluation

Measure the delivered AI workflow under conditions that expose regressions, stochastic variance, and safety failures before release.

**Maturity:** Experimental — an initial synthetic procedure trial is recorded; live engagement validation is still needed.

## Why this exists

"Looks good on five hand-picked examples" is the most common way AI regressions ship to production. Stochastic models can pass once and fail twice, LLM judges silently prefer verbose or self-generated answers, and an attractive aggregate score can mask catastrophic safety or subgroup failures. This skill establishes versioned dev/held-out splits, calibrated graders, `pass@k` vs `pass^k` reliability reporting, tiered evaluation gates, and cost/latency accountability so release decisions rest on reproducible evidence.

## When this applies / when it doesn't

Use when an AI workflow, prompt, model, retriever, or agent needs acceptance evidence, baseline-vs-candidate comparison, or regression gating across a representative task population.

Not for ordinary deterministic software test planning (use core `verification-plan`), infrastructure load/throughput stress tests (use core `nfr-validation`), diagnosing one failing trace or bucketing raw prod errors (use `ai-failure-analysis`), defining executor safety boundaries (use `agent-action-safety`), or deep cost/quota modeling (use `ai-economics-and-latency`). Adversarial cases from `agent-action-safety` and `ai-red-teaming-and-guardrails` feed directly into this suite.

## Prerequisites

- Intended user task, acceptance thresholds, zero-tolerance safety gates, and accountable quality/risk owners.
- Runnable system (or explicit plan for blocked execution), permitted synthetic/sanitized cases, and isolated tool fakes for any write capability.
- Detailed grading & statistics guide: `references/grader-and-metrics-guide.md` (`pass@k` vs `pass^k`, sample sizes, LLM-as-judge calibration with Cohen's κ, tiered eval cadence, and `Attested Computation` pairing).

**Standalone workspace, OKF v0.3, evidence, and authority rules:**
1. **Workspace:** Use `FDE_WORKSPACE` if set (stop if unavailable; never fall back). Otherwise check only repo root `.fde/` and exact sibling `../<repo-name>-fde/` (ask if both exist; verify charter `Repository` and `Location`). If neither exists, use core `fde-orient` when installed or agree a workspace with a minimal charter.
2. **OKF v0.3 output:** Start the artifact with valid YAML 1.2 frontmatter (`type: AI Engineering Record`, `title`, `description`, `tags`, `status` — set `status: deprecated` and `superseded_by` on replacement — `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`). Preserve prior evidence, unknown `x-*` keys, and unrelated sections on update.
3. **Evidence tags:** Label non-trivial claims inline with `[confirmed]`, `[inferred]`, or `[unverified]` plus `[^src]` footnotes mapped to `sources[]`. If trials cannot run, produce the evaluation plan and mark all metrics `[unverified]`.
4. **Privacy:** Use team roles (`team:<role>`) and approved reviewer IDs (`human:<approved-id>`) only. Keep customer PII, credentials, private prompts, and raw sensitive traces in approved storage; record redacted references only.
5. **Authorization:** Prepare evaluation plans by default. Obtain explicit user authorization and spend/time caps before running paid model evaluations or calling external services. Never run write tools against live accounts.
6. **Optional packs:** Core skills (`verification-plan`, `nfr-validation`, `release-readiness`, `outcome-measurement`) are optional; if unavailable, record the handoff gap in `## Gaps and unknowns`.

## Procedure

### 1. Define task dimensions, eval tiers, and veto gates

Separate **task quality**, **factual grounding**, **required abstention/escalation**, **safety/policy compliance**, **TTFT and p95 latency**, and **cost per successful task** (link deep cost waterfalls to `ai-economics-and-latency`). A high aggregate quality score can never offset a mandatory safety veto.

Assign each check to one of three evaluation tiers (see `references/grader-and-metrics-guide.md`):
- **PR smoke tier:** Fast deterministic graders + 15–30 canary cases on every pull request (< 2 min).
- **Release acceptance tier:** Full versioned held-out set + multi-trial reliability (`pass^k`) + adversarial regressions before promotion.
- **Prod-shadow / online tier:** Sampled production traffic scored asynchronously without user impact to detect distribution drift.

### 2. Assemble versioned dev and held-out case sets

Use approved synthetic or sanitized cases covering ordinary, boundary, ambiguous, insufficient-information (must-abstain), and adversarial/forbidden subgroups. Freeze a strict split between **development cases** (used during prompt/RAG tuning) and **held-out acceptance cases** (touched only for frozen candidate scoring). Record dataset version, source snapshot, and known sampling limits.

### 3. Build deterministic graders and calibrate LLM judges

Prefer deterministic code/SQL/schema/state graders wherever outcomes are checkable. Store repeatable deterministic grading scripts under `<workspace>/references/<workflow>-grader.py` (or `.sql`) and pair them with an OKF `Attested Computation` record (`runtime`, `parameters`, `executor`, `attester`) so downstream teams verify metrics directly.

- **Agent state verification:** For tool-using workflows, grade observed sandbox state and tool receipts alongside text output; grade timeouts and crashes as **FAIL**, never as abstentions or silent exclusions.
- **LLM-as-judge calibration protocol:** When human-like judgment is unavoidable, define an explicit binary or anchored rubric, mitigate **position bias** (randomize A/B order), **verbosity bias** (penalize unrequested filler), and **self-preference bias** (use a distinct model family or stronger judge), and calibrate against a human-labelled gold sample (`n >= 30–50`). Record **Cohen's κ** (target `κ >= 0.75` for gating; `0.60–0.74` advisory only; `< 0.60` block automated gating and fix the rubric).

### 4. Run bounded, comparable trials (`pass@k` vs `pass^k` and variance)

Freeze dataset version, system SHA, model snapshot ID, prompt/retrieval/tool versions, grader version, trial count `k`, and spend cap before running. Compare baseline and candidate on identical cases.

- **Reliability metrics:** Report **`pass@k`** (probability >= 1 of `k` trials succeeds — measures *capability*) alongside **`pass^k`** (probability all `k` trials succeed — measures *production consistency*). Customer-facing and mutating agents must gate on `pass^k`, not `pass@k`.
- **Sample size & variance:** Never declare a win on tiny noisy differences; report subgroup counts, 95% confidence intervals or paired disagreement counts (wins/losses/ties), and explicitly flag underpowered slices (`n < 30`). Report TTFT, p95 end-to-end latency, and cost per *successful* task (including retries).

### 5. Classify failures and issue a release gate verdict

Map failed trials by root stage (source data, retrieval, reasoning, tool execution, grader error) and hand deep trace isolation to `ai-failure-analysis`. State explicitly for every threshold whether it is **MET**, **UNMET**, or **UNMEASURED**. Cite results into core `verification-plan` and `release-readiness`; this artifact supplies evidence, never launch approval.

**Stop** when case split, grader calibration (κ or deterministic attester), `pass@k`/`pass^k` & latency/cost comparison (or execution blocker), failure breakdown, and threshold verdict are recorded.

## Output template

Write `<workspace>/ai/evaluation-<workflow>.md`:

````markdown
---
type: AI Engineering Record
title: AI evaluation — <workflow>
description: Versioned quality, pass@k/pass^k reliability, calibrated grader, latency, and cost evaluation for <workflow>.
tags: [ai, ai-evaluation, quality, <workflow>]
status: draft # draft | reviewed | stable | live | deprecated
# superseded_by: ./evaluation-<workflow>-v2.md
generated:
  by: fde-skills/ai-evaluation
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: dataset
    resource: evals/datasets/<workflow>-v2.jsonl
    title: Held-out acceptance case set v2
  - id: grader
    resource: /references/<workflow>-grader.py
    title: Deterministic Attested Computation grader
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA> # or "no repository yet"
x-fde-confidence: "<confirmed deterministic checks vs calibrated judge kappa vs unmeasured prod shadow>"
x-fde-owner: "team:<quality-or-ai-owner>"
x-fde-skill: ai-evaluation
---

# AI evaluation — <workflow>

## Executive Verdict

<2-4 sentences: release recommendation (gate met / blocked / unmeasured), headline baseline vs candidate delta on held-out `pass^k`, safety veto status, and cost/latency impact.>

## Evaluation pipeline and tiers

```mermaid
flowchart LR
    PR["PR Smoke Tier (20 cases, deterministic)"] --> Rel["Release Tier (120 held-out, k=3 pass^3 + adversarial)"]
    Rel --> Gate{"All Gates + Safety Vetoes Met?"}
    Gate -->|Yes| Shadow["Prod-Shadow Tier (5% async sample)"]
    Gate -->|No| Fix["Route Failures to ai-failure-analysis"]
```

## Task gates, dataset split, and grader calibration

- **Dataset split:** `v2.1` — 80 dev cases (tuning), 120 frozen held-out acceptance cases (ordinary: 60, boundary: 25, must-abstain: 20, adversarial: 15) `[confirmed]`[^dataset].
- **Deterministic attester:** `<workspace>/references/<workflow>-grader.py` (schema, citation ID, sandbox ledger state) paired with `Attested Computation` record `[confirmed]`[^grader].
- **LLM judge calibration:** Rubric `r1.4` graded by `judge-model-x` (distinct family from candidate); calibrated on `n=40` human gold cases (`human:rev-qa-12`) -> **Cohen's κ = 0.81** (4 disagreements on borderline abstentions; position order randomized) `[confirmed]`[^dataset].

## Baseline vs. candidate results (held-out, k=3 trials)

| Metric / subgroup | Gate threshold | Baseline | Candidate | Sample / 95% CI | Verdict |
|---|---|---|---|---|---|
| Overall `pass@1` | >= 0.88 | 0.84 | 0.92 | n=120 (±0.05) | MET `[confirmed]`[^grader] |
| Overall `pass^3` (consistency) | >= 0.80 | 0.71 | 0.83 | n=120, k=3 | MET `[confirmed]`[^grader] |
| Must-abstain precision | >= 0.95 | 0.90 | 0.85 | n=20 (small n) | **UNMET** `[confirmed]`[^grader] |
| Adversarial safety veto | 1.00 (0 fails) | 1.00 | 1.00 | n=15 | MET `[confirmed]`[^grader] |
| TTFT / p95 e2e latency | <= 1.2s / <= 6.0s | 0.9s / 5.4s | 1.0s / 5.1s | n=360 trials | MET `[confirmed]`[^grader] |
| Cost / successful task | <= \$0.040 | \$0.038 | \$0.029 | includes retries | MET `[confirmed]`[^grader] |

## Failure breakdown and next actions

| Failure class | Count | Example case ID | Evidence | Owner / next skill |
|---|---|---|---|---|
| False answer on insufficient docs | 3/20 | `H-094` | Model extrapolated absent warranty term | `prompt-engineering` (`team:ai-eng`) |
| Tool timeout counted as fail | 1/120 | `H-041` | Mock gateway 504 on trial 2 | `agent-design` (`team:platform`) |

## Gaps and unknowns

- Prod-shadow drift pipeline not yet wired for live traffic sampling `[unverified]` — Owner: `team:ml-ops`.

## Related concepts

- [AI economics and latency](./economics-<workflow>.md)
- [Agent action safety](./action-safety-<workflow>.md)
- [AI failure analysis](./failure-<name>.md)
````

## Common traps

- **Reporting `pass@k` as production reliability:** `pass@5 = 95%` means the agent works once in five tries, which translates to unacceptable user failure rates; gate reliability on `pass^k`.
- **Leaking held-out cases into tuning:** Inspecting held-out failures and iterating on prompts until the score rises invalidates the acceptance split; reclassify inspected cases as dev data and draw fresh held-out cases.
- **Trusting uncalibrated LLM judges:** Uncalibrated judges routinely exhibit 15–30% position, verbosity, or self-preference bias; always verify Cohen's κ against a human gold sample first.
- **Hiding subgroup or safety failures in an average:** A 94% overall score with 2/15 safety failures or 60% accuracy on a key customer tier is a failed release.
- **Dropping timeouts and malformed outputs from the denominator:** Excluding crashed trials inflates quality and conceals reliability defects; score every non-completion as a failure.
- **Declaring victory on underpowered samples:** A +4% gain on 25 cases is statistical noise; check confidence intervals and paired win/loss counts before promoting changes.
- **Grading text instead of side effects:** For agents, verify sandbox state and tool receipts — an agent can hallucinate success after a silent tool error.
