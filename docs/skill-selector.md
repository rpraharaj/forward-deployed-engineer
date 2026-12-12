# Find the next skill

Start with the question whose answer changes the next decision. Use [the workflow index](../playbooks/README.md) for several steps.

```bash
python3 scripts/install-skills.py --find "feasibility"
python3 scripts/install-skills.py --find "workflow AI"
python3 scripts/install-skills.py --list
```

Search covers all library names, packs and descriptions. Every supplied word must occur. Shorten the query if needed. Confirm presence in your agent before invoking a result.

| Question | Start with | Stop when |
|---|---|---|
| Why are we here? | `fde-orient` | Scope and workspace agreed |
| What do people do today? | `workflow-discovery` | Ordinary case and exception traced |
| Who can settle a disagreement? | `discovery-workshop` | Decision or follow-up identified |
| Where does the code live? | `repo-recon` with a charter | System map and guide available |
| Can this be built? | `feasibility-probe` with map and spec | Evidence and unknowns listed |
| Can we demonstrate it? | `rapid-prototype` | Timebox or experiment ends |
| Should this be automated? | `ai-workflow-design` | Human and software responsibilities defined |
| Can we trust the dataset? | `data-readiness` | Fitness and exclusions established |
| What happens on a retry? | `contract-design` | Replay semantics specified |
| Are we ready to release? | `release-readiness` | Evidence gaps and recommendation recorded |
| Is there active customer impact? | `incident-triage` | Stabilization and escalation path clear |
| Is it helping? | `outcome-measurement` | Comparable outcome and limitations recorded |

See the [complete catalog](../USAGE.md#skill-reference) for prerequisites and examples.
