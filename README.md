# Forward Deployed Engineer Skills & Playbooks

**[Start here](START-HERE.md)** · [Practice offline](examples/README.md) · [Start a customer engagement](playbooks/new-engagement.md) · [Find a skill](docs/skill-selector.md) · [Set up an agent](docs/agent-setup.md)

A forward deployed engineer (FDE) works with customers to understand a problem, deliver a change and measure its effect. This toolkit provides 75 agent skills across eight packs and thirteen [engagement playbooks](playbooks/README.md), outputting rich **Open Knowledge Format (OKF) v0.3** workspace bundles.

**New to the role?** Investigate a [billing application](examples/billing-refunds/README.md) whose existing test passes. Trace a refund, prepare a recommendation for the delivery lead and compare it with a worked example. No customer access, paid API or agent account is needed.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
![Skills](https://img.shields.io/badge/skills-75-blue)
![Packs](https://img.shields.io/badge/packs-8-blue)
![Format](https://img.shields.io/badge/format-OKF_v0.3-green)

## Quick start

Run these in a terminal with Python 3.10 or later. If you already have this checkout, start in its root and run the last command.

```bash
git clone https://github.com/rpraharaj/forward-deployed-engineer.git
cd forward-deployed-engineer
python3 scripts/setup.py
```

Choose a disposable exercise or an existing project. Review the preview before accepting. Open the **working project** in your agent. Keep the library separate. Project skill copies and engagement notes may appear in Git. Agree how to store each before writing. [Manual mode](docs/agent-setup.md#manual-use) keeps the skills in the checkout.

For a customer project, start with this in Codex chat after setup.

```text
$fde-orient Help me scope the customer's request before estimating it.
Read existing instructions. Confirm the goal, access, workspace and who
can make the decision. Draft a charter only. No application edits or sends.
```

Review the charter before requesting `repo-recon`. [Compare a real Codex map](#real-codex-output-map-a-small-python-repository). If you have no code yet, [prepare for the kickoff](playbooks/new-engagement.md). For an active incident start with [production rescue](playbooks/production-rescue.md).

[First day](guides/first-day.md) · [First week](guides/first-week.md) · [First month](guides/first-30-days.md) · [Human and agent responsibilities](guides/human-agent-responsibilities.md) · [Glossary](docs/glossary.md)

For scripted installation use [profiles and naming](docs/integrations.md#profiles-and-naming). See the [integration guide](docs/integrations.md) for the Agent Skills format, plugins and host limitations.

## How to use the skills

1. **Open the working project.** Start the agent in the customer/application repository where you installed the skills. The library checkout supplies instructions; your working project supplies the system to investigate.
2. **Choose a starting point.** Use `fde-orient` for an unclear engagement, `repo-recon` for an unfamiliar codebase with an existing charter, or the [skill reference](USAGE.md#skill-reference) for a specific task. Describe the situation naturally, or explicitly select a skill. In Codex, type `$skill-name` in the conversation; this is not a shell command.
3. **Supply the goal and boundaries.** State what you need, what evidence and access are available, what actions are allowed, and what is out of scope. Point to existing notes. Agree the workspace location and whether its artifacts should be committed or ignored.
4. **Review the artifact.** Check source citations, assumptions, unverified claims, and owner questions. A draft plan or an unrun check must remain labelled that way.
5. **Continue or resume from the files.** Choose the next skill for the unresolved question. In a fresh session, explicitly read the charter, working guide, and relevant artifacts before continuing.

For a reproducible [refund walkthrough](START-HERE.md#try-a-billing-assessment), follow the exercise through a customer decision and local verification. See [USAGE.md](USAGE.md) for the full catalog, workspace rules and session handoffs.

<a id="whats-in-the-box"></a>

### Real Codex output: map a small Python repository

See the [Parcel Desk system map](eval/portability-trials/codex-2026-10-27/existing-working-guide/.fde/02-system-map.md) for the actual output of a native Codex CLI trial using `context-strategy` and `repo-recon` on a small synthetic Python/SQLite project. It traces the CLI entry point to the SQLite query, cites the source, and separates what the run checked from what it didn't.

The run exercised CLI help and passed one unit test. It did not verify installation as a package, output against a populated database, or CI. This is a worked example, not a benchmark or a comparison against a run without the skills. See the [validation notes](VALIDATION.md#run-17--agent-neutral-procedures-and-native-codex-trials) for the setup and scope.

## FDE skill packs

Install core for the general delivery lifecycle and add the packs relevant to the engagement. The pack folders are the canonical source; integrations use the same instructions.

| Pack | Skills | Supports |
|---|---:|---|
| [fde-core](fde-core/skills) | 35 | Orientation, discovery, requirements, comprehension, pre-build security architecture, design, safe changes, verification, release, outcomes, adoption, and handover |
| [fde-data](fde-data/skills) | 7 | Data readiness, business semantics, archaeology, pipelines, database changes, formal reconciliation, and historical migration |
| [fde-migration](fde-migration/skills) | 5 | Dependency upgrades, refactoring seams, cutover, decommissioning, and legacy business-rule extraction |
| [fde-platform](fde-platform/skills) | 5 | Customer VPC/environment audit, SSO/SCIM/RBAC identity integration, enterprise integration, contracts, and vendor platforms |
| [fde-operate](fde-operate/skills) | 4 | CI/CD forensics, observability, post-deployment watch, and blameless postmortems / customer RFOs |
| [fde-product](fde-product/skills) | 4 | Product feedback, reusable patterns, customization boundaries and repeat deployments |
| [fde-ai](fde-ai/skills) | 10 | AI workflow design, economics/latency, retrieval, prompts, agents, human review, evaluation, action controls, red-teaming/guardrails, and failure analysis |
| [fde-engage](fde-engage/skills) | 5 | Workshops, executable prototypes, customer demos, pilot design/graduation, and production transition |

Browse the [full skill catalog and engagement workflows](USAGE.md). A small, clear engineering task does not need every stage below.

| FDE responsibility | Representative skills | Example artifact |
|---|---|---|
| Understand the customer problem | `workflow-discovery`, `use-case-selection` | Workflow map and opportunity comparison |
| Learn an unfamiliar system & environment | `context-strategy`, `repo-recon`, `customer-environment-audit`, `trace-the-flow` | System map, topology audit, and working guide |
| Scope, secure and design the work | `requirements-to-spec`, `security-architecture-review`, `feasibility-probe`, `solution-design` | Acceptance criteria, ARB threat pack, feasibility evidence, ADR |
| Implement and integrate safely | `safe-change`, `auth-and-identity-integration`, `integration-adapter`, `db-change-management` | Change evidence, identity ADR, and migration plan |
| Verify, reconcile and release | `verification-plan`, `data-reconciliation`, `release-readiness`, `deploy-runbook` | Verification record, audit tie-out, and rollback procedure |
| Evaluate & secure AI behavior | `ai-economics-and-latency`, `ai-evaluation`, `agent-action-safety`, `ai-red-teaming-and-guardrails` | Cost/latency model, quality gates, and guardrail/executor evidence |
| Support sustained use | `pilot-design-and-graduation`, `adoption-plan`, `outcome-measurement`, `post-incident-review`, `handover-pack` | Pilot charter, outcome readout, postmortem/RFO, and handover |

## Choose an assignment

| Start with | Your first deliverable |
|---|---|
| [Customer discovery](playbooks/new-engagement.md) | Agreed scope and access questions |
| [Customer VPC deployment](playbooks/vpc-deployment.md) | Environment topology, ARB threat pack and SSO/SCIM plan |
| [A working demo](playbooks/rapid-prototype.md) | A reproducible slice and a pilot decision |
| [Pilot to production](playbooks/pilot-to-production.md) | Bounded pilot charter, graduation gates and hardening plan |
| [AI workflow](playbooks/ai-solution-delivery.md) | Evaluation criteria, guardrails and cases for human review |
| [Enterprise integration](playbooks/enterprise-integration.md) | Contract, retry behavior and reconciliation |
| [Low adoption](playbooks/adoption.md) | Workflow gaps and an outcome baseline |
| [All thirteen playbooks](playbooks/README.md) | Human decisions, agent requests and stop conditions |

The [complete usage guide](USAGE.md#workflows-by-engagement-type) covers 17 engagement types. For a hands-on trial use the [support assistant](examples/ai-support-assistant/README.md) or [order synchronization](examples/enterprise-integration/README.md) exercises.

## How the skills work

- **Rich OKF v0.3 artifacts survive the conversation.** Skills write to a resolved engagement workspace (`.fde/` by default, `FDE_WORKSPACE`, or a non-dot bundle path like `docs/fde/` recorded in the charter) using **OKF v0.3 YAML frontmatter** (`type`, `sources`, `generated`, `verified`, `status`, `superseded_by`, `stale_after`, `x-fde-*`), structured tables, Mermaid diagrams, and `index.md`/`log.md` progressive disclosure. Validate and refresh bundles with `python3 scripts/fde-okf.py validate <workspace>` and `index <workspace> --write`.
- **Claims carry evidence.** Cite source locations or command results (`[^id]` footnotes) and label `[confirmed]`, `[inferred]`, and `[unverified]`. An empty search is a coverage limit, not proof of absence.
- **Context is portable.** Preserve the team's existing working guide, such as `AGENTS.md`, `CLAUDE.md`, or another designated file. When none exists, use `<workspace>/repo-guide.md`. Record and read the guide explicitly; automatic loading is host-specific.
- **Tools are capabilities, not prerequisites to invent.** Use local files, Git, and a shell where the task needs them. Network integrations, subagents, and built-in review commands are optional. Skills do not grant new permissions or replace organizational controls.

Read the [portfolio design and artifact conventions](DESIGN.md) for the reasoning behind these choices.

<a id="validated-not-vibed"></a>

## Testing and limitations

[Onboarding checks](VALIDATION.md#run-20--practical-onboarding) cover the three offline exercises and the guided setup. The [completed billing example](examples/billing-refunds/sample/STATUS.md) shows how to resume from files. The [first-run review](guides/first-run-review.md) describes how to test the experience with a new reader.

The portfolio has been exercised against unfamiliar Rust, .NET, Java/XML, Elixir/Phoenix, and COBOL/CICS/JCL systems, plus a generated OpenAPI client. Those runs exposed assumptions about languages, frameworks, configuration, and where the source of truth lives. Coverage varies by skill; these were not trials of every procedure.

Seven Wave 5 procedures have initial synthetic artifact trials: workflow discovery, opportunity selection, outcomes, adoption, field-to-product feedback, AI evaluation, and agent action safety. All met their scenario checks; three optional skills were also retested without core files. They remain **experimental** pending live engagement validation. Baselines already handled most scenario decisions well.

All 15 Wave 6 procedures have [synthetic comparisons with unassisted responses](VALIDATION.md#run-19--wave-6-procedure-trials). The baseline responses also handled many decisions well. Live customer and independent human validation remain open.

Two [native Codex CLI trials](VALIDATION.md#run-17--agent-neutral-procedures-and-native-codex-trials) exercised four core procedures: preserving an existing working guide and creating a portable guide when none existed. A successful installation does not prove that all 65 skills behave identically in every host. Cursor and other hosts require their own runtime trials before claiming tested support.

Historical trigger results apply to the earlier 43-skill catalog and original evaluation method. They are retained in the [validation history](VALIDATION.md), not presented as a current score for the 65-skill catalog. The [earlier checks and walkthroughs](VALIDATION.md#run-18--local-reliability-and-engagement-walkthroughs) cover installation, workspace discovery, nested manifests, evaluator behavior and three illustrative handoffs. The [changelog](CHANGELOG.md) describes the unreleased changes.

## FAQ

**Is this tied to Claude Code?** No. The procedures and artifacts are agent-neutral. The Claude plugin marketplace is one optional packaging route; the local installer provides a separate route for Codex and other compatible skill directories.

**Which skills should an FDE start with?** Use `fde-orient` for an unclear engagement, `repo-recon` for an unfamiliar codebase with an existing charter, or a more specific skill when the task is already bounded. Core contains 34 skills; optional packs add specialized procedures.

**Does this require external accounts or MCP servers?** The library itself does not. A particular task may need authorized access to the system it investigates. Missing access or tools become explicit blockers; they are not silently assumed or installed.

**Can I use the playbooks without native skill support?** Read the relevant `SKILL.md` and its referenced files from the checkout and follow the procedure with available tools. This is manual use, not a claim of automatic discovery or equivalent behavior on an untested agent.

## Troubleshooting

| Symptom | What to check |
|---|---|
| Skill is missing from the agent | Open the intended project, check its skill directory and installed pack, then restart the session or inspect the host's skill list. Use explicit invocation to distinguish discovery from automatic matching. |
| A shared reference is missing | Install complete folders and `_shared/`; copying only `SKILL.md` is insufficient. See the [integration guide](docs/integrations.md). |
| Installer reports a conflict | Preserve existing files. Follow the [update procedure](docs/integrations.md#updating-an-installation); do not delete the whole skill directory or unrelated team skills. |
| Notes are missing or written in an unexpected place | Check `FDE_WORKSPACE` and the charter's recorded Location. An explicitly configured but unavailable path is a blocker, not a reason to silently create another workspace. |
| The procedure needs unavailable evidence or access | Record what is blocked, its owner, and the next permitted step. A reduced-confidence investigation cannot waive a required control. |

See [detailed troubleshooting](USAGE.md#troubleshooting) for checks and recovery steps.

## Contributing

The most useful contribution is a concrete case where a procedure gave the wrong answer. Try an unfamiliar stack, review an artifact against a system you know, or test another agent's installation and workflow behavior. Report the inputs, version, actual outcome, and limits.

**A useful first contribution: test `repo-recon` on a public codebase you know.**
Compare the entry points or module boundaries it reports with a source you can
verify, such as build configuration. A brief report is useful even if you
don't have a fix. Note the repository revision, agent and version, and one
expected versus observed result. Use a public or synthetic example; don't share
customer files, secrets, or private logs.

Try the [public CMake validation task](https://github.com/rpraharaj/forward-deployed-engineer/issues/1) for a concrete example.

Start with the [cold-start report template](.github/ISSUE_TEMPLATE/cold-start-report.md)
and the [contribution and validation guide](CONTRIBUTING.md). Keep skills focused,
references discoverable, and every quality claim tied to recorded evidence.

## Prior art and license

The procedures draw on Michael Feathers' characterization testing and seams, Martin Fowler's migration patterns, and Michael Nygard's ADR practice.

[MIT](LICENSE). Use, adapt, and contribute the toolkit under the license terms.
