---
name: agent-design
description: "Design a stateful AI agent's orchestration ladder, tool surface, memory isolation, durable crash recovery, and trajectory observability. Use when a workflow needs multi-step tool loops, resumable checkpoints, bounded delegation, or context compaction. Not for deciding whether AI fits (ai-workflow-design), executor-side policy enforcement (agent-action-safety), or cost/latency sizing (ai-economics-and-latency)."
---

# Agent design

Keep the control loop as simple as the task allows, and make every state resumable and observable.

**Maturity:** Experimental — verify architecture and replay behavior in the target engagement.

## Why this exists

Unbounded agent loops turn simple bugs into runaway token bills, half-applied side effects, and cross-tenant memory leaks. Teams frequently reach for multi-agent swarms when a single structured call or fixed pipeline would be faster, cheaper, and easier to debug — or ship a ReAct loop with 40 overlapping tools and no write-ahead state, leaving operators blind when a worker crashes mid-action. This skill forces explicit orchestration choices, clean tool surfaces, isolated memory, durable checkpoints, and OpenTelemetry trajectory visibility before code hardens.

## When this applies / when it doesn't

Use after `ai-workflow-design` confirms that a model must choose among branches or coordinate multiple tool calls over state. Use when designing tool schemas, context compaction, checkpoint/resume recovery, or multi-step delegation.

Not for deciding whether a process needs AI at all (use `ai-workflow-design`), defining or adversarially testing executor-side permissions, approvals, and kill switches (use `agent-action-safety`), sizing token budgets and p95 latency waterfalls (use `ai-economics-and-latency`), or authoring task prompts (use `prompt-engineering`).

## Prerequisites

- Workflow allocation (`ai/workflow-<name>.md` if present), terminal success proof, allowed tools and effect semantics, approval rules, retention/tenancy limits, and cost/latency budgets.
- Optional detail guide: `references/orchestration-and-recovery-patterns.md` (orchestration ladder, multi-agent anti-patterns, compaction, crash recovery, and OpenTelemetry spans).

**Standalone workspace, OKF v0.3, evidence, and authority rules:**
1. **Workspace:** Use `FDE_WORKSPACE` if set (stop if unavailable; never fall back). Otherwise check only repo root `.fde/` and exact sibling `../<repo-name>-fde/` (ask if both exist; verify charter `Repository` and `Location`). If neither exists, use core `fde-orient` when installed or agree a workspace with a minimal charter.
2. **OKF v0.3 output:** Start the artifact with valid YAML 1.2 frontmatter (`type: AI Engineering Record`, `title`, `description`, `tags`, `status` — set `status: deprecated` and `superseded_by` when replacing an older record — `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`). Preserve prior evidence, unknown `x-*` keys, and unrelated sections on update.
3. **Evidence tags:** Label non-trivial claims inline with `[confirmed]`, `[inferred]`, or `[unverified]` plus `[^src]` footnotes mapped to `sources[]`.
4. **Privacy:** Use team roles (`team:<role>`) and approved reviewer IDs (`human:<approved-id>`) only. Never include secrets, customer PII, raw sensitive traces, or candid remarks about colleagues; use synthetic examples or sanitized references.
5. **Authorization:** Produce a design draft by default. Obtain explicit user authorization and budget limits before running live tools, paid model trials, or production changes.
6. **Optional packs:** Core skills (`fde-orient`, `solution-design`, `observability-gap`) are optional; if unavailable, record the handoff gap in `## Gaps and unknowns`.

## Procedure

### 1. Climb the Orchestration Pattern Ladder conservatively

Start at the lowest level that satisfies the workflow and justify every step upward with a concrete failure mode of the simpler tier (see `references/orchestration-and-recovery-patterns.md`):

| Level | Pattern | Use when | Avoid when |
|---|---|---|---|
| L1 | Single LLM call + strict schema | Extraction, classification, or drafting with all context upfront | Branching depends on tool results |
| L2 | Deterministic workflow chain | Fixed sequence of code + bounded LLM steps | Next tool cannot be known in advance |
| L3 | Classifier / Router | Discrete intents map to specialized deterministic or L1/L2 handlers | Tasks require iterative discovery |
| L4 | Bounded ReAct / tool loop | Dynamic multi-step lookup/action where prior outputs select the next tool | Deterministic path works or steps are unbounded |
| L5 | Multi-agent coordinator | Strictly separable domains with distinct tool scopes, independent context budgets, and a single coordinator | One agent with clean tools suffices (avoid chatty swarms and telephone-game handoffs) |

