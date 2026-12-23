---
name: ai-failure-analysis
description: "Isolate root causes of bad AI outputs or actions via single-trace stage forensics and batch Pareto error bucketing across the 8-stage AI pipeline. Use when debugging wrong answers, hallucinated citations, misfired tools, or clustered production failures. Not for live outage containment (incident-triage), full release scoring (ai-evaluation), or corpus redesign (rag-engineering)."
---

# AI failure analysis

Find the earliest pipeline stage where reality diverged — whether dissecting one broken trace or Pareto-bucketing 50 production errors.

**Maturity:** Experimental — verify stage traces and replay evidence in the target engagement.

## Why this exists

When an AI feature returns a bad answer or misfires a tool, teams instinctively jump straight to editing the prompt — even when 70% of failures originate upstream in broken document parsing, ACL filtering, reranker truncation, or downstream display formatting. Worse, re-running a stochastic model once and seeing a green answer convinces teams the bug vanished when it only hid behind sampling variance. This skill enforces an 8-stage diagnostic tree, supports both single-trace forensics and batch Pareto bucketing, and requires N-trial stochastic reproduction before declaring a fix.

## When this applies / when it doesn't

Use in two modes: **(A) Single-trace forensics** when isolating why one specific answer, citation, abstention, or tool call went wrong, or **(B) Batch Pareto bucketing** when triaging 20–50 failed production or evaluation cases to locate the top systemic failure modes.

Not for active customer-impacting outage containment (route to core `incident-triage` first), scoring a full release candidate against thresholds (use `ai-evaluation`), redesigning an entire retrieval architecture (hand off to `rag-engineering` once stages 2–4 are implicated), or iterating prompt wording (hand off to `prompt-engineering` once stages 5–6 are implicated).

## Prerequisites

- Approved case reference(s) (1 trace or a 20–50 case sample), independent expected outcome and point-in-time source of truth, observed output/effect, stage-level traces (OpenTelemetry spans, retrieval logs, rendered prompts, tool receipts), and exact component/model versions.
- Keep raw sensitive production traces in approved storage; record redacted IDs and synthetic reproductions in the workspace.

**Standalone workspace, OKF v0.3, evidence, and authority rules:**
1. **Workspace:** Use `FDE_WORKSPACE` if set (stop if unavailable; never fall back). Otherwise check only repo root `.fde/` and exact sibling `../<repo-name>-fde/` (ask if both exist; verify charter `Repository` and `Location`). If neither exists, use core `fde-orient` when installed or agree a workspace with a minimal charter.
2. **OKF v0.3 output:** Start the artifact with valid YAML 1.2 frontmatter (`type: AI Engineering Record`, `title`, `description`, `tags`, `status` — set `status: deprecated` and `superseded_by` on replacement — `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`). Preserve prior evidence, unknown `x-*` keys, and unrelated sections on update.
3. **Evidence tags:** Label non-trivial claims inline with `[confirmed]`, `[inferred]`, or `[unverified]` plus `[^src]` footnotes mapped to `sources[]`. Never assign a root cause to an unobserved stage.
4. **Privacy:** Use team roles (`team:<role>`) and approved reviewer IDs (`human:<approved-id>`) only. Never paste customer PII, secrets, raw restricted logs, or colleague commentary into the artifact.
5. **Authorization:** Draft forensic reports and replay plans by default. Never reissue a failing live external tool action during replay; use synthetic records and simulated effects, and obtain explicit authorization before paid replay runs.
6. **Optional packs:** Core skills (`incident-triage`, `observability-gap`, `post-incident-review`) are optional; if unavailable, record the handoff gap in `## Gaps and unknowns`.

## Procedure

### 1. Confirm the failure and select analysis mode

Reconstruct the ground-truth expected outcome *independently of the grader* at the timestamp of the failure. Separate: (a) genuinely wrong answer/effect, (b) faulty grader or stale rubric, and (c) outdated source-of-truth expectation. If customer impact is active and ongoing, escalate to core `incident-triage` immediately.

Choose **Single-trace mode** (one severe/unexplained failure) or **Batch Pareto mode** (20–50 failed eval/prod traces — stratify across user tiers or override reason codes before bucketing).

### 2. Walk the 8-stage AI pipeline diagnostic tree

Inspect observations from Stage 1 forward and stop at the **earliest evidenced divergence** (label any stage with missing telemetry `UNOBSERVED` — never guess across a blind spot):

