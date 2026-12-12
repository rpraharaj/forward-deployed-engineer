---
name: agent-design
description: "Design a stateful AI agent's tool loop, memory, recovery, delegation and stopping conditions. Use when a workflow must coordinate multiple calls, survive interruptions or resume after uncertain results."
---

# Agent design

**Maturity:** Experimental. Verify decisions and outputs in the target engagement.

## When this applies / when it doesn’t

Use after task allocation. `ai-workflow-design` decides whether an agent is needed. `agent-action-safety` tests whether the executor actually enforces action boundaries.

## Prerequisites

Obtain the task and terminal outcomes, allowed tools and their effect semantics, approval rules, storage limits, operator and time or cost budget. Design only unless implementation is authorized.

Use `FDE_WORKSPACE` if set. An unavailable explicit path blocks fallback. Otherwise check only the project’s `.fde/` and exact sibling `../<repo-name>-fde/`. Ask if both exist. Verify the charter’s repository and location before use. If neither exists, agree a workspace or use core `fde-orient` when available. Preserve existing evidence. Cite permitted sources, label inferences and missing checks, and keep sensitive originals outside the artifact.

## Procedure

1. **Choose minimal orchestration.** Prefer a fixed sequence where every next step is known. Add a model decision only at a genuine branch. Delegate only with distinct responsibilities, a shared budget and a named coordinator.

2. **Define the state machine.** Include start, proposed action, waiting, executing, outcome unknown, complete, stopped and operator handoff as applicable. For each transition specify the guard, durable evidence and responsible component. Completion requires an observed result.

3. **Write tool contracts.** Distinguish reads from effects. Specify validated inputs, actor, target, scope, result schema, errors, expiry and authoritative status lookup. Bind approval to the exact proposed action and revision. Changed or expired proposals require fresh review.

4. **Plan crash recovery.** Persist intent and operation identity before submission. Correlate receipts with that identity. A timeout after dispatch is ambiguous. Reconcile through authoritative status before retry. Reuse the same operation key only when the service guarantees safe repetition. Otherwise stop for reconciliation.

5. **Bound autonomy.** Define limits on steps, repeated states, elapsed time and spend. Scope memory to the task and retention rules. Test interrupted checkpoints, partial effects, expired approvals, malformed results and budget exhaustion with simulated tools.

**Stop** when every state can terminate or hand off, every effect has an owner and every uncertain outcome has a safe recovery path. Record absent guarantees explicitly.

## Worked example

Synthetic case — A booking request loses its response. A restarted worker reads the stored request ID, checks the reservation ledger and reports the existing booking if found. An inconclusive lookup opens a reconciliation task.

## Output template

Write `<workspace>/ai/agent-<name>.md`.

```markdown
# Agent design — <scope>
**Engagement:** <project>
**Author:** <role>
**Date:** <YYYY-MM-DD>
**Status:** <draft or observed state>
**Source revision:** <revision or no repository yet>
**Confidence:** <confirmed evidence, inferences and limits>

**Goal and terminal proof:** <task, completion evidence, coordinator>
| State | Guard and authority | Tool or transition | Durable state and receipt | Failure or exit |
|---|---|---|---|---|
| | | | | |

**Memory and limits:** <scope, retention, budgets and handoff payload>
**Replays:** <interruption point, expected effect count, observed result or pending check>
```

## Common traps

A successful tool call may only acknowledge acceptance. A fresh operation key on every retry defeats duplicate prevention.
