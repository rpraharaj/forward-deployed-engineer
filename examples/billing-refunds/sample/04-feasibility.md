# Feasibility

**Engagement:** Billing practice · **Author:** FDE role · **Date:** 2026-12-12

**Status:** Worked example · **Source revision:** synthetic 0.3.0 exercise, no repository yet · **Confidence:** local fixture only

[confirmed] The original USD path already satisfies R2. The amount guard supports R3. R1 is absent. Changing the hardcoded label alone would trigger the exporter's existing error. See the [map](02-system-map.md).

[inferred] A guard at the start of `refund` contains the local issue. Retain the exporter check. Full currency support needs a receiver decision and a new assessment. No credible date can be derived from this fixture.
