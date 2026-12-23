# Orchestration, Context Compaction, and Recovery Patterns

Reference guide for `agent-design`. Use these concrete patterns when justifying orchestration complexity, designing tool surfaces, isolating memory, recovering from mid-flight crashes, and instrumenting trajectories.

## 1. Orchestration Pattern Ladder and Multi-Agent Anti-Patterns

Move up one rung only when an evaluation or concrete workflow trace proves the lower rung cannot succeed.

| Rung | Architecture | Control flow | Typical latency / cost profile | Exit criteria to move higher |
|---|---|---|---|---|
| L1 | Single-call + strict schema | Code -> LLM -> schema validator | 1 call, predictable cost/TTFT | Task requires multi-step lookup or branching logic |
| L2 | Deterministic chain | Code orchestrates fixed sequence of code + L1 calls | Fixed N calls, easy to cache & test | Branching path cannot be enumerated statically |
| L3 | Classifier / Router | Lightweight router selects 1 of K specialized L1/L2 flows | 1 small call + specialized handler | Single intent still requires iterative tool discovery |
| L4 | Bounded ReAct / tool loop | Model chooses next tool until terminal state or ceiling | Variable (cap at 5–12 steps) | Distinct sub-tasks need isolated permissions or incompatible tool sets |
| L5 | Coordinator + specialist subagents | Deterministic coordinator delegates bounded tasks with explicit budgets | High variance; requires strict span propagation | Never go higher without an explicit coordinator |

### Multi-Agent Anti-Patterns to Reject

- **Chatty peer loops:** Two agents passing unconstrained prose back and forth without a deterministic turn cap or schema contract burn tokens and drift from the user goal.
- **Telephone-game context loss:** Summarizing raw user evidence through three chained agents silently drops edge-case constraints (dates, exclusions, IDs). Pass structured artifact references instead of re-summarized prose.
- **Shadow delegation:** A subagent invoking tools under the parent's broad credentials breaks least-privilege auditing. Each delegated subagent must carry an explicit subset of tools and a carved-out slice of the parent's step/spend budget.
- **Roleplay without tool separation:** Splitting "Researcher", "Writer", and "Reviewer" agents that all share the same model, prompt context, and tools usually adds latency without improving quality over a single well-structured prompt + deterministic verifier.

## 2. Tool-Surface Design Checklist

- **Active tool ceiling:** Keep <= 8–15 tools visible to the model in any single call. If the domain has 40 tools, route by intent first (L3) and expose only the relevant 5–8 tools to the active loop.
- **Actionable self-correction errors:** Never return raw stack traces or opaque `"400 Bad Request"`. Return structured JSON:
  ```json
  {
    "status": "error",
    "code": "INVALID_DATE_RANGE",
    "retryable": true,
    "message": "end_date (2026-03-01) precedes start_date (2026-03-10).",
    "hint": "Swap dates or confirm with the caller."
  }
  ```
- **Bounded response payloads:** Truncate or paginate large tool responses deterministically (for example return top 20 rows + `total_count` + `next_cursor` + `artifact_id`) so one search call cannot blow out the context window.
- **Explicit read/write separation:** Mark every tool `mutates_state: true|false`, `idempotency_mechanism`, and `status_lookup_tool`. Pair every mutating tool with an executor-side policy check documented in `agent-action-safety`.

## 3. Memory Isolation and Context Compaction

### Three Distinct Memory Tiers

| Tier | Scope | Storage | Isolation key | Retention |
|---|---|---|---|---|
| Working context | Single active turn / loop | In-memory / prompt messages | Request-local | Ephemeral |
| Durable task checkpoint | Single resumable task | Transactional DB / state store | `(tenant_id, task_id)` | Task TTL + audit window |
| Long-term / episodic memory | Cross-task preferences or facts | Tenant-partitioned store | `(tenant_id, principal_id)` | Policy-governed TTL + delete API |

Never write untrusted retrieved documents into long-term memory automatically (prevents persistent memory poisoning across future sessions).

### Deterministic Compaction Pattern

1. **Trigger threshold:** Compact when working context exceeds 60–70% of the model's effective reasoning window (not the advertised max context length, where recall degrades).
2. **Pinned invariants block:** Always preserve verbatim: (a) system policy, (b) original task contract, (c) approved parameter hashes, (d) confirmed tool receipts/IDs, and (e) unresolved error codes.
3. **Artifact pointer replacement:** Replace old raw tool outputs (> 1–2 KB) with `{artifact_id, summary, key_fields}` while keeping the full payload retrievable if needed.
4. **Loop-stall detector:** Hash `(tool_name, canonical_args)` across steps. Two identical failing calls trigger an explicit diagnostic hint or transition to `operator_handoff`.

## 4. Durable Checkpointing and Crash-Recovery Playbook

```text
1. Model proposes mutating tool call -> Executor validates schema & policy.
2. Executor allocates deterministic operation_id = hash(task_id, step_seq, canonical_args).
3. Executor commits checkpoint: {state: "EXECUTING", operation_id, args_hash, dispatched_at}.
4. Executor calls downstream API with Idempotency-Key: operation_id.
5a. Receipt returned -> Commit checkpoint {state: "PLANNING", receipt_id} -> continue.
5b. Timeout / worker crash -> On resume, checkpoint shows state == "EXECUTING":
    - Call authoritative status_lookup(operation_id).
    - If FOUND -> record receipt, advance state (0 duplicate writes).
    - If NOT_FOUND and downstream proves key reservation / safe retry -> retry with SAME operation_id (bounded).
    - If INCONCLUSIVE or no idempotency proof -> transition to OPERATOR_HANDOFF with full evidence packet.
```

## 5. Trajectory Observability (OpenTelemetry GenAI Spans)

Instrument every run with one root trace and structured child spans so `ai-failure-analysis` and `ai-economics-and-latency` can slice failures without scraping unstructured logs:

- **Root span (`agent.run`):** `trace_id`, `engagement.workflow`, `agent.version`, `tenant.id_hash`, `terminal.state`, `total.steps`, `total.tokens_in`, `total.tokens_out`, `total.cost_usd`, `duration_ms`.
- **LLM child span (`gen_ai.client.chat`):** `gen_ai.system`, `gen_ai.request.model`, `prompt.version`, `cache.read_tokens`, `ttft_ms`, `finish_reason`, `schema.valid`.
- **Tool child span (`agent.tool.call`):** `tool.name`, `tool.mutates_state`, `operation.id`, `args.sha256`, `outcome` (`ok|retryable_error|policy_denied|timeout`), `latency_ms`.
- **State child span (`agent.checkpoint` / `agent.compaction`):** `state.from`, `state.to`, `tokens.before`, `tokens.after`.

Log SHA-256 hashes or redacted structural previews of arguments and outputs in telemetry; keep raw customer payloads only in access-controlled trace storage with retention limits.
