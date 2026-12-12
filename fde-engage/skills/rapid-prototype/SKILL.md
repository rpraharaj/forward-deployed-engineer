---
name: rapid-prototype
description: "Build and run a small timeboxed customer-workflow prototype with synthetic inputs. Use when a working thin slice is needed to answer a specific uncertainty before production investment."
---

# Rapid prototype

**Maturity:** Experimental. Verify decisions and outputs in the target engagement.

## When this applies / when it doesn’t

Use core `feasibility-probe` for an assessment without implementation, `customer-demo` to present an existing build, and core `safe-change` for an agreed change to production code.

## Prerequisites

Identify the user task, riskiest assumption, observable decision criterion, time limit and permitted local build area. Use existing tools. If execution or writes are unavailable, supply a self-contained runnable example and label it unrun.

Use `FDE_WORKSPACE` if set. An unavailable explicit path blocks fallback. Otherwise check only the project’s `.fde/` and exact sibling `../<repo-name>-fde/`. Ask if both exist. Verify the charter’s repository and location before use. If neither exists, agree a workspace or use core `fde-orient` when available. Preserve existing evidence. Cite permitted sources, label inferences and missing checks, and keep sensitive originals outside the artifact.

## Procedure

1. **Set the experiment.** Agree what observation would support, reject or leave the idea unresolved. Identify which boundary must be real to answer the question. A simulated dependency cannot establish its own latency, permissions or behavior.

2. **Isolate the work.** Use a disposable project or agreed prototype folder, synthetic data and local fakes for external effects. Label the fake interfaces. Do not alter application paths, install dependencies or contact customer systems outside the agreed scope.

3. **Implement one complete slice.** Deliver an executable entry point, small fixture and observable output. Follow a user action through the disputed decision and visible result. Include an exception or counterexample that would expose the simplest wrong implementation.

4. **Run and reset.** Record the exact command, working directory, result and differences from expectation. Repeat with clean state and check for unintended persistence. If a result fails, keep the failing input and explain the implication.

5. **Make the decision.** State whether to discard, revise or pursue the idea. Name the next unknown and owner. Leave reproducible run and cleanup instructions. Send production planning to `prototype-to-production` if justified.

**Stop** at the agreed time limit or when the question is answered. Save partial work and blockers. Do not silently expand into product implementation.

## Worked example

Synthetic case — To test a dispatch cutoff, accept a synthetic timestamp at 16:59 and another at 17:00. Show the routing result for each. A fake delivery screen proves only the cutoff logic.

## Output template

Write `<workspace>/engage/prototype-<name>.md`.

```markdown
# Rapid prototype — <scope>
**Engagement:** <project>
**Author:** <role>
**Date:** <YYYY-MM-DD>
**Status:** <draft or observed state>
**Source revision:** <revision or no repository yet>
**Confidence:** <confirmed evidence, inferences and limits>

**Hypothesis and budget:** <assumption, pass condition, time used or unknown>
**Runnable slice:** <relative files, requirements, command, reset and cleanup>
| Input | Expected result | Observed result | Real and simulated boundaries |
|---|---|---|---|
| | | | |

**Decision:** <discard, revise, pursue or blocked, evidence limits, next owner>
```

## Common traps

A polished static screen cannot answer an execution question. Keep prototype code separate from production paths and avoid treating a scripted run as user validation.
