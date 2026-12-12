---
name: ai-failure-analysis
description: "Diagnose an incorrect AI answer or action using a case-level trace. Use to isolate the earliest discrepancy across input, retrieval, context assembly, reasoning, tool use and grading, then design a regression."
---

# AI failure analysis

**Maturity:** Experimental. Verify decisions and outputs in the target engagement.

## When this applies / when it doesn’t

An active customer-impacting outage goes to core `incident-triage` first. Use `ai-evaluation` to assess an entire version and `prompt-engineering` once instructions are implicated.

## Prerequisites

Obtain an approved case reference, expected outcome and source of truth at the time, observed output or effect, available stage traces and component versions. Keep raw sensitive traces at their approved location.

Use `FDE_WORKSPACE` if set. An unavailable explicit path blocks fallback. Otherwise check only the project’s `.fde/` and exact sibling `../<repo-name>-fde/`. Ask if both exist. Verify the charter’s repository and location before use. If neither exists, agree a workspace or use core `fde-orient` when available. Preserve existing evidence. Cite permitted sources, label inferences and missing checks, and keep sensitive originals outside the artifact.

## Procedure

1. **Confirm the failure.** Reconstruct the expected result independently of the grader. Separate a wrong answer, a wrong real-world effect, an incorrect grader and an outdated expectation. Record scope and immediate containment needs.

2. **Trace transformations.** Compare input, source eligibility and version, retrieved candidates, reranked selection, rendered model context, generated response, parsed tool arguments, actual receipt and displayed result where applicable. Record missing observations. Identify the earliest evidenced divergence.

3. **Rank hypotheses.** Give each a prediction and a disconfirming observation. Avoid assigning a root cause to an unobserved stage. A wrong final answer alone cannot tell you whether the right evidence reached the model.

4. **Replay safely.** Freeze versions and vary one factor against the failing case and a known good control. Substitute synthetic records and simulated effects. Never reissue the original external action. Record trial count and variability, or give an unrun test plan.

5. **Prevent recurrence.** Specify assertions at the failing boundary and at task completion. Assign corrective work to the component owner, preserve an independent acceptance set and name the evidence required to close the issue.

**Stop** when a minimal regression and a supported cause or a discriminating next observation are recorded. Escalate unresolved impact instead of continuing speculative retries.

## Worked example

Synthetic case — The response cites branch B, yet the rendered input contains branch A and a later formatter overwrites the selected branch. Compare raw and displayed output on one synthetic example before editing the prompt.

## Output template

Write `<workspace>/ai/failure-<name>.md`.

```markdown
# AI failure analysis — <scope>
**Engagement:** <project>
**Author:** <role>
**Date:** <YYYY-MM-DD>
**Status:** <draft or observed state>
**Source revision:** <revision or no repository yet>
**Confidence:** <confirmed evidence, inferences and limits>

**Case:** <ID, versions, expected and observed result, impact>
| Stage | Expected | Observed and source | First divergence or missing trace |
|---|---|---|---|
| | | | |

**Hypotheses and replay:** <prediction, single change, control, result, remaining uncertainty>
**Regression and owner:** <stage check, task result, corrective action, closure criterion>
```

## Common traps

Search rank does not establish what the model saw. A successful rerun cannot erase an intermittent failure or prove the original cause.
