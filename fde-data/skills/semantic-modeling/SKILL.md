---
name: semantic-modeling
description: "Define shared business entities, relationships, actions and metric definitions across systems. Use when teams disagree on what a customer, order, status or business measure means or how to reconcile it."
---

# Semantic modeling

**Maturity:** Experimental. Verify decisions and outputs in the target engagement.

## When this applies / when it doesn’t

Use for business meaning and identity. Use `data-archaeology` for the underlying physical model, `data-readiness` to assess fitness and `contract-design` in fde-platform for a published interface.

## Prerequisites

Collect example business questions, conflicting definitions, permitted source mappings, known keys and decision owners. If no agreed definition exists, preserve competing interpretations and identify who can decide.

Use `FDE_WORKSPACE` if set. An unavailable explicit path blocks fallback. Otherwise check only the project’s `.fde/` and exact sibling `../<repo-name>-fde/`. Ask if both exist. Verify the charter’s repository and location before use. If neither exists, agree a workspace or use core `fde-orient` when available. Preserve existing evidence. Cite permitted sources, label inferences and missing checks, and keep sensitive originals outside the artifact.

## Procedure

1. **Start from a decision.** Ask what a count or action must mean, for which audience and as of what time. Name each concept precisely. Separate actors, entities, accounts, events and metrics even when systems reuse a label.

2. **Define grain and identity.** Write “one record represents…” for each entity. Specify stable keys, source scope, matching rules, unknown or conflicting matches, merges and splits. Distinguish a verified crosswalk from a heuristic. Avoid automatic merges on names alone.

3. **Model relationships and actions.** Describe both directions and cardinality, optionality and valid dates. Use a dated relationship for changing or many-to-many links. Identify who can perform a transition, its preconditions and the event that records it. Preserve prior business state.

4. **Specify each measure.** Record numerator, denominator where applicable, deduplication key, time window, exclusions, timezone and treatment of late corrections. Assign authority per attribute and metric. Distinguish restated results from reports as originally published.

5. **Reconcile a counterexample.** Walk synthetic rows through the mappings, show expected counts before and after joining, and test an unmatched key and a change of ownership. Flag double counting, ambiguous mappings and disagreement with report owners.

**Stop** when a reader can answer the original questions on the example at two relevant dates, or the exact unresolved definition and decision owner are recorded.

## Worked example

Synthetic case — One firm has two contracts and three users. A direct join can produce six rows. Count one distinct firm for the organization metric, two contracts for renewals and only qualifying users for activity. A transfer changes the effective owner from its recorded date.

## Output template

Write `<workspace>/data/semantics-<domain>.md`.

```markdown
# Semantic modeling — <scope>
**Engagement:** <project>
**Author:** <role>
**Date:** <YYYY-MM-DD>
**Status:** <draft or observed state>
**Source revision:** <revision or no repository yet>
**Confidence:** <confirmed evidence, inferences and limits>

**Business question and as-of date:** <audience, owner and definition status>
| Concept | Grain and key | Source authority | Relationship and dates | Actions and rules |
|---|---|---|---|---|
| | | | | |

**Metric contract:** <formula, exclusions, calendar and corrections>
**Reconciliation:** <synthetic rows, expected counts, unmatched keys, before and after>
**Open definitions:** <alternatives, owner and decision date>
```

## Common traps

An account owner and a payer may be different entities. Replacing a dated link with today's parent silently changes historical reports.
