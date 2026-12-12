# Reproduce the assessment

**Engagement:** Billing practice · **Author:** FDE role · **Date:** 2026-12-12

**Status:** Worked example · **Source revision:** synthetic 0.3.0 exercise, no repository yet · **Confidence:** local fixture only

In the unversioned practice folder use `python3 -B -m unittest -v` followed by `python3 -B app.py`. In round two also run `python3 -B acceptance.py`. The latter is intentionally separate from automatic unittest discovery.

`refund` constructs an in-memory tuple. `export_row` serializes the first two fields. Keep the two-column USD contract intact until the receiver explicitly accepts another format. There is no live integration in this fixture.
