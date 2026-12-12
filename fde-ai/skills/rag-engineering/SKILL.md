---
name: rag-engineering
description: "Design or improve retrieval-augmented generation (RAG) from documents. Use for ingestion, chunk boundaries, indexing, ranking, source freshness, answer citations and missing evidence."
---

# Retrieval engineering

**Maturity:** Experimental. Verify decisions and outputs in the target engagement.

## When this applies / when it doesn’t

Use when source material must support an answer. For an isolated bad answer, start with `ai-failure-analysis`. A full candidate comparison belongs to `ai-evaluation`.

## Prerequisites

Identify the corpus owner, allowed audience, competing source versions, representative questions and citation requirements. Use synthetic or approved content. Obtain permission before indexing, moving documents or calling services.

Use `FDE_WORKSPACE` if set. An unavailable explicit path blocks fallback. Otherwise check only the project’s `.fde/` and exact sibling `../<repo-name>-fde/`. Ask if both exist. Verify the charter’s repository and location before use. If neither exists, agree a workspace or use core `fde-orient` when available. Preserve existing evidence. Cite permitted sources, label inferences and missing checks, and keep sensitive originals outside the artifact.

## Procedure

1. **Define authority.** Map document IDs, effective dates, audience, version precedence and withdrawal signals. Distinguish a historic query from a current one. When equally authoritative sources disagree, report the conflict to their owner.

2. **Preserve meaning during ingestion.** Keep headings, exceptions, table headers and units attached to answer-bearing text. Store stable source ID, version and section or page span per chunk. Verify that a quoted rule still means the same thing when read in isolation.

3. **Design retrieval.** Start with a simple baseline. Compare lexical search for exact identifiers with semantic search for paraphrases. Justify merging or reranking using missed questions. Restrict candidates to permitted sources, recheck eligibility at use time and exclude stale or revoked material from context and cached answers. When eligibility is uncertain, withhold the content.

4. **Track evidence end to end.** For each test question identify the reference span, retrieved candidates, text actually supplied and supported claims. Require a citation pointing to the applicable version and span for each material answer. Abstain on insufficient evidence.

5. **Rehearse change.** With synthetic fixtures, exercise replacements, deletes, audience changes between refreshes, near-duplicates and questions with no allowed answer. Specify invalidation ownership, acceptable lag and rollback to a valid index. Measure evidence recall at a stated depth separately from citation correctness and answer quality.

**Stop** once ingestion and query paths, failure behavior and a replayable test matrix are documented. Mark planned measures unrun where a corpus or runner is missing.

## Worked example

Synthetic case — A table states “15 days” under the heading “exchanges” while a footnote excludes final sales. Indexing cells alone creates a plausible incorrect answer. Carry the heading and footnote into the cited span and test a final-sale query.

## Output template

Write `<workspace>/ai/retrieval-<name>.md`.

```markdown
# Retrieval engineering — <scope>
**Engagement:** <project>
**Author:** <role>
**Date:** <YYYY-MM-DD>
**Status:** <draft or observed state>
**Source revision:** <revision or no repository yet>
**Confidence:** <confirmed evidence, inferences and limits>

**Corpus:** <owner, revision, authority, audience, change and deletion handling>
**Pipeline:** <transform, chunk keys, search baseline, ranking, context, fallback>
| Question and audience | Expected span or abstention | Retrieved and supplied | Answer and citations | Evidence or gap |
|---|---|---|---|---|
| | | | | |

**Rollout:** <observed metrics, refresh limits, invalidation, rollback, owner>
```

## Common traps

Top-ranked text may never reach the model. A citation can point to an obsolete rule. An empty permitted result cannot justify quoting restricted material.
