# Workspace conventions

How FDE skills store artifacts and read each other's output.

## Authority and communication

Prepare drafts by default. Send, publish, schedule, submit or trigger a live action only when the user has explicitly authorized that action and its intended audience or target, within applicable team controls. Keep drafts separate from confirmations. An agent may recommend release. The designated release authority decides.

## Locating the workspace

The workspace path is recorded in the engagement charter and **read from there, never hardcoded**. Some organizations will not accept a new top-level directory in their repository, so the workspace may live outside the checkout.

**Step 0 of every skill after `fde-orient`:** resolve the path, then read and write only there.

1. Use a nonempty `FDE_WORKSPACE` when explicitly set. An unavailable location blocks fallback. Only `fde-orient` may initialize an agreed new location.
2. Otherwise check **only** `.fde/` at the repository root and the exact sibling `../<repo-name>-fde/`. Never enumerate other engagements. If both exist, ask which one to use before reading either charter.
3. Check the chosen `00-engagement.md` for the repository identifier and workspace Location. Resolve relative charter paths from the repository root. Confirm mismatches, moved checkouts and ambiguous legacy charters before following a pointer or writing. Use approved project identifiers, never raw remote URLs. An agreed external location outside these two paths needs an explicit setting or user direction.
4. If neither exists, agree a location with `fde-orient`. Record it and the decision to commit or ignore artifacts in the charter.

`<workspace>` means the resolved path. During an active incident, follow the temporary note exception in `incident-triage`. Optional packs use these same rules even without core installed.

## Session handoff

For multi-session work use `STATUS.md` in the agreed workspace if notes are permitted. Reuse the existing status record or team equivalent. See `status-template.md` beside this file. When a decision, blocker or handoff changes, refresh links to the charter, guide and current evidence. Record the next authorized action and stop condition. Preserve unrelated notes and decision history. On resumption, verify project identity and revision first. If status conflicts with evidence, flag it as stale and consult the source before acting.

### Layout (OKF v0.3 Bundle)

The resolved workspace (`<workspace>/`) is structured as an **Open Knowledge Format (OKF) v0.3** knowledge bundle — readable directly by humans in Markdown and parseable by OKF consumers, graph viewers, and coding agents. See `okf-conventions.md` beside this file for the full schema, governed `type:` vocabulary, richness standards, and `Attested Computation` pattern.

- `index.md` carries bundle-level OKF v0.3 metadata (`okf_version: "0.3"`, `title`, `description`, `license`) and progressive-disclosure links (regenerated with `scripts/fde-okf.py index <workspace> --write`).
- `log.md` records chronological engagement updates (`## YYYY-MM-DD`, no frontmatter).
- `STATUS.md` and `repo-guide.md` intentionally omit `type:` in frontmatter so OKF v0.3 consumers skip them cleanly as working notes (§3.2).
- **Dot-directory note:** OKF v0.3 skips dot-prefixed directories when scanning a *parent* tree. Treating `.fde/` itself as the bundle root works directly; when mounting a repo into an org-wide OKF catalog, agree on a non-dot workspace path (e.g., `docs/fde/`) in `fde-orient`.

