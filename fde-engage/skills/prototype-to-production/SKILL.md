---
name: prototype-to-production
description: "Turn a successful demo or proof of concept into a production engineering backlog. Inventory shortcuts, decide what to keep or replace and define evidence for a limited pilot."
---

# Prototype transition

**Maturity:** Experimental. Verify decisions and outputs in the target engagement.

## When this applies / when it doesn’t

Use when a working prototype exists but delivery scope is unclear. Core `release-readiness` judges a specific release candidate. Core `delivery-plan` sequences already scoped work.

## Prerequisites

Read the demo revision, experiment notes, known fakes, intended operating conditions, mandatory behaviors and support ownership. When only a description is available, identify inferred gaps and the inspection needed.

Use `FDE_WORKSPACE` if set. An unavailable explicit path blocks fallback. Otherwise check only the project’s `.fde/` and exact sibling `../<repo-name>-fde/`. Ask if both exist. Verify the charter’s repository and location before use. If neither exists, agree a workspace or use core `fde-orient` when available. Preserve existing evidence. Cite permitted sources, label inferences and missing checks, and keep sensitive originals outside the artifact.

## Procedure

1. **Reconstruct what ran.** Map input through output and every real effect. For each boundary note sample size, manual steps, hardcoded settings, fake responses, operator interventions and what was actually verified.

2. **Choose disposition.** Keep tested logic with an owner, replace misleading shortcuts, retire throwaway scaffolding and isolate uncertain dependencies for investigation. Explain the cost and risk of retaining each shortcut. Consider stopping when the underlying benefit is unsupported.

3. **Exercise production differences on paper first.** Assess concurrent users, durable state, interrupted work, duplicate effects, data permissions, scale, observability and support. For AI include measured task quality, human fallback and unresolved effects. Distinguish unknown from observed failure.

4. **Create dependency-ordered work items.** Give each an owner or ownership gap, observable acceptance test and rollback path. Place irreversible actions and dependencies that could invalidate the project early. Separate prerequisites for a bounded pilot from wider rollout.

5. **Define the next decision.** State the smallest representative population, monitoring and stop conditions, fallback process and required owner agreement. Preserve release review for the eventual candidate.

**Stop** when every material shortcut has a disposition and a verifiable work item or explicit reason to retire the approach. A transition plan never authorizes deployment.

## Worked example

Synthetic case — A single-user scheduling demo uses local memory. Before a pilot, simulate two users reserving the same slot, interrupt the worker, restart and prove there is exactly one booking or an explicit unresolved state.

## Output template

Write `<workspace>/engage/transition-<name>.md`.

```markdown
# Prototype transition — <scope>
**Engagement:** <project>
**Author:** <role>
**Date:** <YYYY-MM-DD>
**Status:** <draft or observed state>
**Source revision:** <revision or no repository yet>
**Confidence:** <confirmed evidence, inferences and limits>

**Prototype and intended use:** <revision, demonstrated slice, target load and constraints>
| Boundary | Evidence and shortcut | Keep, replace, investigate or retire | Failure if retained |
|---|---|---|---|
| | | | |

| Order | Work item and prerequisite | Owner | Acceptance evidence | Pilot or scale | Recovery |
|---|---|---|---|---|---|
| | | | | | |

**Next decision:** <hold, pilot planning or retire, stop signals and fallback>
```

## Common traps

Replacing every component can waste tested work. Carrying a mock into staging can hide the very integration risk the pilot needs to resolve.
