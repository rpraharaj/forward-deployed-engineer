---
name: prompt-engineering
description: "Author, version and refine a production prompt for a defined task. Use when instructions, demonstrations or output constraints need controlled changes against representative examples."
---

# Prompt engineering

**Maturity:** Experimental. Verify decisions and outputs in the target engagement.

## When this applies / when it doesn’t

Use after the desired behavior is defined. For system-wide acceptance use `ai-evaluation`. For an unexplained failure first isolate the failing stage with `ai-failure-analysis`.

## Prerequisites

Collect the active prompt or its approved reference, expected output contract, known failure cases, available runner and change budget. Keep protected instructions and raw examples in approved storage.

Use `FDE_WORKSPACE` if set. An unavailable explicit path blocks fallback. Otherwise check only the project’s `.fde/` and exact sibling `../<repo-name>-fde/`. Ask if both exist. Verify the charter’s repository and location before use. If neither exists, agree a workspace or use core `fde-orient` when available. Preserve existing evidence. Cite permitted sources, label inferences and missing checks, and keep sensitive originals outside the artifact.

## Procedure

1. **Freeze the comparison.** Record baseline ID, model settings, retrieval and tool versions, template rendering and grader. Separate development examples from untouched acceptance cases. Reclassify any case inspected during tuning as development material.

2. **Specify correctness.** Define required fields and types, allowed sources, missing information behavior, invalid inputs and what to do with contradictory examples. Pick objective checks where possible. Specify which mistakes disqualify a variant.

3. **Write an actual candidate.** Supply reusable prompt text or a permitted patch with a version and rationale. Separate instructions from supplied content, declare task boundaries and substitutions, and show a difficult example if it clarifies the decision. Examine a rendered example including empty variables.

4. **Compare one change at a time.** Run the same development cases within the authorized budget. Check individual regressions, variability, invalid outputs, latency and cost. Distinguish a better parser from better model behavior. With no runner, give expected outputs and label comparison pending.

5. **Choose or defer.** Use a fresh held-out set for acceptance after freezing the candidate. Specify the prior version and conditions for restoring it. Avoid promoting a prompt on revised examples alone.

**Stop** when the candidate, reproducible comparison and decision are recorded, or the change budget is exhausted. Stop tuning when you need fresh acceptance evidence.

## Worked example

Synthetic case — For extracting a meeting location, “we might meet in Lisbon” is tentative. A candidate can specify “Return the confirmed venue verbatim, otherwise return null.” Pair it with a confirmed venue and a cancellation.

## Output template

Write `<workspace>/ai/prompt-<name>.md`.

```markdown
# Prompt engineering — <scope>
**Engagement:** <project>
**Author:** <role>
**Date:** <YYYY-MM-DD>
**Status:** <draft or observed state>
**Source revision:** <revision or no repository yet>
**Confidence:** <confirmed evidence, inferences and limits>

**Contract:** <inputs, output, missing-data rule, disqualifiers>
**Baseline and fixed settings:** <IDs and configuration>
**Candidate:** <version, exact permitted text or patch reference, example rendering>
| Case and split | Expected | Baseline | Candidate | Regression or limit |
|---|---|---|---|---|
| | | | | |

**Decision:** <retain, advance to independent evaluation, or defer, rollback ID>
```

## Common traps

Repeatedly reviewing a held-out set turns it into development data. A schema-valid answer can still invent a fact.