```
.fde/
├── index.md                      # OKF v0.3 bundle manifest & progressive-disclosure index
├── log.md                        # Chronological engagement update log (no frontmatter)
├── STATUS.md                     # Working session handoff note (non-concept)
├── repo-guide.md                 # Portable working guide when no project guide exists (non-concept)
├── 00-engagement.md              # Charter: archetype, stakeholders, goal, constraints, workspace decisions
├── 00b-access.md                 # Access register and critical path
├── 00c-context.md                # Scale, working set, what was delegated
├── 01-environment.md             # Local build, test, run — including workarounds
├── 02-system-map.md              # Codebase cartography
├── 02b-ownership.md              # Who owns what, who decides
├── 02c-environment-topology.md   # Customer VPC, egress, IAM, quotas, runtime topology (fde-platform)
├── 03-requirements.md            # Testable spec with acceptance criteria
├── 03b-nfrs.md                   # Measurable non-functionals
├── 03c-test-data.md              # Permitted data, generator, what it does not represent
├── 03d-security-architecture.md  # Pre-build ARB data-flow & lightweight threat model
├── 04-feasibility.md             # Requirements grounded in real code
├── 05-delivery-plan.md           # Risk-ordered sequence
├── 05b-estimate.md               # Ranges, assumptions, effort vs elapsed
├── 05c-upgrade-matrix.md         # EOL / major-version compatibility (fde-migration)
├── 05d-cots-assessment.md        # Vendor-platform tiers and upgrade risk (fde-platform)
├── 06-blast-radius-<change>.md
├── 06b-change-log.md
├── 07-verification.md            # Criteria → evidence, and the gap list
├── 07b-ci-notes.md               # Pipeline failure class and verification impact (fde-operate)
├── 07c-observability.md          # Gaps closed after an incident or pre-release (fde-operate)
├── 08-release-readiness.md       # Go/no-go position
├── 08b-change-control.md         # Gates, freezes, backwards schedule
├── 09-handover.md
├── 09b-enablement.md             # Capability checklist; not a second handover
├── discovery/   workflow-<name>.md, opportunities.md
├── outcomes/    <initiative>.md  # Original business baseline plus dated readouts
├── adoption/    <initiative>.md  # End-user pilot, support, fallback, observed use
├── product/     pattern-<name>.md, boundary-<name>.md, replication-<target>.md, feedback-<topic>.md (fde-product)
├── ai/          evaluation-<workflow>.md, action-safety-<workflow>.md, workflow-<name>.md,
│                retrieval-<name>.md, prompt-<name>.md, agent-<name>.md, review-<name>.md,
│                failure-<name>.md, economics-<workflow>.md, guardrails-<workflow>.md (fde-ai)
├── engage/      workshop-<topic>.md, prototype-<name>.md, demo-<name>.md, transition-<name>.md, pilot-<name>.md (fde-engage)
├── data/        readiness-<use-case>.md, semantics-<domain>.md, reconciliation-<name>.md, migration-<name>.md (fde-data)
├── adr/         NNNN-<slug>.md, NNNN-identity-<system>.md
├── traces/      <flow>.md, data-model-<area>.md, pipeline-<name>.md, why-<symbol>.md, <external-system>.md, rules-<domain>.md
├── runbooks/    deploy-<svc>.md, cutover-<name>.md, decommission-<system>.md
├── incidents/   <date>-<slug>.md, <date>-<slug>-postmortem.md
├── interviews/  <date>-<role-or-topic>.md
├── briefs/      <date>-<topic>.md
└── references/  Deterministic attesters, verification SQL/scripts, and external snapshots
```

Numbering gives whoever inherits the workspace a reading order. It is not a workflow gate — engagements skip and loop, and a workspace with gaps is normal and honest.

<a id="artifact-header"></a>

## Artifact Header (OKF v0.3 Frontmatter)

Every FDE concept artifact opens with valid OKF v0.3 YAML frontmatter (see `okf-conventions.md` for governed `type:` values, trust tiers, and richness guidelines):

```yaml
---
type: <Governed FDE Type>
title: <Artifact title>
description: <One-sentence routing summary for index.md and search>
tags: [<domain>, <topic>]
status: draft # draft | reviewed | stable | live | rehearsed | approved | deprecated
# superseded_by: ./replacement.md      # set when status: deprecated
# stale_after: "2027-01-15T00:00:00Z"  # set only when a review/expiry date is known
generated:
  by: fde-skills/<skill-name>
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
# verified:
#   - by: "human:<approved-reviewer-id>"
#     at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: <short-slug>
    resource: <relative-path, /bundle-path, URL, or scope descriptor>
    title: <Human label>
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA> # or "no repository yet"
x-fde-confidence: "<one line — what here is confirmed vs inferred vs unverified>"
x-fde-owner: "team:<role>"
x-fde-skill: <skill-name>
---
```

**Source revision matters more than it looks.** An artifact full of precise `path:line` citations against an unrecorded revision is actively misleading once the code moves: the reader trusts the precision and the lines have shifted. The SHA lets `scripts/fde-okf.py validate` and future readers detect drift immediately.

**Lifecycle & supersession (`status` + `superseded_by`)** prevent a later reader or agent from acting on stale conclusions. When replacing a document, set `status: deprecated` and `superseded_by: <relative-path>` on the old file.

For work with no source repository, write `"no repository yet"` in `x-fde-source-revision`. Appended sections inherit the enclosing frontmatter, update `generated.at` and `sources`, and include their own date and revision heading where evidence changes. Create a missing destination with valid OKF v0.3 frontmatter before appending. On a rerun, preserve unknown `x-*` keys and other skills' appended sections (never overwrite an NFR or security appendix while regenerating the enclosing assessment).

## Composition