### 2. Design the tool surface for reliable self-correction

Separate read-only lookups from state-mutating actions. Keep the active tool count per step within a strict ceiling (**typically <= 8–15 tools**; use router-scoped tool subsets rather than dumping an entire API surface).

- **Granularity:** Expose domain-level operations (for example `lookup_order_status(order_id)`) rather than raw generic SQL or 1:1 REST wrappers that force the model to chain five brittle calls.
- **Self-correction errors:** Return structured, actionable errors (`code`, `message`, `retryable`, `expected_format`) so the model fixes invalid arguments instead of looping blindly on HTTP 400 blobs.
- **Boundary delegation:** Document each tool's contract, timeout, and authoritative status-lookup endpoint here; delegate executor-side authorization, approval binding, circuit breakers, and adversarial testing to `agent-action-safety`.

### 3. Define the durable state machine and crash recovery

Model explicit states (`init`, `planning`, `awaiting_approval`, `executing`, `outcome_unknown`, `completed`, `stopped`, `operator_handoff`). Completion requires an observed receipt or authoritative verification, never the model's self-report.

- **Write-ahead intent:** Persist the proposed action, target revision, and stable deterministic `operation_id` *before* invoking a mutating tool.
- **Ambiguous timeout recovery:** A timeout after dispatch transitions to `outcome_unknown`. On worker restart or resume, query the authoritative status endpoint using `operation_id` before deciding to retry or escalate. Reuse the same `operation_id` only when the downstream service proves idempotency; otherwise halt into `operator_handoff` for reconciliation.

### 4. Isolate memory and compact context

Separate **working context** (current turn messages), **durable task state** (structured checkpoint JSON), and **long-term memory** (cross-session facts).

- **Multi-tenant isolation:** Namespace every memory store, vector index, cache key, and scratchpad by `(tenant_id, principal_scope, task_id)`. Never retrieve cross-tenant episodic memory or share mutable scratchpads across users.
- **Context compaction:** Define deterministic compaction triggers (for example when working context reaches 60–70% of the effective budget): drop stale raw tool payloads into typed artifact references, retain pinned invariants (goal, approvals, verified facts, open errors), and bound history window size so latency and distraction do not degrade reasoning.

### 5. Instrument trajectory observability and replay tests

Emit OpenTelemetry traces with a shared `trace_id` across the root agent run and child spans for each `plan`, `llm.call`, `tool.call`, `compaction`, `checkpoint.write`, and `handoff` step (capturing model ID, prompt version, token counts, latency, tool name, outcome status, and redacted argument hashes — never raw secrets or PII).

Define autonomy ceilings (max steps, repeated identical tool-call detector, wall-clock timeout, token/spend cap, and structured handoff payload for `human-in-the-loop`). Rehearse crash-mid-tool, ambiguous timeout, malformed tool output, compaction boundary, and budget-exhaustion replays against simulated tools.

**Stop** when orchestration level, tool surface, durable state transitions, memory isolation, compaction rule, telemetry spans, and simulated replay checks are documented (or missing tool contracts/idempotency guarantees are recorded as explicit blockers).

## Output template

Write `<workspace>/ai/agent-<name>.md`:

````markdown
---
type: AI Engineering Record
title: Agent design — <scope>
description: Orchestration architecture, tool surface, memory isolation, crash recovery, and trajectory telemetry for <scope>.
tags: [ai, agent-design, <workflow>]
status: draft # draft | reviewed | stable | live | deprecated
# superseded_by: ./agent-<name>-v2.md
generated:
  by: fde-skills/agent-design
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: wf
    resource: ./workflow-<name>.md
    title: Workflow allocation
  - id: tools
    resource: src/tools/manifest.py
    title: Tool contract definitions
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA> # or "no repository yet"
x-fde-confidence: "<confirmed tool contracts vs inferred idempotency vs unverified timeouts>"
x-fde-owner: "team:<owner-role>"
x-fde-skill: agent-design
---

# Agent design — <scope>

## Executive Verdict

<2-4 sentences: selected orchestration level (L1-L5), primary crash-recovery invariant, active tool count, and any unverified downstream idempotency or telemetry blockers.>

## Orchestration choice and state machine

**Selected level:** L4 Bounded ReAct loop (`max_steps: 8`, `wall_clock: 45s`) — L2 chain rejected because carrier exception lookups branch dynamically `[confirmed]`[^wf].

