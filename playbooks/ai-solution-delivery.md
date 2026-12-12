# AI support workflow

[All workflows](README.md) · [Setup track](../docs/agent-setup.md) **ai**

Support requests automated replies. Wrong return deadlines create escalations.

## Human preparation

Agree on eligible cases, unacceptable errors, excluded sources, fallback and the person who can authorize a pilot. Obtain permitted samples and an ordinary manual baseline.

## Agent requests

Open or verify the charter with `fde-orient` first. Confirm each skill's inputs and authorization. Issue one request at a time. Keep communications in draft.

1. **`ai-workflow-design`** — After discovery and use-case selection, assign decisions to rules, models and reviewers. Include the no-automation option and measurable task outcome.

2. **`data-readiness`** — Check current policy versions, coverage and permitted use. For retrieval, use rag-engineering to separate missing sources from wrong answers.

3. **`ai-evaluation`** — Define acceptance cases before tuning. Measure unsupported claims and mandatory routing separately. With tools, verify allowed effects using agent-action-safety in isolation.

## Review together

Review the workflow, dataset limits, case outcomes and queue capacity. Use human-in-the-loop for the exception path. Keep development examples separate from the acceptance set.

## Decide and continue

Block pilot for missing mandatory evidence. After owner approval run a bounded pilot with a manual fallback and [measure adoption](adoption.md). [Try support drafts](../examples/ai-support-assistant/README.md).

Record the decision, evidence link and next authorized step in [STATUS.md](../templates/engagement-status.md).
