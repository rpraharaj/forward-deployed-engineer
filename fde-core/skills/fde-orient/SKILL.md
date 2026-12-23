---
name: fde-orient
description: "Open or re-orient a forward deployed engineering engagement by checking workspace candidates, classifying the engagement archetype, recording non-goals and data/AI policy, initializing the OKF v0.3 bundle, and sequencing the next 3-5 installed skills. Use when starting at a new client, joining an unfamiliar codebase, or when engagement scope shifts mid-flight. Not for active outages (incident-triage), codebase mapping (repo-recon), or sizing changes (feasibility-probe)."
---

# FDE Orient

The front door to an engagement. Everything else in the portfolio reads the charter this produces.

## Why this exists

The most expensive FDE mistakes happen in week one: solving the stated ask instead of the real problem, mapping the wrong system, or committing before reading the code. Spending thirty minutes establishing facts, constraints, archetype, and workspace leaves a durable OKF charter every later skill reads instead of re-deriving.

## When this applies / when it doesn't

**Applies:** Starting at a new organization/team; dropped into an unfamiliar project; engagement shifts mid-flight (e.g., enhancement becomes rescue); nobody wrote down what "done" means.
**Does not apply:** Small well-defined task in a familiar repo; active production incident (run `incident-triage`, orient afterward); current charter already exists (read and continue).

## Prerequisites

None (entry point). Read `../_shared/workspace-conventions.md`, `../_shared/okf-conventions.md`, `../_shared/agent-context.md`, `../_shared/stack-detection.md`, and `../_shared/status-template.md` when executing steps 1, 2, and 6.

## Procedure

### 1. Check for an existing workspace

Resolve the workspace using the same rules later skills use (`../_shared/workspace-conventions.md`). Do not assume `.fde/` inside the repo root.

```bash
root=$(git rev-parse --show-toplevel 2>/dev/null || pwd -P)
inside="$root/.fde"
sibling="$(dirname "$root")/$(basename "$root")-fde"
if [ -n "${FDE_WORKSPACE:-}" ]; then
  if [ -d "$FDE_WORKSPACE" ]; then
    printf '%s\n' "$FDE_WORKSPACE"
  else
    printf 'Configured workspace unavailable: %s. Resolve before continuing.\n' "$FDE_WORKSPACE"
  fi
elif [ -d "$inside" ] && [ -d "$sibling" ]; then
  printf 'Ambiguous workspace. Ask which to use: %s or %s\n' "$inside" "$sibling"
elif [ -d "$inside" ]; then
  printf '%s\n' "$inside"
elif [ -d "$sibling" ]; then
  printf '%s\n' "$sibling"
else
  printf '%s\n' 'No workspace found. Agree a location in step 6.'
fi
```

This snippet only lists candidates; once the user confirms a new location (including a newly agreed `FDE_WORKSPACE` path), `fde-orient` is the one skill permitted to initialize it in Step 6. Resolve ambiguity before reading any charter, verify **Repository** and **Location**, and never scan unrelated sibling engagements. If a charter exists, confirm whether to **continue** or **re-orient** (mark the old charter `status: deprecated` with `superseded_by`).

### 2. Infer before you ask

Inspect the repo first so you never ask questions the filesystem answers:

```bash
pwd && ls -a && git remote 2>/dev/null && git log --oneline -10 2>/dev/null
```

Read project instructions (`AGENTS.md`, `CLAUDE.md`), `README`, `CONTRIBUTING`, and top docs. Note stack (`../_shared/stack-detection.md`), size, and commit activity.

### 3. Ask only the gaps (one batch) & separate stated ask from real problem

Skip anything already answered and batch remaining gaps: (1) exact stated ask (redacting restricted details), (2) requester vs actual sponsor, (3) real timing driver (regulation/contract/freeze), (4) observable definition of done and explicit **non-goals**, (5) current access (`access-and-onboarding`), (6) prior attempts/history, and (7) **data & AI handling policy** (what customer data, PII, or code may touch models or leave the environment).

Flag stated ask vs suspected real problem in one sentence — do **not** run `requirements-to-spec` here. Sequence `workflow-discovery`, `use-case-selection`, `outcome-measurement`, or `adoption-plan` only when the process, priority, baseline, or end-user rollout is unclear.

### 4. Classify the archetype and route only installed skills

Check the active catalog (including any `fde-` namespace). The **8 Starter skills** are: `fde-orient`, `context-strategy`, `repo-recon`, `requirements-to-spec`, `feasibility-probe`, `trace-the-flow`, `blast-radius`, `stakeholder-brief`. For missing core/pack steps, name the pack to install and substitute the nearest installed core skill rather than inventing a procedure.

