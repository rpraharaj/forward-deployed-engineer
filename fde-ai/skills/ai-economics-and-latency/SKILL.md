---
name: ai-economics-and-latency
description: "Model end-to-end AI token spend, call-graph cost, TTFT and p95 latency waterfalls, model-tier routing, provider TPM/RPM quotas, and unit economics vs manual baselines. Use when sizing inference budgets, fixing slow AI responses, avoiding rate-limit throttling, or validating ROI before launch. Not for quality scoring (ai-evaluation) or general infra load testing (nfr-validation)."
---

# AI economics and latency

Count every token, retry, waterfall millisecond, and provider quota before pilot volume turns a clever prototype into an unsustainable bill.

**Maturity:** Experimental — verify token logs, provider rate limits, and pricing tables against the target engagement.

## Why this exists

AI prototypes almost always look cheap and fast on ten cherry-picked queries. In production, multi-chunk RAG contexts, hidden reasoning tokens, agent retry loops, uncached system prompts, and specialist rework multiply real cost per completed task by 5x–15x — while sequential tool calls push p95 latency past UX limits and Monday morning bursts hit provider TPM/RPM ceilings with HTTP 429 cascades. This skill models full call-graph economics, TTFT vs p95 latency waterfalls, model routing/caching/batching levers, quota headroom, and ROI against the manual baseline.

## When this applies / when it doesn't

Use when sizing inference budgets, diagnosing slow TTFT or p95 response times, choosing model tiers or batch vs streaming execution, calculating provider TPM/RPM quota headroom and fallback capacity, or comparing cost-per-successful-task against a manual or deterministic baseline.

Not for deciding which workflow steps should use AI at all (start with `ai-workflow-design`), measuring task accuracy and `pass^k` quality gates (use `ai-evaluation`), running general non-AI load and infrastructure stress tests (use core `nfr-validation`), or tracking post-launch business KPIs over quarters (use core `outcome-measurement`).

## Prerequisites

- Workflow call graph (`ai/workflow-<name>.md` or `ai/agent-<name>.md`), pinned model price card and token-rate measurements, expected average and peak request volume (hourly/daily bursts), target TTFT and p95 latency SLAs, provider tier TPM/RPM quotas, and manual/existing unit cost baseline.
- If pricing, token telemetry, or provider quotas are not yet confirmed, model explicit ranges and mark assumptions `[inferred]` or `[unverified]`.

**Standalone workspace, OKF v0.3, evidence, and authority rules:**
1. **Workspace:** Use `FDE_WORKSPACE` if set (stop if unavailable; never fall back). Otherwise check only repo root `.fde/` and exact sibling `../<repo-name>-fde/` (ask if both exist; verify charter `Repository` and `Location`). If neither exists, use core `fde-orient` when installed or agree a workspace with a minimal charter.
2. **OKF v0.3 output:** Start the artifact with valid YAML 1.2 frontmatter (`type: AI Engineering Record`, `title`, `description`, `tags`, `status` — set `status: deprecated` and `superseded_by` on replacement — `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`). Preserve prior evidence, unknown `x-*` keys, and unrelated sections on update.
3. **Evidence tags:** Label non-trivial claims inline with `[confirmed]`, `[inferred]`, or `[unverified]` plus `[^src]` footnotes mapped to `sources[]`.
4. **Privacy:** Use team roles (`team:<role>`) and approved reviewer IDs (`human:<approved-id>`) only. Never include API keys, confidential vendor discount clauses without approval, customer PII, or colleague remarks.
5. **Authorization:** Draft models and sizing plans by default. Obtain explicit user authorization before running paid load/benchmark probes, provisioning reserved/PTU capacity, or changing production routing.
6. **Optional packs:** Core skills (`nfr-baseline`, `nfr-validation`, `outcome-measurement`) are optional; if unavailable, record the handoff gap in `## Gaps and unknowns`.

## Procedure

### 1. Account for the full call graph and every token class

Trace every AI and supporting call executed per user task (embeddings, reranker, classifier/router, guardrail checks, main generator, tool-loop iterations, fallback retries, and judge/shadow eval sampling). Never price only the happy-path prompt.

Break down five distinct token classes per step: **uncached input**, **KV-cached input**, **visible output**, **hidden/thinking reasoning tokens** (often billed at output rates and driving 3x–8x spend/latency spikes), and **RAG context chunk bloat**. Compute:
$$\text{Cost per successful task} = \frac{\text{Mean inference + retrieval cost per attempt}}{\text{First-pass success rate}} + \text{Human escalation fraction} \times \text{Manual review cost}$$

