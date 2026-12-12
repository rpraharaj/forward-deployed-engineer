# Local verification and handover

**Engagement:** Billing practice · **Author:** FDE role · **Date:** 2026-12-12

**Status:** Worked example · **Source revision:** synthetic 0.3.0 exercise, no repository yet · **Confidence:** local fixture only

The [baseline](../project/test_app.py) passes even with the original problem. The [acceptance suite](../project/acceptance.py) exposes it. For a reference fix, add this guard at the start of `refund` in the practice copy, leaving the existing amount check and exporter in place.

```python
    if payment["currency"] != "USD":
        raise ValueError("unsupported currency")
```

| Check | Original | With the guard |
|---|---|---|
| `python3 -B -m unittest -v` | One pass | One pass |
| `python3 -B acceptance.py` | Unexpected non-USD acceptance | Three passes |
| `python3 -B app.py` | Both produce a row | Only USD produces a row |

A fresh disposable copy restores the starting behavior. The demonstration covers only local rejection. No provider, operational recovery, pilot adoption or release approval was tested. The next owner should review how rejected requests would be handled.