| Archetype | Pack(s) | Characteristic path |
|---|---|---|
| **Brownfield enhancement** | core | `repo-recon` -> `requirements-to-spec` -> `feasibility-probe` -> `trace-the-flow` -> `blast-radius` -> `characterization-tests` -> `safe-change` -> `verification-plan` -> `deploy-runbook` -> `release-readiness` |
| **Greenfield in existing org** | core | `repo-recon` *(platform)* -> `requirements-to-spec` -> `nfr-baseline` -> `security-architecture-review` -> `solution-design` -> `verification-plan` -> `deploy-runbook` |
| **Integration** | `fde-platform` | `customer-environment-audit` -> `repo-recon` -> `requirements-to-spec` -> `nfr-baseline` -> `auth-and-identity-integration` -> `contract-design` -> `integration-adapter` -> `verification-plan` -> `release-readiness` |
| **Migration / replatform** | `fde-migration` + `fde-data` + `fde-operate` | `repo-recon` -> `data-archaeology` -> `business-rule-extraction` -> `solution-design` -> `refactor-seams` -> `historical-data-migration` -> `data-reconciliation` -> `cutover-plan` -> `post-deploy-watch` |
| **Rescue / stabilization** | `fde-operate` | `incident-triage` -> `post-incident-review` -> `repo-recon` -> `ci-forensics` -> `observability-gap` -> `verification-plan` -> `delivery-plan` |
| **Assessment / Spike** | core | `repo-recon` -> `requirements-to-spec` -> `feasibility-probe` -> `blast-radius` -> `stakeholder-brief` |
| **Version / EOL upgrade** | `fde-migration` | `repo-recon` -> `dependency-upgrade` -> `blast-radius` -> `characterization-tests` -> `verification-plan` -> `deploy-runbook` |
| **Data / analytics** | `fde-data` | `repo-recon` -> `data-archaeology` -> `data-readiness` -> `semantic-modeling` -> `data-pipeline-work` -> `data-reconciliation` -> `test-data-strategy` -> `release-readiness` |
| **COTS / package** | `fde-platform` | `repo-recon` -> `requirements-to-spec` -> `cots-configuration` -> `change-control-navigation` -> `cutover-plan` |
| **Decommission** | `fde-migration` | `repo-recon` -> `blast-radius` -> `decommission-plan` |
| **Regulatory / audit-driven** | core | `requirements-to-spec` -> `feasibility-probe` -> `nfr-baseline` -> `security-compliance-check` -> `change-control-navigation` -> `release-readiness` |
| **Open opportunity** | core | `workflow-discovery` -> `use-case-selection` -> `outcome-measurement` -> `requirements-to-spec` -> `feasibility-probe` |
| **AI workflow / agent** | `fde-ai` | `ai-workflow-design` -> `requirements-to-spec` -> `feasibility-probe` -> `solution-design` -> `ai-economics-and-latency` -> `ai-evaluation` -> `ai-red-teaming-and-guardrails` -> `agent-action-safety` -> `verification-plan` -> `release-readiness` |
| **Customer prototype / pilot** | `fde-engage` | `discovery-workshop` -> `rapid-prototype` -> `customer-demo` -> `prototype-to-production` -> `pilot-design-and-graduation` |
| **Product / repeat deploy** | `fde-product` | `field-to-product` / `reusable-pattern-extraction` / `deployment-replication` -> `customization-boundary` |

**Supporting skills (insert whenever triggered):**
- **Core:** `access-and-onboarding` (usually step 1), `context-strategy` (large repos >500 files), `env-bootstrap` (before running/testing), `ownership-map` & `knowledge-interview` (missing owners/tribal context), `git-archaeology` (odd load-bearing code), `estimation` & `delivery-plan` (after feasibility), `nfr-validation` (verify NFRs before release), `security-architecture-review` (pre-build threat/data-flow), `business-rule-extraction` (legacy rules), `enablement-handoff` (from midpoint), `handover-pack` (2 weeks before close), `escalation-and-renegotiation` (early slips/blockers).
- **Optional packs:** `fde-ai` (`rag-engineering`, `prompt-engineering`, `agent-design`, `human-in-the-loop`, `ai-failure-analysis`); `fde-data` (`db-change-management` for large-table locks); `fde-operate` (`observability-gap`, `post-incident-review`). If no archetype fits, say so explicitly and compose from evidence, blast radius, durable artifacts, and rollback-first principles.

### 5. Settle the workspace, initialize OKF v0.3, sequence 3–5 skills, and STOP

Agree **location** (`.fde/`, `../<repo>-fde/`, non-dot catalog path like `docs/fde/`, or confirmed `FDE_WORKSPACE`) and **committed vs ignored**. Create the workspace, write `00-engagement.md`, initialize OKF `index.md` and `log.md` (`python3 /path/to/forward-deployed-engineer/scripts/fde-okf.py init <workspace> --title "<Engagement>"`), and initialize `STATUS.md` (`../_shared/status-template.md`) for multi-session work.

