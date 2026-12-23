# Grader Calibration, Reliability Metrics, and Eval Tiers

Reference guide for `ai-evaluation`. Use these formulas, calibration checks, and tier designs to build defensible acceptance evidence.

## 1. `pass@k` vs `pass^k` Reliability Metrics

When evaluating stochastic workflows or multi-step agents over `k` independent trials per task (`p` = per-trial pass rate on a task):

| Metric | Definition | Formula (for single task rate `p`) | What it actually proves | When to gate on it |
|---|---|---|---|---|
| `pass@1` | Single-shot success rate | `p` | Baseline expected single-run accuracy | Standard Q&A, extraction, classification |
| `pass@k` | At least 1 of `k` trials succeeds | `1 - (1 - p)^k` | Upper-bound *capability* (can the system ever solve it?) | Coding/search workflows with deterministic verifier retries |
| `pass^k` | All `k` of `k` trials succeed | `p^k` | Production *consistency* (does it work reliably every time?) | Customer-facing agents, financial/support actions, regulated workflows |

**Concrete intuition:** If an agent has `p = 0.80` per trial and `k = 3`:
- `pass@3 = 1 - 0.20^3 = 0.992` (looks 99% capable!)
- `pass^3 = 0.80^3 = 0.512` (fails at least once in almost half of 3-run sequences!)
Never report `pass@k` alone for a production agent without `pass^k`.

## 2. Sample Size and Statistical Variance Rules

For a binary pass rate `p_hat` over `n` independent cases, the approximate 95% Wilson/normal half-width is `1.96 * sqrt(p_hat * (1 - p_hat) / n)`:

| Held-out `n` | Max 95% CI half-width (at `p=0.5`) | 95% CI half-width (at `p=0.85`) | Operational interpretation |
|---|---|---|---|
| `n = 20` | ±22% | ±16% | Directional sanity check only; never cite small deltas as wins |
| `n = 50` | ±14% | ±10% | Useful for large regressions (>= 15pp) or niche subgroups |
| `n = 120` | ±9% | ±6.4% | Practical FDE release gate floor for medium-risk workflows |
| `n = 300+` | ±5.7% | ±4.0% | Required when distinguishing 3–5pp model/prompt trade-offs |

**Paired comparison rule:** Always evaluate baseline and candidate on the **exact same cases** and report `(both pass, candidate-only win, baseline-only win, both fail)`. Paired McNemar's test or paired bootstrap has far tighter variance than comparing independent averages.

## 3. LLM-as-Judge Calibration Protocol

Before using an LLM judge as a release gate:

1. **Use binary or strictly anchored rubrics** (PASS/FAIL per criterion, or 1–3 with concrete examples per anchor). Avoid vague 1–10 Likert scales.
2. **Eliminate known biases:**
   - *Position bias:* For pairwise A/B comparisons, run both `(A, B)` and `(B, A)`; mark order-flips as ties/inconsistent.
   - *Verbosity bias:* Explicitly instruct the judge not to reward extra length or unrequested caveats; test with padded-length distractors.
   - *Self-preference bias:* Never use the candidate model family as the sole uncalibrated judge of its own outputs.
3. **Human gold calibration (`n >= 30–50`):** Have qualified reviewers label a stratified sample covering clear passes, clear fails, and edge cases. Compute **Cohen's κ**:
   $$\kappa = \frac{p_o - p_e}{1 - p_e}$$
   where `p_o` is observed agreement and `p_e` is chance agreement.
   - **`κ >= 0.75`:** Calibrated for release gating (re-calibrate when prompt, rubric, or judge model changes).
   - **`0.60 <= κ < 0.75`:** Advisory / diagnostic signal only; require human audit on release.
   - **`κ < 0.60`:** Reject judge for gating; decompose rubric into narrower binary checks or replace with deterministic checks.

## 4. Three-Tier Evaluation Architecture

| Tier | Trigger | Typical size & budget | Graders used | Gate authority |
|---|---|---|---|---|
| **PR Smoke** | Every PR touching prompts/tools/RAG | 15–30 canary cases; `k=1`; < 2 min | Deterministic schema, citations, mock tool state | Blocks CI merge |
| **Release Acceptance** | Pre-release / model swap / index rebuild | 100–300 frozen held-out + adversarial; `k=3` on key slices | Deterministic + calibrated LLM judge + safety matrix | Feeds `release-readiness` |
| **Prod-Shadow / Online** | Continuous (1–10% sampled traffic) | Rolling 7-day window | Async calibrated judge + user override/escalation rate | Triggers drift alert & `ai-failure-analysis` |

## 5. Pairing Deterministic Graders with `Attested Computation`

When a metric (schema validity, exact citation check, tool-effect ledger count, Recall@k) is computed deterministically:
1. Store the runnable script in `<workspace>/references/<workflow>-grader.py` (or `.sql`) using stdlib or pinned project dependencies.
2. Record its exact command, inputs, dataset SHA-256, and output summary as an OKF `Attested Computation` concept alongside the `AI Engineering Record`, so any reviewer or future agent can re-run the exact computation against a new model candidate without guessing how the number was derived.