```mermaid
stateDiagram-v2
    [*] --> Planning
    Planning --> Executing: read_tool_or_approved_write
    Planning --> AwaitingApproval: mutating_tool_requires_gate
    AwaitingApproval --> Executing: bound_approval_valid
    AwaitingApproval --> Stopped: rejected_or_expired
    Executing --> Planning: observed_receipt
    Executing --> OutcomeUnknown: timeout_after_dispatch
    OutcomeUnknown --> Completed: status_lookup_confirmed
    OutcomeUnknown --> OperatorHandoff: status_inconclusive
    Planning --> Completed: terminal_proof_verified
    Planning --> OperatorHandoff: budget_or_loop_limit
```

| State | Entry guard & owner | Allowed action / transition | Durable checkpoint & receipt | Failure / exit path |
|---|---|---|---|---|
| `Executing` | Validated args; write-ahead `op_id` persisted `[confirmed]`[^tools] | Invoke `create_credit_memo(op_id)` | Persist `op_id`, payload hash, timestamp pre-call | Timeout -> `OutcomeUnknown`; 4xx -> `Planning` |
| `OutcomeUnknown` | Dispatch elapsed > 10s with no receipt | Query `get_credit_memo_by_op_id(op_id)` | Store lookup response + reconciliation verdict | Found -> `Completed`; missing/ambiguous -> `OperatorHandoff` |

## Tool surface and memory isolation

| Tool | Kind | Schema / error self-correction | Authoritative status lookup | Safety boundary |
|---|---|---|---|---|
| `lookup_shipment` | Read | Typed `shipment_id`; returns `NOT_FOUND` + valid prefix hint | N/A (read-only) | Scoped to caller `tenant_id` `[confirmed]`[^tools] |
| `create_credit_memo` | Write | Strict JSON schema; rejects currency mismatch with allowed list | `get_credit_memo_by_op_id` `[unverified]` | Enforced in `./action-safety-<workflow>.md` |

- **Tool ceiling:** 6 tools bound at runtime (well below 15-tool ceiling).
- **Memory & compaction:** Keyed by `(tenant_id, principal_id, task_id)`; raw tool payloads > 2 KB stored as checkpoint artifacts with 200-token summaries; working context compacted at 65% window budget while pinning goal, verified receipts, and errors.
- **Trajectory observability:** OpenTelemetry `trace_id` propagated across `agent.run`, `llm.call`, `tool.call`, and `checkpoint.write` spans with redacted arg hashes and token/latency attributes.

## Replay verification (synthetic)

| Scenario | Injection point | Expected effect count | Observed / planned result | Evidence |
|---|---|---|---|---|
| Crash after write dispatch | Worker killed before response parsed | 1 (via `get_credit_memo_by_op_id` reconcile) | Pending simulated harness `[unverified]` | `tests/agent/test_replay.py` |
| Repeated identical tool error | 3x invalid `shipment_id` | 0 writes; escalate on 3rd repeat | Halted to `OperatorHandoff` `[confirmed]`[^tools] | Synthetic fixture `S-04` |

## Gaps and unknowns

- Confirm whether `create_credit_memo` enforces idempotency on `op_id` for 24h `[unverified]` — Owner: `team:billing-platform`.

## Related concepts

- [Workflow design](./workflow-<name>.md)
- [Agent action safety](./action-safety-<workflow>.md)
- [AI economics and latency](./economics-<workflow>.md)
````

## Common traps

- **Defaulting to multi-agent swarms:** Splitting one cohesive workflow across five agents multiplies latency, token spend, and context loss without adding reliability; earn every step up the ladder.
- **Tool sprawl:** Exposing 30+ raw REST endpoints degrades tool selection accuracy and inflates prompt tokens; curate <= 8–15 cohesive domain tools per active router branch.
- **Generating a fresh operation ID on retry:** Creating a new UUID on every retry defeats downstream idempotency and turns transient timeouts into duplicate charges or tickets.
- **Treating model narration as completion:** An LLM saying "Done, I issued the refund" is not proof; completion requires an executor-observed receipt or authoritative status lookup.
- **Unscoped cross-tenant memory:** Persisting user facts or episodic summaries without `(tenant_id, principal_scope)` isolation silently leaks data across accounts.
- **Unbounded context accumulation:** Appending full JSON tool responses across turns pushes instructions out of attention, spikes TTFT, and hits context limits mid-recovery; compact deterministically.
- **Skipping trajectory trace IDs:** Logging plain text printouts instead of structured OpenTelemetry spans makes stochastic loops and crash points impossible to correlate in `ai-failure-analysis`.
