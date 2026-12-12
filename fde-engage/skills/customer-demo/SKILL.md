---
name: customer-demo
description: "Prepare and rehearse a decision-focused customer demo of an existing solution. Plan timed scenes, exception paths, fallback material and feedback capture for a specific audience."
---

# Customer demonstration

**Maturity:** Experimental. Verify decisions and outputs in the target engagement.

## When this applies / when it doesn’t

Use `rapid-prototype` to build a missing demonstration. For an update without product interaction use core `stakeholder-brief`. Operator proficiency requires core `enablement-handoff`.

## Prerequisites

Establish the decision sought, audience roles, time slot, candidate build, permitted demonstration environment and fallback assets. Confirm what may be shown or recorded. Preparation grants no permission to contact attendees or cause external effects.

Use `FDE_WORKSPACE` if set. An unavailable explicit path blocks fallback. Otherwise check only the project’s `.fde/` and exact sibling `../<repo-name>-fde/`. Ask if both exist. Verify the charter’s repository and location before use. If neither exists, agree a workspace or use core `fde-orient` when available. Preserve existing evidence. Cite permitted sources, label inferences and missing checks, and keep sensitive originals outside the artifact.

## Procedure

1. **Open with the user's problem.** Choose a representative case and a visible measure of improvement. Establish the current behavior and what observers should look for. Avoid unmeasured savings claims.

2. **Script timed scenes.** Include the normal path, an exception or handoff, recovery and a decision question. Give each scene an operator action, expected screen or output, narration and a cut point. Reserve time for questions.

3. **Label evidence per scene.** Distinguish live, simulated, recorded and planned behavior. State version differences before switching to backup material. Use safe synthetic records and suppress unrelated screens or notifications.

4. **Rehearse within scope.** Check access, reset and timing locally. Set a threshold for switching to fallback. If no faithful fallback exists, skip the claim and log a follow-up. Mark unperformed rehearsal steps pending.

5. **Capture reactions.** Keep observed feedback, presenter interpretation and actions separate. Ask which missing behavior would block the next step. Record a decision only from the authorized owner.

**Stop** when the script fits the slot and each claim has evidence or a disclosed limitation. Leave the decision pending until it actually occurs.

## Worked example

Synthetic case — A buyer wants to see split shipments. A recording predates that feature, so use it only to show intake. If the test environment fails, defer the split-shipment claim and ask for a replay slot.

## Output template

Write `<workspace>/engage/demo-<name>.md`.

```markdown
# Customer demonstration — <scope>
**Engagement:** <project>
**Author:** <role>
**Date:** <YYYY-MM-DD>
**Status:** <draft or observed state>
**Source revision:** <revision or no repository yet>
**Confidence:** <confirmed evidence, inferences and limits>

**Audience, decision and build:** <roles, question, time, scope>
| Minutes | Scene and action | Expected result and claim | Evidence mode | Switch or skip condition |
|---|---|---|---|---|
| | | | | |

**Setup and reset:** <operator, fixture, rehearsal status>
**Feedback:** <question, observation, decision authority, owner and next date>
```

## Common traps

An enthusiastic reaction is not acceptance. Replaying an old build without disclosing the version can turn an outage workaround into an inaccurate product claim.
