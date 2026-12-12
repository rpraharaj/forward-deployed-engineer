# Scope and decisions

**Engagement:** Billing practice · **Author:** FDE role · **Date:** 2026-12-12

**Status:** Worked example · **Source revision:** synthetic 0.3.0 exercise, no repository yet · **Confidence:** local fixture only

**Initial question** Should a non-USD refund preserve the original currency, convert or stop? A proposed original-currency requirement remained unconfirmed.

**Round two** The [simulated settlement decision](../project/DECISION.md) authorizes a containment change in the practice copy.

| ID | Observable result |
|---|---|
| R1 | Reject a non-USD payment in refund before emitting a record |
| R2 | USD payment 7 for 2000 minor units with 500 refunded still exports 7,500 |
| R3 | Reject zero, negative or excessive amounts |

Conversion, new settlement formats, real transactions and a delivery commitment remain excluded.
