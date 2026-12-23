---
name: rag-engineering
description: "Design, audit, and improve retrieval-augmented generation (RAG) pipelines across document parsing, chunking, hybrid search, reranking, ACL enforcement, and grounded citations. Use when answers depend on enterprise documents, freshness, or retrieval recall. Not for single bad-answer forensics (ai-failure-analysis), full version gating (ai-evaluation), or prompt-only wording (prompt-engineering)."
---

# RAG engineering

Deliver the right, currently permitted, meaning-intact evidence into the model's context — and prove it with retrieval metrics.

**Maturity:** Experimental — verify pipeline metrics and ACL tests in the target engagement.

## Why this exists

Most RAG failures happen long before the LLM generates a single token. Broken PDF table parsing strips units and footnotes, naive fixed-token chunking severs exceptions from rules, pure vector search misses exact SKU or policy codes, and post-filtering access controls after top-k search leaks restricted documents or silently returns empty context. This skill audits ingestion, chunking, hybrid retrieval, reranking, pre-filter ACL security, cache isolation, and Recall@k/MRR/NDCG metrics end to end.

## When this applies / when it doesn't

Use when designing or upgrading a retrieval-augmented generation pipeline: document parsing/OCR, chunking, indexing, hybrid search, reranking, freshness/invalidation, permission filtering, or citation grounding.

Not for isolating a single bad answer across all pipeline stages (start with `ai-failure-analysis`), gating a complete workflow release (use `ai-evaluation`), tuning prompt phrasing once the right context is already supplied (use `prompt-engineering`), or red-teaming non-retrieval policy/jailbreak boundaries (use `ai-red-teaming-and-guardrails`).

## Prerequisites

- Corpus inventory and owner, source authority/version precedence, audience/ACL model, freshness SLA, representative query set with expected evidence spans, and citation rules.
- Deep diagnostic guide: `references/rag-diagnostics-and-chunking.md` (parsing audit, chunking-strategy matrix, BM25+dense RRF, cross-encoder reranking, pre-filter ACL checks, and Recall@k/MRR/NDCG ladder).

**Standalone workspace, OKF v0.3, evidence, and authority rules:**
1. **Workspace:** Use `FDE_WORKSPACE` if set (stop if unavailable; never fall back). Otherwise check only repo root `.fde/` and exact sibling `../<repo-name>-fde/` (ask if both exist; verify charter `Repository` and `Location`). If neither exists, use core `fde-orient` when installed or agree a workspace with a minimal charter.
2. **OKF v0.3 output:** Start the artifact with valid YAML 1.2 frontmatter (`type: AI Engineering Record`, `title`, `description`, `tags`, `status` — set `status: deprecated` and `superseded_by` on replacement — `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`). Preserve prior evidence, unknown `x-*` keys, and unrelated sections on update.
3. **Evidence tags:** Label non-trivial claims inline with `[confirmed]`, `[inferred]`, or `[unverified]` plus `[^src]` footnotes mapped to `sources[]`.
4. **Privacy:** Use team roles (`team:<role>`) and approved reviewer IDs (`human:<approved-id>`) only. Use synthetic or approved sanitized excerpts; never paste restricted customer documents, secrets, or colleague remarks into the artifact.
5. **Authorization:** Draft architecture and diagnostic plans by default. Obtain explicit authorization and budget caps before indexing real corpora, calling paid embedding/reranker APIs, or modifying production indices.
6. **Optional packs:** Core skills (`fde-orient`, `data-readiness`, `security-compliance-check`) are optional; if unavailable, record the handoff gap in `## Gaps and unknowns`.

## Procedure

### 1. Audit corpus authority, parsing, layout, tables, and OCR

Map document owners, canonical IDs, effective/expiry dates, version precedence, withdrawal/deletion signals, and audience permissions. Distinguish point-in-time historical queries from "current policy" queries; report conflicting authoritative sources to their owner rather than letting the index guess.

Inspect raw parsed output on a stratified sample of real formats (multi-column PDFs, merged tables, footnotes, scanned OCR pages, spreadsheets, slide decks) *before* touching embeddings:
- Verify reading order across columns, preserved table headers/units, and linked footnotes/exceptions.
- Flag scanned or low-confidence OCR documents for dedicated layout-aware parsing or explicit exclusion from automated answering.

### 2. Select chunking and metadata strategy intentionally

Choose a chunking strategy matched to document structure (see `references/rag-diagnostics-and-chunking.md`) and verify that every chunk remains self-contained when read in isolation:

