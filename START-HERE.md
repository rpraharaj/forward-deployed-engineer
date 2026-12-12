# Start your first FDE assignment

A forward deployed engineer works with a customer to identify a problem, deliver a change and check whether it helped. Your first useful output can be a decision the customer can make today.

| Your situation | First move |
|---|---|
| Learning without a customer | Try the billing exercise below |
| Preparing for the first call, no code access | [Kick off an engagement](playbooks/new-engagement.md) |
| Assigned to an existing system | [Assess a change](playbooks/application-enhancement.md) |
| Know the work already | [Pick a workflow](playbooks/README.md) or [find one skill](docs/skill-selector.md) |
| Need to connect an agent | [Choose setup and storage](docs/agent-setup.md) |

## Try a billing assessment

You need Python 3.10+ and a checkout of this library. Run the following in the library root. It creates a disposable sibling directory. Use a location outside other Git projects with no customer `FDE_WORKSPACE` set.

```bash
python3 scripts/setup.py --practice billing-refunds --project ../practice-billing-refunds --apply
python3 scripts/doctor.py --project ../practice-billing-refunds --track assessment
cd ../practice-billing-refunds
python3 -B -m unittest -v
python3 -B app.py
```

Expect eight skills, one passing baseline test and two printed refund examples. Do the examples match the customer's request? Open **practice-billing-refunds** in your agent. Leave the library open separately for instructions.

### 1. Agree on the assignment

Read BRIEF.md. In Codex paste this in chat.

```text
$fde-orient Read BRIEF.md. Assess the refund request. Use .fde/ for uncommitted
synthetic notes. Local checks only. Leave DECISION.md and acceptance.py for
round two. Ask for missing facts once and record unknown owners. Stop after
the charter and a short plan. No edits to the application or messages.
```

Without native discovery, [read the procedures from the checkout](docs/agent-setup.md#manual-use). Without an agent, use the same steps yourself and write short notes using the output sections of each skill.

**Review** the goal, permission limits and next decision in `.fde/00-engagement.md`. If the agent assumed a currency policy, move it to open questions.

### 2. Investigate before estimating

```text
$repo-recon Read the charter. Map the refund and settlement path. Compare
actual behavior for both examples with the test coverage. Cite the files.
Keep edits limited to notes. Stop after the map and working guide.
```

**Review** `.fde/02-system-map.md`. Can you point to the first wrong result and the next component that depends on it?

### 3. Make a recommendation

Continue the [billing exercise](examples/billing-refunds/README.md#round-one--investigate) at step 2. Write draft requirements, assess feasibility and impact, then prepare a one-screen decision request. Compare it with the [sample brief](examples/billing-refunds/expected.md) before opening the second-round files.

Finish with the [status template](templates/engagement-status.md). In a fresh session ask the agent to read the charter, recorded guide and STATUS.md, verify their sources and state the next authorized step. Stop here for an assessment or continue through implementation in the copy.

## Move to customer work

Start from a clean project. Keep synthetic files separate. Read [who decides what](guides/human-agent-responsibilities.md) and agree which files may be written before setup. For a longer assignment use the [first day](guides/first-day.md), [first week](guides/first-week.md) and [first month](guides/first-30-days.md) guides.

[Other exercises](examples/README.md) · [Glossary](docs/glossary.md) · [Report friction](guides/first-run-review.md)
