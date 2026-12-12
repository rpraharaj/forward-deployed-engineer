---
name: reusable-pattern-extraction
description: "Extract a reusable engineering pattern from working customer implementations. Build a permitted independent component, template or example and demonstrate how to reuse it across variants."
---

# Reusable pattern extraction

**Maturity:** Experimental. Verify decisions and outputs in the target engagement.

## When this applies / when it doesn’t

Use when the deliverable is a working reusable asset. A request to the product team belongs to `field-to-product`. A decision about where to implement a specific variation belongs to `customization-boundary`.

## Prerequisites

Confirm ownership and allowed reuse of behavior, code, data, documentation and branding separately. Collect contrasting permitted examples and a prospective consumer. If permission is unclear, record the decision gap and use only independently permitted material.

Use `FDE_WORKSPACE` if set. An unavailable explicit path blocks fallback. Otherwise check only the project’s `.fde/` and exact sibling `../<repo-name>-fde/`. Ask if both exist. Verify the charter’s repository and location before use. If neither exists, agree a workspace or use core `fde-orient` when available. Preserve existing evidence. Cite permitted sources, label inferences and missing checks, and keep sensitive originals outside the artifact.

## Procedure

1. **Describe the invariant.** Compare observable inputs, outputs, failure behavior and operational assumptions. Separate essential behavior from incidental conventions. With only one example, call generality a hypothesis and construct a contrasting synthetic case.

2. **Choose a small seam.** Expose explicit parameters for known variation. Keep customer mappings outside shared logic. Define input validation, stable output, errors, versioning and extension limits. Avoid speculative configuration for differences no consumer needs.

3. **Create the asset.** In an agreed local area build the smallest usable implementation or template from permitted material. Include example invocations, dependencies and a short adoption guide. Do not copy restricted internals or simply rename customer identifiers.

4. **Challenge reuse.** Run the supplied synthetic variants when permitted, plus a counterexample or unsupported input. If you substitute examples, explain which differences they preserve and which remain untested. Confirm common behavior and failure semantics. Record invocation, result and what would require a local adapter. When execution is blocked supply examples with expected outcomes only.

5. **Assign maintenance.** State ownership, compatibility policy, documentation location and when to retire the pattern. Distinguish a local candidate from a published or supported product. Sharing requires separate authorization.

**Stop** when the asset can be tried independently and its applicability limits are testable, or reuse restrictions prevent creation. Give the next review owner.

## Worked example

Synthetic case — Two teams export weights in grams and kilograms. Normalize through a unit parameter and reject a missing unit. A third source reporting volume sits outside the pattern and needs a separate conversion decision.

## Output template

Write `<workspace>/product/pattern-<name>.md`.

```markdown
# Reusable pattern extraction — <scope>
**Engagement:** <project>
**Author:** <role>
**Date:** <YYYY-MM-DD>
**Status:** <draft or observed state>
**Source revision:** <revision or no repository yet>
**Confidence:** <confirmed evidence, inferences and limits>

**Pattern and limits:** <invariant, use cases, unsupported cases, approved sources>
**Asset and quick start:** <path, interface, instructions, dependencies>
| Variant | Parameter differences | Expected behavior | Observed evidence or gap |
|---|---|---|---|
| | | | |

**Stewardship:** <owner, compatibility, distribution status, next review>
```

## Common traps

Sanitization alone does not grant reuse rights. A wrapper around a private dependency cannot be demonstrated independently.
