---
name: discovery-workshop
description: "Plan or facilitate a customer discovery workshop when several groups must reconcile competing needs. Prepare a timed agenda, elicit conflicting examples and record decisions, dissent and follow-ups."
---

# Discovery workshop

**Maturity:** Experimental. Verify decisions and outputs in the target engagement.

## When this applies / when it doesn’t

A single expert interview belongs to core `knowledge-interview`. Use core `workflow-discovery` for observing how work happens. A workshop is appropriate when several roles need a shared decision.

## Prerequisites

Obtain the intended decision, available time, participants by role, decision rights and permitted materials. Distinguish planning from facilitation or synthesis of supplied notes. Draft invitations only unless sending is authorized.

Use `FDE_WORKSPACE` if set. An unavailable explicit path blocks fallback. Otherwise check only the project’s `.fde/` and exact sibling `../<repo-name>-fde/`. Ask if both exist. Verify the charter’s repository and location before use. If neither exists, agree a workspace or use core `fde-orient` when available. Preserve existing evidence. Cite permitted sources, label inferences and missing checks, and keep sensitive originals outside the artifact.

## Procedure

1. **Frame one answerable question.** Identify what can be decided in the room, what needs ratification and what is outside scope. If the owner is absent, aim for a recommendation with explicit alternatives.

2. **Collect contrasting examples.** Ask each role for a recent success and an exception using permitted summaries. Prepare a neutral walkthrough of the same case for all groups. Record assumptions separately from stated constraints.

3. **Allocate minutes.** Budget opening, individual input, case comparison, decision and read-back within the timebox. Reserve time for quiet participants and written dissent. Put unrelated work in a separate follow-up list.

4. **Run or prepare prompts.** Ask what each group would actually do, what rule or evidence supports it, and what would change its position. Classify disagreements as definitions, policy, missing evidence or competing objectives. Use a vote only to expose preferences unless it has decision authority.

5. **Close the loop.** Read back exact scope, unresolved trade-offs, decision maker, owner and next evidence date. In planning mode leave attendance, statements and decisions pending. Route confirmed scope to core `requirements-to-spec`.

**Stop** at the timebox with a decision or named resolution path for each disagreement. For an upcoming meeting stop after a usable facilitation plan and blank decision record.

## Worked example

Synthetic case — Warehouse and support disagree about when an order becomes final. Walk a cancellation received after picking but before dispatch through both teams. Ask which timestamp each would honor and who owns that definition.

## Output template

Write `<workspace>/engage/workshop-<topic>.md`.

```markdown
# Discovery workshop — <scope>
**Engagement:** <project>
**Author:** <role>
**Date:** <YYYY-MM-DD>
**Status:** <draft or observed state>
**Source revision:** <revision or no repository yet>
**Confidence:** <confirmed evidence, inferences and limits>

**Mode and decision:** <planned, facilitated or notes reviewed, authority and scope>
| Minutes | Participants | Case or question | Evidence to capture |
|---|---|---|---|
| | | | |

| Issue | Positions and sources | Decision or dissent | Ratifier | Next action and date |
|---|---|---|---|---|
| | | | | |
```

## Common traps

Meeting notes do not establish consent from an absent owner. A unanimous preference can still conflict with an existing policy.