### 2. Build the TTFT vs p95 end-to-end latency waterfall

Measure or estimate **p50 and p95** for every sequential segment along the critical path:
- **Prefill / TTFT (Time to First Token):** Auth/gateway + input guardrail + retrieval/rerank + prompt prefill (heavily improved by static-prefix caching). Governs perceived responsiveness in streaming UX.
- **Decode & tool loops (End-to-End p95):** `(output_tokens + reasoning_tokens) / decode_tok_per_sec` summed across sequential turns + tool API round-trips + output guardrail. Governs blocking APIs, webhook timeouts, and agent SLAs.

Identify the single dominant bottleneck stage before proposing optimizations.

### 3. Evaluate model-tier routing, caching, and batching levers

Quantify the cost, latency, and quality trade-off of each architectural lever (verify zero quality regression via `ai-evaluation`):

| Optimization lever | Cost impact | Latency impact | When to apply / watch out |
|---|---|---|---|
| **Static-prefix KV caching** | -50% to -90% on cached input | -30% to -60% TTFT | Put policy/schema/few-shots first (`prompt-engineering`); verify provider min prefix length |
| **Model-tier routing (cascade)** | -40% to -75% blended | Faster on 70–85% easy slice | Route simple intents to small/fast tier; escalate complex/ambiguous cases to frontier tier |
| **Async Batch API** | ~-50% inference discount | Minutes–hours (non-interactive) | Backfills, nightly summaries, offline evals; never interactive chat |
| **Reasoning-budget / max-tokens cap** | Cuts p99 tail spend | Cuts p95/p99 decode tail | Bound thinking tokens on deterministic/extraction steps |
| **Parallel tool calls & chunk trim** | -15% to -35% input tokens | Eliminates serial RTTs | Trim top-`k` chunks only if Recall@k holds (`rag-engineering`) |

### 4. Size provider TPM / RPM quotas and fallback capacity

Model **peak burst demand** (typically `2.5x–5x` average minute rate during shift starts, end-of-month, or batch triggers):
- `Peak RPM = peak_tasks_per_min * avg_llm_calls_per_task`
- `Peak TPM = peak_tasks_per_min * avg_total_tokens_per_task` (check whether provider counts cached tokens and reasoning tokens against TPM).
- Require **>= 30% headroom** below quota ceilings or provision reserved throughput (PTU/GSU). Define exact HTTP 429 retry/backoff caps, circuit-breaker shed behavior, and cross-region or secondary-model failover (noting any quality delta).

### 5. Compare unit economics against the manual baseline at scale

Present a side-by-side table comparing **manual/existing baseline** vs **AI workflow (including retries, infra, and HITL rework)** across **1x pilot, 5x launch, and 20x full-rollout** volumes. Flag break-even utilization and any assumption that flips ROI negative.

**Stop** when call-graph token math, TTFT/p95 waterfall, optimization trade-offs, peak TPM/RPM quota headroom + failover, and baseline ROI comparison are recorded (with unmeasured pricing/quotas tagged `[unverified]`).

## Output template

Write `<workspace>/ai/economics-<workflow>.md`:

````markdown
---
type: AI Engineering Record
title: AI economics and latency — <workflow>
description: End-to-end token accounting, TTFT/p95 latency waterfall, model routing, TPM/RPM quota sizing, and unit economics for <workflow>.
tags: [ai, ai-economics-and-latency, cost, latency, <workflow>]
status: draft # draft | reviewed | stable | live | deprecated
# superseded_by: ./economics-<workflow>-v2.md
generated:
  by: fde-skills/ai-economics-and-latency
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: wf
    resource: ./workflow-<name>.md
    title: Workflow step allocation and manual baseline
  - id: bench
    resource: logs/latency-probe-2026-12.json
    title: Staging TTFT and token telemetry (n=100)
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA> # or "no repository yet"
x-fde-confidence: "<confirmed staging token/TTFT logs vs inferred 3x peak burst vs unverified PTU pricing>"
x-fde-owner: "team:<platform-or-finops-role>"
x-fde-skill: ai-economics-and-latency
---

# AI economics and latency — <workflow>

## Executive Verdict

<2-4 sentences: unit-economics verdict vs manual baseline, p95 latency compliance against SLA, single biggest cost/latency lever, and any TPM/RPM quota blocker before rollout.>

## Latency waterfall (p95 end-to-end = 4.6s vs 5.0s SLA)