| Stage | What to inspect | Typical failure signature | Downstream owner / skill |
|---|---|---|---|
| **1. Input & caller context** | Raw query, locale, tenant/principal token, input normalizer | Corrupted encoding, dropped filter, wrong tenant context | App engineering |
| **2. Corpus & ACL eligibility** | Source doc version, effective date, parsed text, ACL pre-filter | Missing/superseded doc, garbled table/OCR, wrong ACL tag | `rag-engineering` |
| **3. Retrieval fetch** | Top-`M` BM25/dense candidates before reranking | Gold span absent from top-50 (Recall@50 miss) | `rag-engineering` |
| **4. Reranker & top-`k` cut** | Reranker scores, dedup rules, top-`k` selection | Gold span fetched at #12, dropped below top-6 cutoff | `rag-engineering` |
| **5. Context assembly & prompt** | Exact rendered prompt string, token truncation, delimiters | Chunk truncated by budget; empty template variable; bad delimiter | `prompt-engineering` / `agent-design` |
| **6. Model reasoning & stochasticity** | Raw model output, finish reason, schema output across N trials | Correct evidence supplied in prompt, yet model extrapolated/hallucinated | `prompt-engineering` / `ai-evaluation` |
| **7. Tool args & executor gate** | Parsed JSON tool args, policy check, downstream API receipt | Wrong arg format, denied by policy, ambiguous timeout | `agent-design` / `agent-action-safety` |
| **8. Post-processing & grader** | Formatter, UI renderer, citation linker, or eval grader script | Raw model output was right; formatter overwrote field or grader misparsed | App engineering / `ai-evaluation` |

In **Batch Pareto mode**, tag every sampled case with its single earliest failing stage (`S1`–`S8` or `UNOBSERVED`) and rank buckets by frequency and severity so engineering targets the top 1–2 root causes first.

### 3. Form falsifiable hypotheses and run the N-trial stochastic replay protocol

For each top hypothesis, state one discriminating prediction and what observation would falsify it.

Execute a **safe N-trial replay** against synthetic fixtures and suppressed external effects:
- Freeze model snapshot, prompt, index revision, and code SHA; vary **only one factor** against the failing case AND a known-good control case.
- Run **`N = 5–10` independent trials** (even at `temperature=0`, API serving variance can be non-deterministic):
  - **`N/N` fails** -> deterministic defect (parsing, code, filter, hard prompt flaw).
  - **`1..(N-1)/N` fails** -> stochastic reliability defect (requires structural guardrail, schema change, or higher `pass^k` bar — a single passing rerun proves nothing).
  - **`0/N` fails** -> environmental/data/revision drift since the original incident (inspect index version, live API response, or missing telemetry).

### 4. Define boundary assertions, regression cases, and ownership

Specify (a) a stage-boundary check (e.g., Recall@6 or formatter unit test) AND (b) an end-to-end task regression case added to `ai-evaluation` (without leaking into the frozen held-out set). Assign corrective work to the implicated component owner, log any `UNOBSERVED` stage into core `observability-gap` if installed, and state the objective closure evidence.

**Stop** when the earliest failing stage (or Pareto table), N-trial replay classification (or unrun test plan), minimal regression case, and owning team/skill are documented.

## Output template

Write `<workspace>/ai/failure-<name>.md`:

````markdown
---
type: AI Engineering Record
title: AI failure analysis — <scope>
description: Eight-stage pipeline trace forensics, batch Pareto error bucketing, and N-trial stochastic replay for <scope>.
tags: [ai, ai-failure-analysis, debugging, <workflow>]
status: draft # draft | reviewed | stable | live | deprecated
# superseded_by: ./failure-<name>-v2.md
generated:
  by: fde-skills/ai-failure-analysis
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: traces
    resource: logs/eval-run-42-redacted.json
    title: Redacted failure batch (n=30 cases)
  - id: fmt
    resource: src/output/formatter.py
    title: Response branch formatter
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA> # or "no repository yet"
x-fde-confidence: "<confirmed S4/S8 root causes vs unobserved S2 OCR logs>"
x-fde-owner: "team:<ai-or-platform-role>"
x-fde-skill: ai-failure-analysis
---

# AI failure analysis — <scope>

## Executive Verdict

<2-4 sentences: analysis mode (single-trace / batch Pareto), dominant earliest diverging stage(s), N-trial reproduction class (deterministic / stochastic / drift), and highest-leverage fix owner.>

