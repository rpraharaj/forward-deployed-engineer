# Connect an agent and choose storage

Run commands here from the **library root**. Keep the project you investigate separate. For a practice run use [Start here](../START-HERE.md).

```text
work/
├── forward-deployed-engineer/    library and scripts
├── service/                      open this in the agent
│   ├── .agents/skills/           optional project copies
│   └── .fde/                     notes if agreed
└── service-fde/                  alternative notes location
```

## Guided setup

```bash
python3 --version
python3 scripts/setup.py
```

Use Python 3.10+. Choose an exercise or an existing directory. Codex can use project copies or manual reading. Claude and other agents default to manual reading. For Claude's plugin route see [plugin installation](integrations.md#claude-code-optional-plugin-integration). Setup never installs an agent or changes host settings.

| Track | Selection | When to choose it |
|---|---|---|
| assessment | Starter, 8 | Assess an existing system with access in hand |
| core | Core, 34 | General engineering, access or delivery |
| engagement | Core and engage, 38 | Kickoff, workshops and prototypes |
| ai | Core, AI, data and engage, 51 | AI pilot with data checks |
| integration | Enterprise, 49 | Contracts, migration and operations |
| full | All 65 | Cross-pack work including product reuse |

### Existing Codex project

Replace `../service` with the authorized directory. Use the same track in both commands. First run previews only.

```bash
python3 scripts/setup.py --project ../service --track engagement
python3 scripts/setup.py --project ../service --track engagement --apply
python3 scripts/doctor.py --project ../service --track engagement
```

Before applying, check personal skill warnings. For a fresh destination add `--namespace` to both setup commands if needed. `$fde-orient` keeps its name, `$repo-recon` becomes `$fde-repo-recon`. An existing installation keeps its naming mode. [Update and migration instructions](integrations.md#updating-an-installation) cover older snapshots and edits.

The doctor checks the selected files against this checkout and flags missing configured or ambiguous workspace locations. Extra installed skills are outside the check. It cannot confirm host discovery, permissions, charter identity or plugin installations. Open the project and check the skill list. Restart the session if needed. Use the printed prompt and verify the first file lands where agreed.

## Choose what may be written

- **Shared copies** require team agreement. Review `git status --short --untracked-files=all`. Keep the installer record with its copies. Review notes separately.
- **Local only** works without copies using manual mode and an approved external directory. If the team permits local project copies, review exact paths in Git's local exclude file before installing. Avoid hiding unrelated team skills. Exclusions have no effect on tracked files.
- **Read-only application** works with `--manual --external`. The external flag changes the suggested prompt only. Provide an agreed notes directory explicitly or use [FDE_WORKSPACE](../USAGE.md#set-the-engagement-workspace). If writes are prohibited everywhere, request a chat draft and record that it was never persisted.

## Manual use

```bash
python3 scripts/setup.py --project ../service --track engagement --manual --external
```

Use the absolute path printed by setup. The host needs permission to read the checkout and project. Paste this after replacing placeholders.

```text
Read <library>/fde-core/skills/fde-orient/SKILL.md and its references.
Work only on <project>. We need <decision>. Allowed actions are <scope>.
Use <approved notes location>. Prepare drafts only. Review project
instructions, ask about missing facts and stop after the charter.
```

For a later step use `<library>/<pack>/skills/<skill>/SKILL.md`. [Find the pack](skill-selector.md). Manual mode for a practice exercise still copies its application if you apply. An existing project receives no writes from manual setup.

## Before you have a repository

Open a separate approved notes folder. Use the manual prompt with the customer problem and no repository yet. Keep source revision as “no repository yet”. Start with [discovery](../playbooks/new-engagement.md). When code arrives, confirm the project identity and recorded location before reusing any notes.