Sequence **only the next 3–5 installed skills** (with `access-and-onboarding` first in core unless access is already verified). Name any missing optional pack without installing tools automatically.

**Stop** once the charter (`00-engagement.md`), `index.md`, `log.md`, and `STATUS.md` (if multi-session) are written (or returned as an unsaved draft if writes are unavailable) and the 3–5 step sequence is confirmed. Do not execute `repo-recon`, `requirements-to-spec`, or other downstream skills inside `fde-orient`.

## Output template

Write to `<workspace>/00-engagement.md`:

````markdown
---
type: Engagement Charter
title: Engagement charter — <engagement>
description: Engagement scope, real problem, non-goals, data/AI policy, archetype, constraints, and next 3-5 skills.
tags: [charter, orientation, governance]
status: draft
generated:
  by: fde-skills/fde-orient
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: repo-check
    resource: "git log --oneline -10 & README.md"
    title: Initial repository inspection
  - id: kickoff
    resource: "Kickoff brief with Delivery Sponsor (2026-03-02)"
    title: Stated ask and constraints
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA>
x-fde-confidence: "Repo stack confirmed; sponsor DoD and freeze dates inferred pending kickoff sign-off"
x-fde-owner: "team:fde-delivery"
x-fde-skill: fde-orient
---

# Engagement charter — <engagement>

## Executive verdict
**Archetype:** Brownfield enhancement (`core` + `fde-data` recommended) `[confirmed]`[^repo-check]. Stated ask is multi-currency refunds; real problem is manual FX desk bottlenecks causing 48h settlement delays `[inferred]`[^kickoff]. Immediate priority is access (`00b-access.md`) and codebase mapping.

## Workspace & governance
- **Repository:** `<org>/<repo>` (or `no repository yet`) · **Location:** `.fde/` · **VCS:** ignored (agreed 2026-03-02)
- **Working guide:** `./repo-guide.md` · **OKF bundle:** initialized (`index.md`, `log.md`, `STATUS.md`)
- **Packs needed:** `core` (installed); recommend `+ fde-data` for `db-change-management`
- **Allowed actions & stop point:** Read-only recon and workspace drafts; external sends and repo edits require explicit authorization.

## The ask, real problem, non-goals & definition of done
- **Stated ask:** Add EUR/GBP refund support to `billing-service` (requested by Eng Lead `team:payments-eng`; sponsor: VP Payments `team:sponsor`).
- **Real problem:** FX refunds require manual spreadsheet calculations and miss 24h SLA `[inferred]`[^kickoff].
- **Non-goals:** Replacing the core ledger, adding non-EU currencies, or rewriting nightly FinOps batch jobs.
- **Definition of done:** Automated EUR/GBP refunds live behind flag with zero settlement variance over 2 pilot weeks (`[unverified]` — sponsor to confirm).

## Data & AI handling policy
- No raw production PII, cardholder data, or secrets in workspace artifacts or prompts; use synthetic fixtures (`test-data-strategy`) and approved model gateway only.

## Constraints & stakeholders
| Constraint / Role | Detail / Interest | Source / Confidence |
|---|---|---|
| Target window | Quarter-end close freeze late March | `[inferred]`[^kickoff] |
| Compliance | SOX audit trail + SoD deployers | `[confirmed]`[^kickoff] |
| Delivery Sponsor (`team:sponsor`) | Consulted/approver on scope & DoD | Kickoff |
| Eng Lead (`team:payments-eng`) | Consulted on architecture & reviews | Kickoff |

## History
Prior attempt in Q4 stalled on unverified FinOps ETL schema coupling `[inferred]`[^kickoff].

## Planned sequence (next 3–5 installed skills)
1. `access-and-onboarding` — front-load DB/PAM/egress lead times
2. `context-strategy` — set exploration budget (repo >500 files)
3. `repo-recon` — map `billing-service` boundaries and integration surface
4. `requirements-to-spec` — convert stated ask into testable acceptance criteria

## Gaps and unknowns
- Sponsor sign-off on exact DoD thresholds and Q2 freeze dates is `[unverified]` — owner: Delivery Sponsor (`team:sponsor`).
- Whether `fde-data` pack can be enabled for `db-change-management` is `[unverified]`.

## Related concepts
- [Workspace index](./index.md)
- [Access register](./00b-access.md)
````

## Common traps

- **Running `requirements-to-spec` or `repo-recon` inside `fde-orient`** instead of stopping cleanly after the charter.
- **Sequencing uninstalled pack skills** without naming the missing pack and core fallback.
- **Mistaking a rescue for an enhancement** or **omitting Non-Goals and Data/AI Handling Policy**.
