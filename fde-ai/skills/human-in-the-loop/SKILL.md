---
name: human-in-the-loop
description: "Design human review queues and exception handling for automated decisions. Use to size reviewer capacity, route uncertain cases, define escalation, expire approvals or support corrections and appeals."
---

# Human review

**Maturity:** Experimental. Verify decisions and outputs in the target engagement.

## When this applies / when it doesn’t

Use for an ongoing operational decision queue. Formal release approvals belong to core `change-control-navigation`. Executor enforcement belongs to `agent-action-safety`.

## Prerequisites

Identify eligible cases, accountable reviewer roles, arrival rate and peaks, handling time by class, response deadline, fallback and decision policy. Distinguish time waiting for review from the lifetime of an issued approval. Confirm the start event, expiry and renewal rule for each clock. An unknown clock permits a provisional queue design but blocks relying on the decision for execution.

Use `FDE_WORKSPACE` if set. An unavailable explicit path blocks fallback. Otherwise check only the project’s `.fde/` and exact sibling `../<repo-name>-fde/`. Ask if both exist. Verify the charter’s repository and location before use. If neither exists, agree a workspace or use core `fde-orient` when available. Preserve existing evidence. Cite permitted sources, label inferences and missing checks, and keep sensitive originals outside the artifact.

## Procedure

1. **Define review triggers.** Distinguish required review from quality sampling. Map severity, amount or uncertainty to the authorized role. Specify whether further work must wait, and how users can challenge a result.

2. **Build the review packet.** Include decision ID, snapshot version, source evidence, uncertainty, alternatives, consequences and editable fields. When anchoring is a concern, collect an independent judgment before revealing the suggestion.

3. **Size by qualified pool.** Estimate completions per hour as available reviewer minutes per hour divided by minutes per case. Compare peak demand and backlog by role. Deduct breaks and other duties when known. A shared supervisor cannot be counted as full-time in two queues.

4. **Define transitions.** Record assignment, reassignment, accept, amend, reject, return for evidence, expiry and escalation. Bind the decision to the reviewed version. Reopen changed cases. A timeout holds or returns the task to an approved fallback. It never supplies consent.

5. **Test operation.** Walk through a burst, an absent reviewer, conflicting decisions and an appeal. Track age of oldest case, deadline breaches, overrides and audited error rates. Define the queue owner and trigger for reducing intake.

**Stop** when a case can be routed, decided, corrected and audited, or a staffing or authority gap has been escalated with an interim holding path.

## Worked example

Synthetic case — One reviewer with 45 available minutes handles at most nine five-minute cases per hour. At twelve arrivals per hour the queue grows by at least three. Reassign trained capacity or narrow intake before expanding.

## Output template

Write `<workspace>/ai/review-<name>.md`.

```markdown
# Human review — <scope>
**Engagement:** <project>
**Author:** <role>
**Date:** <YYYY-MM-DD>
**Status:** <draft or observed state>
**Source revision:** <revision or no repository yet>
**Confidence:** <confirmed evidence, inferences and limits>

**Review packet:** <case version, evidence, choices, consequences>
| Case class | Required role | Arrival and capacity | Deadline | Escalation and fallback |
|---|---|---|---|---|
| | | | | |

**Lifecycle:** <decision record, expiry, change invalidation, appeal>
**Operating checks:** <burst result, limits, monitoring, owner and next review>
```

## Common traps

Aggregate capacity hides specialist bottlenecks. Low override rates can reflect rushed reviews. Expiry should leave an auditable pending state.