```mermaid
flowchart LR
    A["Auth + Input Guardrail (120 ms)"] --> B["Hybrid Retrieval + Rerank (380 ms)"]
    B --> C["Router Call Small Tier (260 ms)"]
    C --> D["Main Prefill / TTFT (640 ms, 82% cached)"]
    D --> E["Decode 320 out + 180 reason tok (2,900 ms)"]
    E --> F["Output Scrub + Schema (300 ms)"]
```

## Call-graph token and cost accounting (per task)

| Call step | Model tier | Calls/task (incl. retries) | Uncached / Cached in | Out / Reasoning tok | Cost / task | p95 latency |
|---|---|---|---|---|---|---|
| Embedding + Rerank | Small encoder | 1.0 | 45 / 0 | 0 / 0 | \$0.0004 | 380 ms `[confirmed]`[^bench] |
| Intent router | Fast small tier | 1.0 | 220 / 600 | 35 / 0 | \$0.0003 | 260 ms `[confirmed]`[^bench] |
| Main synthesis (75% easy / 25% hard) | Routed small / frontier | 1.12 (12% retry) | 900 / 3,400 | 320 / 180 | \$0.0118 | 3,540 ms `[confirmed]`[^bench] |
| **Total AI inference / attempt** | — | **3.12** | **1,165 / 4,000** | **355 / 180** | **\$0.0125** | **4,600 ms (TTFT 1.40s)** |

## Provider quota and failover capacity (3x peak burst)

- **Volume:** 15,000 tasks/day (~10.4 tasks/min avg; **31.2 tasks/min peak**).
- **Peak load:** `98 RPM` and `178k TPM` (with retries) vs current tier quota `150 RPM` / `200k TPM` -> **11% TPM headroom (BELOW 30% target — request quota increase before launch)** `[inferred]`[^bench].
- **Failover:** On HTTP 429/5xx after 1 retry (<= 1.5s backoff), spill non-critical traffic to secondary region endpoint; quality delta must be verified in `ai-evaluation` `[unverified]`.

## Unit economics vs. manual baseline

| Volume tier | AI inference + infra / task | HITL review (15% @ \$2.80) | Blended AI cost / successful task | Manual baseline / task | Net savings / month |
|---|---|---|---|---|---|
| 1x Pilot (15k/mo) | \$0.016 | \$0.420 | **\$0.436** | \$2.80 `[confirmed]`[^wf] | \$35,460 `[inferred]` |
| 5x Launch (75k/mo) | \$0.015 | \$0.420 | **\$0.435** | \$2.80 | \$177,375 `[inferred]` |
| 20x Scale (300k/mo) | \$0.014 | \$0.420 | **\$0.434** | \$2.80 | \$709,800 `[inferred]` |

*Note: Human escalation rate (15%) dominates blended unit cost (96% of total) — reducing false escalations yields 25x more savings than shaving prompt tokens.*

## Gaps and unknowns

- Provider confirmation on whether cached prompt tokens count toward TPM quota `[unverified]` — Owner: `team:finops`.

## Related concepts

- [AI workflow design](./workflow-<name>.md)
- [Prompt engineering](./prompt-<name>.md)
- [AI evaluation](./evaluation-<workflow>.md)
````

## Common traps

- **Pricing only the single happy-path LLM call:** Ignoring RAG chunk tokens, rerankers, guardrail calls, tool loops, and failed retries routinely underestimates real inference spend by 3x–10x.
- **Forgetting hidden reasoning/thinking tokens:** Reasoning models often emit 1,000–4,000 internal tokens billed at expensive output rates while adding seconds to p95 latency; measure and cap them explicitly.
- **Optimizing token pennies while ignoring HITL escalation cost:** When 20% of cases route to a \$3.00 manual reviewer, cutting LLM cost from \$0.02 to \$0.01 barely moves total unit economics; focus on escalation precision.
- **Reporting p50 instead of TTFT and p95/p99:** Users abandon workflows on tail latency, not medians; always report streaming TTFT alongside blocking p95 end-to-end time.
- **Sizing provider quotas to daily averages:** Traffic clusters into morning and batch spikes; sizing to average RPM guarantees 429 throttling storms during peak business hours.
- **Breaking KV prompt caching with dynamic headers:** Placing timestamps, user IDs, or retrieved snippets ahead of static instructions silently forfeits 50–90% input cost and TTFT savings.
- **Assuming fallback models behave identically:** Failing over from Model A to Model B during a 429 outage without running `ai-evaluation` on Model B risks silent schema or safety regressions.