| Strategy | Best fit | Key metadata & invariant | Failure mode to guard |
|---|---|---|---|
| Structure / heading-aware | Policies, runbooks, contracts | Breadcrumb path (`h1 > h2 > h3`), `doc_id`, `version`, `effective_date`, `acl_groups` | Giant unsplit sections blowing context |
| Parent-child (small-to-big) | Long manuals, dense specs | Retrieve small child (~200–350 tok); supply parent section (~800–1200 tok) to LLM | Parent omits table footnote or exception |
| Table / atomic block | Pricing sheets, SLA matrices | Keep table header + caption + footnote together; emit row-level or markdown table + summary | Splitting rows without column headers |
| Fixed-token baseline | Homogeneous prose / initial benchmark | Overlap 10–15%, stable character/page span offsets | Severing negations ("except final sale") |

### 3. Design hybrid retrieval, reranking, and pre-filter ACL isolation

Start from a measured baseline, then justify complexity with missed-query evidence:
- **Hybrid retrieval + reranking:** Combine **BM25 lexical search** (exact IDs, SKUs, error codes, clause numbers) with **dense embeddings** (paraphrases, conceptual matches) via Reciprocal Rank Fusion (RRF), and apply a **cross-encoder reranker** over top-`M` (e.g., 30–50) candidates to select final top-`k` (e.g., 5–8) within the latency budget (`ai-economics-and-latency`).
- **Pre-filter vs post-filter ACL enforcement:** Enforce `tenant_id`, `acl_groups`, and `effective_date` **inside the index pre-filter** (never post-filter top-`k` after vector search, which leaks existence via empty sets or drops valid lower-ranked permitted chunks). Recheck document eligibility at generation time. If eligibility is uncertain, fail closed and withhold.
- **Cache-poisoning prevention:** Key any semantic or answer cache by `(tenant_id, principal_acl_hash, corpus_revision, query_norm)`. Never serve a cached answer built from restricted, superseded, or deleted documents to an unauthorized or later caller.

### 4. Measure retrieval separately from generation (diagnostic ladder)

Build a versioned golden query set (ordinary, identifier-exact, multi-hop, cross-tenant-denied, and unanswerable queries) and track the 4-stage diagnostic ladder:
1. **Index coverage:** Is the gold span parsed cleanly and present under the caller's ACL filter?
2. **Pre-rerank retrieval:** **Recall@20 / Recall@50** (is the gold span fetched at all?).
3. **Post-rerank context:** **Recall@k, MRR, NDCG@k** (is the gold span actually inside the rendered prompt context?).
4. **Grounded generation:** Citation fidelity (cited `doc_id` + version + span actually supports the claim) and **abstention rate** on unanswerable/unauthorized queries.

### 5. Rehearse corpus lifecycle, invalidation, and rollback

With synthetic fixtures, test: document replacement (superseded rule must vanish), deletion/revocation, ACL tightening between refreshes, near-duplicate versions, and no-answer queries. Document refresh lag SLA, cache invalidation owner, and index version rollback procedure.

**Stop** once parsing audit, chunking/metadata spec, hybrid retrieval + pre-filter ACL design, Recall@k/MRR/NDCG metrics (or unrun measurement plan), and invalidation/rollback checks are recorded.

## Output template

Write `<workspace>/ai/retrieval-<name>.md`:

````markdown
---
type: AI Engineering Record
title: RAG engineering — <scope>
description: Parsing audit, chunking design, hybrid BM25+dense retrieval, pre-filter ACL enforcement, and Recall@k/MRR/NDCG diagnostics for <scope>.
tags: [ai, rag-engineering, retrieval, <workflow>]
status: draft # draft | reviewed | stable | live | deprecated
# superseded_by: ./retrieval-<name>-v2.md
generated:
  by: fde-skills/rag-engineering
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: ingest
    resource: src/rag/ingest.py
    title: Document parser and chunker
  - id: search
    resource: src/rag/retriever.py
    title: Hybrid retriever and ACL filter
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA> # or "no repository yet"
x-fde-confidence: "<confirmed parser/ACL behavior vs measured Recall@k vs unverified prod OCR rate>"
x-fde-owner: "team:<ai-or-search-role>"
x-fde-skill: rag-engineering
---

# RAG engineering — <scope>

## Executive Verdict

<2-4 sentences: current retrieval health (Recall@k/MRR), highest-impact ingestion or ACL defect, and recommended pipeline change with expected recall/latency trade-off.>

## Retrieval and ACL architecture

