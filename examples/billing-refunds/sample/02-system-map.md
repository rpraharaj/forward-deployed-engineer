# Refund path

**Engagement:** Billing practice · **Author:** FDE role · **Date:** 2026-12-12

**Status:** Worked example · **Source revision:** synthetic 0.3.0 exercise, no repository yet · **Confidence:** local fixture only

[confirmed] In the [initial application](../project/app.py), the local main loop supplies a payment and a requested amount to `refund`. Lines 1–4 validate the amount and label the result USD. Lines 7–11 serialize payment ID and minor units. The exporter rejects an explicitly supplied EUR record.

[confirmed] The [baseline test](../project/test_app.py) exercises USD only. In the original program both payment inputs yield the same `7,500` row. There is no currency column to preserve the distinction.

[unverified] External consumption, provider behavior and persistent records lie outside the functions and examples inspected. Request a permitted receiver contract before estimating broader support.