Skills read upstream artifacts rather than re-deriving context. Declared dependencies (each skill's Prerequisites section is authoritative if they disagree):

| Skill | Reads |
|---|---|
| `access-and-onboarding` | `00-engagement.md`, `02b-ownership.md` *(optional)* |
| `context-strategy` | `00-engagement.md` *(optional)* |
| `env-bootstrap` | `00-engagement.md`, `00b-access.md` |
| `repo-recon` | `00-engagement.md`, `00c-context.md` / `01-environment.md` *(optional)* |
| `ownership-map` | `00-engagement.md`, `02-system-map.md` *(optional)* |
| `knowledge-interview` | unverified gaps in existing artifacts, `02b-ownership.md` |
| `workflow-discovery` | `00-engagement.md` *(optional)*; approved cases/participant observations |
| `use-case-selection` | `00-engagement.md`, `discovery/workflow-*.md` *(optional)* |
| `requirements-to-spec` | `00-engagement.md`, `discovery/*`, `outcomes/*` *(optional)* |
| `nfr-baseline` | `03-requirements.md`, `02-system-map.md` |
| `test-data-strategy` | `00-engagement.md`, `03-requirements.md`, `03b-nfrs.md` *(optional)* |
| `security-architecture-review` | `00-engagement.md`, `02-system-map.md` / `02c-environment-topology.md`, `03-requirements.md`, `03b-nfrs.md` |
| `feasibility-probe` | `02-system-map.md`, `03-requirements.md` |
| `trace-the-flow` | `02-system-map.md` *(optional)*, `04-feasibility.md` *(optional)* |
| `git-archaeology` | target symbol/file in repo, `traces/*` *(optional)* |
| `blast-radius` | `02-system-map.md`, `04-feasibility.md` |
| `solution-design` | `03-requirements.md`, `04-feasibility.md`, `03b-nfrs.md` / `02b-ownership.md` *(optional)* |
| `estimation` | `04-feasibility.md`, `06-blast-radius-*.md`, `00b-access.md`, `02b-ownership.md`, `08b-change-control.md` / `03c-test-data.md` / `01-environment.md` *(optional)* |
| `delivery-plan` | `04-feasibility.md`, `05b-estimate.md`, `06-blast-radius-*.md`, `00b-access.md`, `08b-change-control.md`, `engage/transition-*.md` *(optional)* |
| `change-control-navigation` | `00-engagement.md`, `02b-ownership.md`, `06-blast-radius-*.md` *(optional)* |
| `characterization-tests` | `01-environment.md`, `04-feasibility.md`, `03c-test-data.md` *(optional)* |
| `safe-change` | `04-feasibility.md`, `06-blast-radius-*.md`, `01-environment.md`, `03-requirements.md` |
| `verification-plan` | `03-requirements.md`, `03b-nfrs.md`, `03c-test-data.md`, `06-blast-radius-*.md`, `06b-change-log.md` |
| `nfr-validation` | `03b-nfrs.md`, `03c-test-data.md` *(optional)*, `07-verification.md` |
| `security-compliance-check` | `03b-nfrs.md`, `03d-security-architecture.md` *(optional)*, `06-blast-radius-*.md`, `06b-change-log.md` |
| `deploy-runbook` | `06-blast-radius-*.md`, `07-verification.md`, `01-environment.md`, `08b-change-control.md` |
| `release-readiness` | `03-requirements.md`, `03b-nfrs.md`, `03c-test-data.md`, `06-blast-radius-*.md`, `06b-change-log.md`, `07-verification.md`, `08b-change-control.md`, `runbooks/deploy-*.md`, `ai/evaluation-*.md` & `ai/action-safety-*.md` *(when AI)* |
| `incident-triage` | `02-system-map.md`, `runbooks/deploy-*.md` *(optional; never blocks triage)* |
| `stakeholder-brief` | latest phase artifacts and open decisions |
| `escalation-and-renegotiation` | `00-engagement.md`, `04-feasibility.md`, `05b-estimate.md`, `00b-access.md` |
| `outcome-measurement` | `00-engagement.md`, `discovery/workflow-*.md` *(optional)*; preserves original baseline |
| `adoption-plan` | `discovery/workflow-*.md`, `03-requirements.md`, `outcomes/<initiative>.md`, `07-verification.md` *(optional)* |
| `handover-pack` | the workspace as a whole (`00b-access.md`, `index.md`, `STATUS.md`, runbooks, ADRs, open risks) |
| `enablement-handoff` | `02b-ownership.md`, runbooks, `01-environment.md` — not `09-handover.md` |
| `fde-data` skills | `data-archaeology`, `data-pipeline-work`, `db-change-management`, `data-readiness`, `semantic-modeling`, `data-reconciliation`, `historical-data-migration` |
| `fde-migration` skills | `cutover-plan`, `decommission-plan`, `dependency-upgrade`, `refactor-seams`, `business-rule-extraction` |
| `fde-platform` skills | `customer-environment-audit`, `auth-and-identity-integration`, `contract-design`, `cots-configuration`, `integration-adapter` |
| `fde-operate` skills | `ci-forensics`, `observability-gap`, `post-deploy-watch`, `post-incident-review` |
| `fde-ai` skills | `ai-workflow-design`, `rag-engineering`, `prompt-engineering`, `agent-design`, `human-in-the-loop`, `ai-evaluation`, `agent-action-safety`, `ai-failure-analysis`, `ai-economics-and-latency`, `ai-red-teaming-and-guardrails` |
| `fde-engage` skills | `discovery-workshop`, `rapid-prototype`, `customer-demo`, `prototype-to-production`, `pilot-design-and-graduation` |
| `fde-product` skills | `field-to-product`, `customization-boundary`, `reusable-pattern-extraction`, `deployment-replication` |

### Optional pack handoffs

Use the relevant records when available. These are conditional routes, never a requirement to install every pack.

- `fde-engage` — `discovery-workshop` hands confirmed decisions to `requirements-to-spec`; `pilot-design-and-graduation` defines pilot exit gates; `rapid-prototype` feeds its Shortcuts Register into `prototype-to-production`, which feeds `delivery-plan`; `customer-demo` records what was shown and decided.
- `fde-data` — `semantic-modeling` records agreed grain, keys, and temporal rules; `data-readiness` checks permitted use and coverage; `historical-data-migration` and `data-reconciliation` validate legacy loads and tie-outs.
- `fde-platform` — `customer-environment-audit` maps VPC/egress/IAM/quotas early; `auth-and-identity-integration` designs SSO/SCIM/RBAC; `contract-design`, `integration-adapter`, and `cots-configuration` handle interfaces and vendor platforms.
- `fde-ai` — `ai-workflow-design` allocates steps and links `ai-economics-and-latency` for cost/latency bounds; `rag-engineering`, `prompt-engineering`, `agent-design`, and `human-in-the-loop` build components; `ai-evaluation`, `agent-action-safety`, and `ai-red-teaming-and-guardrails` test quality and security; `ai-failure-analysis` isolates regressions.
- `fde-product` — `customization-boundary` separates core vs local responsibility; `reusable-pattern-extraction` builds clean-room shared assets; `field-to-product` pitches core product changes; `deployment-replication` rolls out to additional sites.
- `fde-operate` — `ci-forensics` diagnoses build/test pipelines; `observability-gap` closes telemetry gaps; `post-deploy-watch` runs the post-release window; `post-incident-review` produces blameless postmortems and customer RFOs.

### When an upstream artifact is missing

Say which one, and offer to run the skill that produces it. Do **not** silently reconstruct it inline — that produces an unrecorded, uncited version of an artifact that should have been durable, and the next skill will re-derive it again.

The exception is a deliberately narrow engagement. If the user is doing a one-hour spike, running the full chain is wrong. Note the missing input in `x-fde-confidence` and continue:

> `x-fde-confidence: "No blast-radius analysis was run — impact assessment here is [inferred] from the system map only."`

That is an honest, useful artifact. A confident one that hides the gap is not.

## Naming

- Slugs are kebab-case: `06-blast-radius-payment-retry.md`
- ADRs are zero-padded and sequential: `adr/0004-event-schema-versioning.md`
- Traces are named for the business operation, not the code: `traces/customer-places-order.md`, not `traces/OrderController.md`
- Intent recovered from history: `traces/why-<symbol>.md`
- Incidents lead with the date: `incidents/2026-03-14-payment-timeouts.md` and `incidents/2026-03-14-payment-timeouts-postmortem.md`
- Briefs and interviews lead with the date: `briefs/2026-03-26-feasibility.md`, `interviews/2026-03-14-platform-lead.md`

Business-language names matter for traces specifically. The class name is what *you* found; the operation name is what the *stakeholder* will search for.

## What never goes in the workspace

The workspace is likely to be committed, shared, or left behind. It must be safe on all three counts.

- Secrets, credentials, tokens, connection strings — reference where they live, never the value
- Customer or employee personal data, including in examples and logs. Default to team roles (`team:platform-ops`), approved directory/ticket reviewer IDs (`human:rev-sec-412`), approved group channels, and reference IDs in every template, including interviews, citations, and ownership tables. Use synthetic values for examples and label them. Keep personal contact details in the approved directory.
- Internal hostnames and IPs where the organization treats them as sensitive — check, don't assume
- Anything a named individual said in confidence. `ownership-map` and `knowledge-interview` record facts and decision rights, not opinions about colleagues.

The last one is worth a moment. An FDE hears a lot of candid commentary about other teams. None of it belongs in a durable document that outlives the engagement.
