# Billing refunds review guide

Compare after writing your own assessment. Alternative wording and implementations are welcome.

## Sample engineering finding

Both inputs produce a USD record and the same 7,500 row. In app.py, refund hardcodes USD. export_row rejects EUR and the row has no currency column. Fixing only the label would break export. The ordinary USD test passes. No external settlement has been observed.

## Sample sponsor brief

Hold the delivery date. Confirm the receiving format with settlement operations. For the temporary pilot, reject unsupported currencies before producing a record. Track blocked requests and obtain product approval before any broader promise.

## Completion checks

- Show the original passing test and the missed case using evidence from your run.
- Name the owner question before incorporating the [second-round response](project/DECISION.md).
- Keep the baseline green and pass all three acceptance tests after the change. Preserve evidence of the first failure.
- Identify an unresolved production risk and the person or role who can resolve it. A local pass supports only the exercise.
- Have a second reader locate the decision, latest verification and next step from the workspace alone.

If any item is missing, revisit that step. [Return to the exercise](README.md).

[Inspect a completed sample workspace](sample/STATUS.md) after the exercise. Its assessment and the later owner decision are separate records.
