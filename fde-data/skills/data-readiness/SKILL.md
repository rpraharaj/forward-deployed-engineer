---
name: data-readiness
description: "Assess whether available data is fit and permitted for a specific use case. Use before a pilot, prediction or automation depends on coverage, freshness, labels, access or representative examples."
---

# Data readiness

**Maturity:** Experimental. Verify decisions and outputs in the target engagement.

## When this applies / when it doesn’t

Use for one selected task. Undocumented schemas belong to `data-archaeology`. Defining shared business concepts belongs to `semantic-modeling`. Comparing competing opportunities belongs to core `use-case-selection`.

## Prerequisites

Obtain the intended decision, when it occurs, required population, minimum acceptable quality, source owners, approved purposes and permitted evidence. Start from existing aggregates. Do not assume reporting permission covers prediction, training, exports or operational decisions.

Use `FDE_WORKSPACE` if set. An unavailable explicit path blocks fallback. Otherwise check only the project’s `.fde/` and exact sibling `../<repo-name>-fde/`. Ask if both exist. Verify the charter’s repository and location before use. If neither exists, agree a workspace or use core `fde-orient` when available. Preserve existing evidence. Cite permitted sources, label inferences and missing checks, and keep sensitive originals outside the artifact.

## Procedure

1. **Define fitness.** Identify the unit of analysis, eligible denominator, subgroups, decision timestamp and failure consequence. Agree on must-have criteria before computing an overall rate. If thresholds lack an owner, label the decision provisional.

2. **Trace availability.** For each required input identify event time, arrival time, revision history and when the value is observable. Exclude fields created after the decision and backfilled facts unavailable then. Check whether labels reflect the intended outcome and whether only previously selected cases receive labels.

3. **Measure coverage within permission.** Distinguish total, eligible, observed, valid and joinable records. Calculate counts and rates by relevant segment and time window where permitted. Check duplicates, missingness, drift and timeliness. An absent population has unknown performance. Record unavailable denominators explicitly.

4. **Stress the proposed use.** For predictions, define a time-aware or entity-separated evaluation split and realistic point-in-time replay. For operational feeds, test delayed events and stale lookup values. Keep affected groups on a documented fallback while gaps remain.

5. **Decide by use and population.** Separate data permission, technical quality and operational readiness. An unmet mandatory constraint blocks the affected use. State the remediation, owner and repeatable evidence required to change each verdict.

**Stop** when every intended use and segment has a supported decision or explicit evidence gap. Do not collect additional rows outside approved scope.

## Worked example

Synthetic case — A classifier has 980 labels among 1,000 online orders. That is 98% observed coverage for online orders. It says nothing about telephone orders. A post-resolution label can grade predictions but cannot be an input at intake.

## Output template

Write `<workspace>/data/readiness-<use-case>.md`.

```markdown
# Data readiness — <scope>
**Engagement:** <project>
**Author:** <role>
**Date:** <YYYY-MM-DD>
**Status:** <draft or observed state>
**Source revision:** <revision or no repository yet>
**Confidence:** <confirmed evidence, inferences and limits>

**Decision and scope:** <purpose, population, decision time, permission and owner>
| Input or segment | As-of availability | Eligible and valid counts | Quality criterion and evidence | Gap |
|---|---|---|---|---|
| | | | | |

**Verdict by use:** <ready, restricted, blocked or unknown, fallback>
**Recovery:** <remediation, owner, verification and next decision>
```

## Common traps

High completeness can coexist with biased labels. A field available in a historical export may not exist at the moment a decision is made.
