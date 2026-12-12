# Order synchronization review guide

Compare after writing your own assessment. Alternative wording and implementations are welcome.

## Sample engineering finding

Three deliveries represent two creations. The first batch writes three rows and a replay raises the total to six. sync appends without looking at sink state. Filtering by order ID alone would discard the south shop. The mock offers no evidence about concurrency or durability.

## Sample sponsor brief

Pause live synchronization. Agree the source key and conflict response. Reconcile by shop and order ID. Obtain evidence from receiver operations on durable duplicate protection and recovery after a lost response before cutover.

## Completion checks

- Show the original passing test and the missed case using evidence from your run.
- Name the owner question before incorporating the [second-round response](project/DECISION.md).
- Keep the baseline green and pass all three acceptance tests after the change. Preserve evidence of the first failure.
- Identify an unresolved production risk and the person or role who can resolve it. A local pass supports only the exercise.
- Have a second reader locate the decision, latest verification and next step from the workspace alone.

If any item is missing, revisit that step. [Return to the exercise](README.md).
