# RAG Diagnostics, Chunking, Hybrid Search, and ACL Guide

Reference guide for `rag-engineering`. Use this diagnostic ladder and design checklist to locate retrieval bottlenecks and prevent permission or cache leakage.

## 1. Document Parsing and Layout Audit Checklist

Run this audit on 15–30 representative documents *before* selecting an embedding model:

| Artifact type | Common silent corruption | Verification check | Mitigation |
|---|---|---|---|
| Multi-column PDFs | Horizontal line-merge across columns scrambles sentences | Inspect extracted text of 5 multi-column pages side by side with PDF | Layout-aware parser preserving reading-order blocks |
| Financial / policy tables | Row values lose column headers, units, or currency | Extract 10 tables and check whether every cell retains its header + unit | Emit structured Markdown/HTML table with repeated headers + caption |
| Footnotes & exceptions | Qualifying rules ("*except final sale") split into separate chunk | Query 5 known exception cases against raw chunks | Attach footnote text inline to referenced chunk or parent block |
| Scanned PDFs / images | Garbled OCR tokens (`0` vs `O`, dropped decimal points) | Run character-confidence / gibberish check on OCR output | Route low-confidence scans to vision/layout OCR or quarantine from index |
| Dynamic wikis / tickets | Boilerplate nav bars and signatures dominate chunk tokens | Check top-20 frequent n-grams in indexed chunks | Strip boilerplate chrome at ingestion; preserve title, author role, and updated timestamp |

## 2. Chunking-Strategy Decision Matrix

| Strategy | Chunk size | Overlap | Metadata to store | When to choose |
|---|---|---|---|---|
| **Structure / heading-aware** | 300–800 tok (split at headings) | 0–50 tok | `doc_id`, `version`, `section_path`, `effective_date`, `acl_groups` | Clean Markdown, HTML docs, SOPs, legal clauses |
| **Parent-child (small-to-big)** | Child 200–350 tok; Parent 800–1400 tok | Child 30 tok | `parent_id`, `child_id`, `section_path`, `page_span`, `acl_groups` | Long technical manuals where precise matching needs wide surrounding context |
| **Atomic table / FAQ block** | Whole table (or row-group with header) | None | `table_caption`, `units`, `footnotes`, `doc_id`, `page_num` | Pricing grids, coverage tables, SLA matrices |
| **Contextual / metadata-enriched** | 300–600 tok + prepended header summary | 50 tok | Prepend `[Doc: <title> | Section: <path> | Effective: <date>]` before embedding | Pronouns or shorthand ("it applies to Tier 2") lose meaning out of context |

## 3. Hybrid Search (BM25 + Dense RRF) and Cross-Encoder Reranking

1. **Baseline first:** Measure BM25-only and Dense-only Recall@20 on the golden query set.
2. **Reciprocal Rank Fusion (RRF):** Combine lexical rank `r_lex` and dense rank `r_vec` without brittle score normalization:
   $$\text{RRF}(d) = \frac{1}{k_0 + r_{\text{lex}}(d)} + \frac{1}{k_0 + r_{\text{vec}}(d)}, \quad k_0 = 60$$
   - Catches exact IDs (`ERR-4092`, `SKU-884A`) via BM25 and conceptual paraphrases via dense vectors.
3. **Cross-encoder reranking:** Feed top-`M` (typically 25–50) RRF candidates into a cross-encoder reranker and pass top-`k` (typically 5–8) into the LLM context.
   - Check latency cost (typically 40–180 ms for 30 candidates) against the `ai-economics-and-latency` waterfall; drop reranking if Recall@k and MRR gains are < 2pp on held-out queries.

## 4. Pre-Filter vs Post-Filter ACL Security and Cache Poisoning

### Why Post-Filtering Fails
If a vector index retrieves global top-20 candidates and then discards chunks the caller cannot view:
- **Recall collapse:** If 18 of top-20 belong to another tenant or restricted HR tier, the caller gets only 2 chunks — missing their own valid documents ranked #25–#40.
- **Existence / count leakage:** Timing and empty-result behavior reveal that restricted matches exist.

### Required Controls
- **Pre-filter inside index query:** Supply `tenant_id` and verified `acl_groups` (derived from the authenticated session token, never from user prompt text) as mandatory index filter predicates *before* scoring top-`M`.
- **Use-time eligibility recheck:** For high-sensitivity corpora where permissions revoke faster than index sync, re-verify `doc_id` permissions against the authoritative ACL service before assembling the LLM prompt. Fail closed on lookup error.
- **Cache-key isolation:** Never key a semantic or response cache on query text/embedding alone. Include `(tenant_id, principal_acl_hash, corpus_index_revision, locale)` in every cache key and purge on revocation/deletion events.

## 5. Quantitative Diagnostic Ladder (Recall@k, MRR, NDCG@k)

| Metric | Formula / Meaning | Primary diagnosis when low | Next lever |
|---|---|---|---|
| **Recall@50** | Fraction of queries whose gold span appears in top-50 candidates | Ingestion corruption, missing doc, broken ACL pre-filter, or vocabulary mismatch | Fix parser/OCR, add BM25 hybrid, check ACL metadata |
| **Recall@k (supplied)** | Fraction of queries whose gold span reaches the final top-`k` prompt context | Reranker or ranking signal buries the right chunk between rank `k+1` and 50 | Add/tune cross-encoder reranker, enrich chunk headers, deduplicate near-identical versions |
| **MRR (Mean Reciprocal Rank)** | Average of `1 / rank(first relevant chunk)` | Relevant chunk sits at position 5–8 where "lost in the middle" hurts attention | Improve reranker / metadata boost / version precedence |
| **NDCG@k** | Graded relevance discounted by log rank (rewards multi-chunk evidence) | Multi-hop or multi-clause queries retrieve only 1 of 2 needed spans | Parent-child expansion, query decomposition, diversity (MMR) |
| **Citation faithfulness** | Fraction of answer claims strictly supported by cited supplied span | Retrieval succeeded, but LLM extrapolated or mis-attributed citation | Tune grounding prompt (`prompt-engineering`) and enforce abstention schema |
