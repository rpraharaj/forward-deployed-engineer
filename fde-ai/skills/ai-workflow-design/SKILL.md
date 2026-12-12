---
name: ai-workflow-design
description: "Decide which steps in a chosen business process should use rules, a model or human judgment. Use when a team asks what to automate, where AI adds value or when the workflow should abstain."
---

# AI workflow design

**Maturity:** Experimental. Verify decisions and outputs in the target engagement.

## When this applies / when it doesn’t

Start with a selected task. If problems are still competing, use core `use-case-selection`. For a running system’s measured quality use `ai-evaluation`. Tool orchestration belongs to `agent-design`.

## Prerequisites

Obtain the current task, examples of exceptions, decision authority, data-use limits and a measurable outcome. If the path is unknown, use a representative case and mark the path provisional until the owner confirms it. Missing permissions block live trials. Missing baseline numbers leave benefits unmeasured.

Use `FDE_WORKSPACE` if set. An unavailable explicit path blocks fallback. Otherwise check only the project’s `.fde/` and exact sibling `../<repo-name>-fde/`. Ask if both exist. Verify the charter’s repository and location before use. If neither exists, agree a workspace or use core `fde-orient` when available. Preserve existing evidence. Cite permitted sources, label inferences and missing checks, and keep sensitive originals outside the artifact.

## Procedure

1. **Map decisions, not screens.** Trace one ordinary case and one failure from intake to a verifiable end state. Split reading, interpreting, checking and acting. Record what information exists at each decision and who owns it.

2. **Build a baseline without AI.** Identify what reliable lookups, validation, rules or the existing manual process already achieve. Compare error consequences, effort and turnaround. Keep a no-model option where added judgment buys little.

3. **Allocate each step.** Use deterministic operations for exact calculations and policy checks. Give the model only bounded interpretation or generation with a testable output. Keep final authority with the designated role. Distinguish proposing a value from changing a record.

4. **Design the exception path.** Define when missing evidence, ambiguity, invalid output, timeout or a disputed decision sends work back to a named queue. Specify who resumes, what context survives and how to avoid duplicate work. Do not invent confidence thresholds.

5. **Select a small trial.** State how to compare completed tasks against the baseline on equivalent cases, including manual corrections, latency and cost. Identify veto conditions, who sets thresholds and the evidence needed before expanding.

**Stop** when each decision has an owner, a fallback and a test, or the missing decision authority or data is explicitly blocking the design.

## Worked example

Synthetic case — A dispatch desk receives free-text addresses and a fixed list of serviced zones. A model suggests address components. A lookup determines coverage. A missing unit number goes back to the dispatcher. Count correctly routed deliveries including rework.

## Output template

Write `<workspace>/ai/workflow-<name>.md`.

```markdown
# AI workflow design — <scope>
**Engagement:** <project>
**Author:** <role>
**Date:** <YYYY-MM-DD>
**Status:** <draft or observed state>
**Source revision:** <revision or no repository yet>
**Confidence:** <confirmed evidence, inferences and limits>

**Goal and baseline:** <population, present performance, source>
| Step and available facts | Method and rationale | Output check | Authority | Fallback and owner |
|---|---|---|---|---|
| | | | | |

**Trial:** <comparison, measures, mandatory failures, decision owner>
**Recommendation:** <proceed, stay manual, or investigate, with missing evidence>
```

## Common traps

Model confidence alone cannot show the input was complete. A fast suggestion can lengthen the overall process when reviewers must reconstruct its evidence.
