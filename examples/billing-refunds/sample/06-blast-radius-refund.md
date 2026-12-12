# Impact of rejection

**Engagement:** Billing practice · **Author:** FDE role · **Date:** 2026-12-12

**Status:** Worked example · **Source revision:** synthetic 0.3.0 exercise, no repository yet · **Confidence:** local fixture only

The main loop already handles ValueError and can print a rejected attempt. The baseline caller expects the original two-field USD row. Keep that row stable. External callers could treat a rejection as retryable or leave a user without a refund. Their behavior is unverified. Require receiver and operations review before extending the scope.