```mermaid
flowchart LR
    Q["User Query + Verified Principal ACL"] --> Pre["Pre-Filter (tenant_id, acl_groups, status=active)"]
    Pre --> BM25["BM25 Lexical Top-50"]
    Pre --> Dense["Dense Vector Top-50"]
    BM25 --> RRF["RRF Merge"]
    Dense --> RRF
    RRF --> Rerank["Cross-Encoder Rerank -> Top-6 Parent Chunks"]
    RRF -.-> Cache["ACL+Revision Keyed Cache"]
    Rerank --> Gen["Grounded Generator (Cite or Abstain)"]
```

## Corpus, parsing audit, and chunking design

- **Corpus authority & freshness:** Policy handbook (`team:legal-ops`), effective-date precedence, max deletion lag <= 15 min `[confirmed]`[^ingest].
- **Parsing audit:** 14% of PDFs contain merged SLA tables with footnotes; standard text extractor dropped footnote exclusions — switched to layout-aware parser preserving Markdown tables + footnotes `[confirmed]`[^ingest].
- **Chunking:** Parent-child (300-token child indexed with heading breadcrumbs; 1000-token parent supplied to LLM); metadata carries `doc_id`, `version`, `effective_date`, `acl_groups`, `page_span`.
- **ACL & cache isolation:** Pre-filtered at query time on `(tenant_id, acl_groups)`; semantic cache disabled until keyed by `(tenant_id, acl_hash, index_rev)` `[confirmed]`[^search].

## Retrieval diagnostic ladder (n=80 synthetic/sanitized queries)

| Stage / metric | Baseline (Dense only) | Candidate (Hybrid RRF + Rerank) | Target | Status |
|---|---|---|---|---|
| Parsing intactness (table/footnote sample) | 0.82 | 0.98 | >= 0.95 | MET `[confirmed]`[^ingest] |
| Pre-rerank Recall@50 | 0.78 | 0.96 | >= 0.95 | MET `[confirmed]`[^search] |
| Post-rerank Recall@6 | 0.64 | 0.91 | >= 0.90 | MET `[confirmed]`[^search] |
| MRR / NDCG@6 | 0.51 / 0.58 | 0.82 / 0.85 | >= 0.75 / 0.80 | MET `[confirmed]`[^search] |
| Cross-tenant ACL leak rate | 0.05 (post-filter bug) | 0.00 (pre-filter) | 0.00 | MET `[confirmed]`[^search] |
| Citation faithfulness / Unanswerable abstention | 0.80 / 0.75 | Pending full eval | >= 0.95 / 0.95 | UNVERIFIED `[unverified]` |

## Lifecycle rehearsal and rollback

- **Delete/revoke test:** Deleted doc `POL-42` absent from search and cache within 4 min `[confirmed]`[^search].
- **Index rollback:** Blue/green index alias `policy-live` flips to prior snapshot `policy-v18` in < 60s (`team:search-ops`).

## Gaps and unknowns

- Scanned legacy addendum PDFs (~6% of archive) lack OCR quality telemetry `[unverified]` — Owner: `team:data-eng`.

## Related concepts

- [AI failure analysis](./failure-<name>.md)
- [AI evaluation](./evaluation-<workflow>.md)
- [AI red teaming and guardrails](./guardrails-<workflow>.md)
````

## Common traps

- **Post-filtering ACLs after vector top-k:** Searching top-20 globally and dropping unauthorized hits afterward either starves permitted results (returning empty context) or leaks document existence; always pre-filter inside the search query.
- **Tuning prompts before measuring Recall@k:** Rewriting system prompts cannot fix an answer when the right chunk was never parsed or never entered the top-`k` context.
- **Chunking tables without headers or footnotes:** Splitting `"15 days"` away from `"Exchanges"` and `"*Excludes final sale"` fabricates confident, legally wrong answers.
- **Relying on dense embeddings alone for exact identifiers:** Pure semantic vectors routinely miss part numbers, SKU codes, error strings, and clause IDs; pair dense search with BM25 lexical matching.
- **Sharing semantic caches across ACL groups or revisions:** Caching answers by query embedding alone serves restricted or revoked content to unauthorized callers across tenants.
- **Leaving superseded versions live in the index:** Duplicate old and new policy revisions compete in top-`k` and cause the LLM to cite expired rules; enforce version precedence and atomic invalidation.
- **Equating high cosine similarity with groundedness:** Similarity scores only reflect topic overlap, not whether the passage actually answers or supports the claim.