## Eight-stage pipeline diagnostic tree

```mermaid
flowchart LR
    S1["1. Input"] --> S2["2. Corpus/ACL"] --> S3["3. Retrieval"] --> S4["4. Reranker"]
    S4 --> S5["5. Context/Prompt"] --> S6["6. Model/Stochastic"] --> S7["7. Tool/Exec"] --> S8["8. Post-Proc/Grader"]
    style S4 fill:#f9d5a7,stroke:#d97706
    style S8 fill:#fca5a5,stroke:#dc2626
```

## Batch Pareto error bucketing (n=30 prod overrides)

| Earliest diverging stage | Count | % of failures | Representative symptom | Owning team / next skill |
|---|---|---|---|---|
| **S4. Reranker & top-`k` cut** | 14 | 46.7% | Exception footnote ranked #9, dropped below top-6 `[confirmed]`[^traces] | `rag-engineering` (`team:search`) |
| **S8. Post-processing** | 9 | 30.0% | Model returned `Branch A`; formatter fell back to default `Branch B` `[confirmed]`[^fmt] | App eng (`team:web-api`) |
| **S6. Model stochasticity** | 4 | 13.3% | Model extrapolated warranty term on 2/5 trials `[confirmed]`[^traces] | `prompt-engineering` (`team:ai-eng`) |
| **UNOBSERVED (missing prompt log)** | 3 | 10.0% | Rendered context not logged on legacy worker `[unverified]` | `observability-gap` (`team:platform`) |

## Single-trace forensics & N-trial replay (Case `F-108`)

| Stage | Expected | Observed & source | Divergence |
|---|---|---|---|
| S1–S5 Input -> Rendered prompt | Contains `Branch A` policy span | Verified in redacted prompt log `[confirmed]`[^traces] | None |
| S6 Raw model JSON | `{"branch": "Branch A"}` | Raw response `{"branch": "Branch A"}` `[confirmed]`[^traces] | None |
| **S8 Display formatter** | Displays `Branch A` | `src/output/formatter.py:74` overwrote via stale cache key -> `Branch B` `[confirmed]`[^fmt] | **First divergence (S8)** |

- **N-trial replay (`N=5`, synthetic fixture + control `C-01`):** `5/5` fails on `F-108` pre-fix (**deterministic S8 bug**); `0/5` fails after formatter key fix; `5/5` passes on control `C-01` `[confirmed]`[^fmt].

## Regression assertions and closure criteria

- **Boundary test:** Unit test `tests/test_formatter.py::test_preserves_branch_a` (blocks CI).
- **Eval regression:** Add synthetic `F-108` and 5 S4 footnote cases to `ai-evaluation` dev/regression suite (held-out split kept untouched). Closure requires 0/5 replay fails + Recall@6 >= 0.90.

## Gaps and unknowns

- Legacy worker pool omits rendered prompt hashes on 10% of traces `[unverified]` — Owner: `team:platform`.

## Related concepts

- [RAG engineering](./retrieval-<name>.md)
- [Prompt engineering](./prompt-<name>.md)
- [AI evaluation](./evaluation-<workflow>.md)
````

## Common traps

- **Editing the prompt before inspecting the rendered context:** Most "hallucinations" are actually Stage 2–4 parsing, ACL, or reranking misses where the right evidence never reached the model.
- **Treating a single green rerun as proof of a fix:** Stochastic failures easily pass once in a manual retest; always run `N = 5–10` frozen trials to separate deterministic fixes from sampling luck.
- **Confusing search rank with model input:** A document sitting at rank #1 in retrieval logs can still be truncated, deduplicated, or stripped by a token budget at Stage 5.
- **Blaming an unobserved stage:** Assigning root cause to retrieval or reasoning without inspecting that stage's trace creates plausible-sounding fiction; log blind spots as `UNOBSERVED`.
- **Chasing one loud anecdote instead of Pareto bucketing:** Fixing a rare 2% edge case while a single reranker or formatter bug drives 45% of errors wastes sprint capacity.
- **Replaying mutating actions against production:** Re-running a failing agent trace with live credentials can duplicate real refunds, emails, or tickets; always replay against isolated synthetic fakes.
- **Forgetting to check the grader and expectation:** A surprising fraction of "model regressions" turn out to be outdated ground-truth labels or brittle string-matching graders at Stage 8.
