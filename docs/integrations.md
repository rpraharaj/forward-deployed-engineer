# Coding-agent integrations

The eight `fde-*/skills/` directories contain the canonical instructions and resources.
Integrations install or expose those same files; they do not maintain different
procedures for each agent. The format follows the [Agent Skills specification](https://agentskills.io/specification).

For guided setup and diagnostics see [agent setup](agent-setup.md). The procedures follow the [Agent Skills format](https://agentskills.io/specification).

## Local skill installation

Requires Python 3.10+; the installer uses only the standard library. Choose a
working project and a skill directory that its agent actually discovers:

```bash
python3 /path/to/forward-deployed-engineer/scripts/install-skills.py \
  --dest /path/to/your-project/.agents/skills --packs fde-core fde-ai
```

Omit `--packs` for core alone. Valid packs are `fde-core`, `fde-data`,
`fde-migration`, `fde-platform`, `fde-operate`, `fde-product`, `fde-ai` and `fde-engage`.
For the general lifecycle, install core plus the optional packs needed for the work.
Specialized skills can also be installed separately when their prerequisites and
engagement artifacts already exist.

The destination contains one folder per skill and an `_shared/` resource folder.
Full references, scripts, and assets are copied. `_shared` has no `SKILL.md` and
is not itself an invocable skill. The installer makes no network requests, does
not run skill code, and does not change agent settings or `AGENTS.md`/`CLAUDE.md`.
Review whether installed skill copies should be committed or ignored by the team.

## Profiles and naming

Use `--profile` or `--packs`. Omitting both selects core. Run `python3 scripts/install-skills.py --list` from the library checkout to see the exact membership.

| Profile | Count | Included |
|---|---:|---|
| `starter` | 8 | Orientation, context, mapping, requirements, feasibility, flow tracing, blast radius and stakeholder briefing |
| `core-discovery` | 11 | Orientation, access, ownership, interviews, workflow discovery, use-case selection, requirements, outcomes, adoption and stakeholder comms |
| `core-delivery` | 31 | All core engineering delivery procedures excluding discovery/adoption workstreams |
| `core` | 35 | All core procedures (including pre-build `security-architecture-review`) |
| `enterprise` | 56 | Core, data, migration, platform and operations |
| `ai-delivery` | 45 | Core and AI |
| `full` | 75 | All eight packs |

For an executable workshop or prototype workflow use `--packs fde-core fde-engage`. For AI work that also needs data readiness, use `--packs fde-core fde-ai fde-data`. The AI profile includes only core and AI.

Starter is for assessment. Expand to core before asking for implementation, testing or release procedures. Changing profiles adds missing skills and never prunes earlier installations. Artifact prerequisites still apply. The installer checks required file references against the selected layout. Other procedures named as follow-ups are conditional. Verify availability before sequencing them.

The installer warns about matching skill directories under `~/.agents/skills`. This check cannot see every host's discovery settings. A conflicting folder at the actual destination stops the install. Use `--namespace` on a fresh destination to prefix skill names, frontmatter and explicit cross-references. For example `$repo-recon` becomes `$fde-repo-recon`. The name `$fde-orient` already has the prefix. Keep that setting on all future calls for the same destination. Source files and plugin names are unchanged. Namespaced installation is covered by offline tests. Host discovery under those names still needs a native trial.

## Codex

Codex [discovers project skills under `.agents/skills/`](https://learn.chatgpt.com/docs/build-skills).
Install there, launch Codex in the working project, then explicitly invoke a skill:

```text
$repo-recon Map this repository before we plan a change. Use the existing engagement workspace.
```

Names and descriptions also support automatic matching. Discovery is affected by
host settings and metadata budgets. If an installation is not visible, restart the
session and inspect the host's skill list. Avoid installing the same skill twice
at project and user scope; Codex does not merge duplicate names.

The [validation record](../VALIDATION.md) distinguishes native CLI trials from
structural installation checks. Installed-format compatibility is not a claim
that every procedure has been exercised in Codex.

## Claude Code optional plugin integration

The existing marketplace and pack manifests remain available. From the directory
containing your clone:

```bash
claude plugin marketplace add ./forward-deployed-engineer
claude plugin install fde-core@fde-skills
claude plugin install fde-ai@fde-skills
claude plugin install fde-engage@fde-skills
```

The local installer places shared resources alongside every selection. Claude plugin directories are separate, and every optional pack is self-contained (with local references such as `data-archaeology/references/data-shape.md` bundled directly inside the pack).

Select other optional packs using the same `name@fde-skills` form. For a local
development session without installing:

```bash
claude --plugin-dir ./forward-deployed-engineer/fde-core \
  --plugin-dir ./forward-deployed-engineer/fde-ai
```

Refresh the local catalog after pulling changes with
`claude plugin marketplace update fde-skills`. See the
[Claude plugin CLI reference](https://code.claude.com/docs/en/plugins/cli-reference).
Do not also copy the same skills into another directory that Claude discovers.
Plugin validation verifies packaging; it is not a new behavioral score.

## Compatibility evidence

| Host / route | Recorded evidence | Limits |
|---|---|---|
| Codex CLI 0.144.1, local `.agents/skills/` | Two native trials: `context-strategy` + `repo-recon` preserved an existing `AGENTS.md`; `env-bootstrap` + `handover-pack` created a portable guide when no instruction file existed | Four procedures, explicit invocation, small synthetic repositories; not a trial of all skills or implicit selection |
| Claude Code plugin | Root marketplace and all eight pack manifests pass strict validation | Historical behavioral results remain historical; no new Claude procedure run for this change |
| Cursor and other hosts | Standard skill format and documented installation locations | Runtime behavior untested here |

See [run 17](../VALIDATION.md#run-17--agent-neutral-procedures-and-native-codex-trials)
and [native results](../eval/codex-smoke-results.json) for inputs, artifacts,
checks, command traces, and limitations.

## Other agents and manual use

[Cursor documents Agent Skills and `.agents/skills/` discovery](https://cursor.com/docs/skills).
The local installer can prepare that directory, but Cursor runtime behavior has
not been tested here. Verify discovery, reference resolution, and actual outputs
in the target host before describing the integration as tested.

For another host, check its documented skill locations. If native discovery is
unavailable, explicitly read the desired skill and its references from the full
checkout. Required capabilities are determined by the task: local file access,
Git/shell for repository investigation, and any separately authorized system
access. Skills cannot provide tools or approvals the host does not have.

## Working guides and automatic context

Preserve applicable team instructions and the designated working guide. Use
`<workspace>/repo-guide.md` when no suitable guide exists, as described in
[`agent-context.md`](../fde-core/skills/_shared/agent-context.md). Read it explicitly
when switching agents. `AGENTS.md` and `CLAUDE.md` are host-specific examples, not
universal filenames. Do not duplicate policy or assume an arbitrary guide loads
automatically.

## Updating an installation

Copied files are snapshots. From the library checkout, use the same selection and namespace options as the installation. Replace the destination below with your project's skill directory.

```bash
dest=/path/to/project/.agents/skills
python3 scripts/install-skills.py --dest "$dest" --profile core --dry-run
python3 scripts/install-skills.py --dest "$dest" --profile core --check
python3 scripts/install-skills.py --dest "$dest" --profile core --update
```

- `--dry-run` lists proposed additions and updates without writing.
- `--check` returns 0 when all selected folders match and 1 for missing folders, differences or conflicts. Invalid arguments return 2.
- `--update` adds missing folders and refreshes only unchanged installer-owned copies. A conflict in any selected folder stops the whole selection. A normal install can add packs but cannot replace existing different folders.

Keep `.fde-install.json` with the installed files. It records the naming mode, source pack, pack version and digest of each managed folder, including `_shared`. Identical unmanaged folders remain unmanaged. Before a refresh, back up the selected folders and their matching manifest together. For edits or pre-0.2.0 copies, compare against a clean installation and deliberately move aside only the copies you own. Reinstall and reconcile any local edits by hand. To roll back, restore the matching backup. Preserve unrelated team skills throughout.

The installer stages copies beside the destination and restores prior folders on a handled publication failure. After a hard interruption, verify no writer is active, inspect any `.fde-install-*` staging directory for originals and restore the backup before clearing a stale `.fde-install.lock` directory. Recheck with `--check`.
