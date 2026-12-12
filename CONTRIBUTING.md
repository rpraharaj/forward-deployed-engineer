# Contributing

Thanks for considering it. This project improves fastest through a specific kind of contribution, so here's what's most useful, in order.

---

## 1. Run a cold-start test 🔬

**The highest-value contribution, and it takes about twenty minutes.**

Every round of testing found something reasoning alone had missed — ten defects across three runs, each a more fundamental assumption than the last. The pattern is unmistakable: **the skills are wrong in ways nobody can predict from a desk.**

Five stacks are covered (Rust workspace, .NET monolith, XML-configured Java, Elixir/Phoenix, COBOL/CICS/JCL). Many aren't.

### How

1. Pick a real, substantial codebase in a stack we haven't tested. Something you know well is ideal — you can tell when the output is wrong.
2. Follow [`repo-recon`](fde-core/skills/repo-recon/SKILL.md) **exactly as written**, including [`entry-points-by-stack.md`](fde-core/skills/repo-recon/references/entry-points-by-stack.md).
3. Compare what it found against what's actually there.
4. Open an issue with the [cold-start report template](.github/ISSUE_TEMPLATE/cold-start-report.md).

### What we're looking for

Anywhere the procedure produced a **confidently wrong answer** — especially where a search returned few or zero results and that silence read as fact. That's the failure mode all three previous runs shared.

> *"It found 4 entry points. There are 200 — they're declared in a `.bnd` descriptor, not in code."*

That one paragraph is worth more than a new skill.

### Stacks we'd especially like

Salesforce Apex · Low-code platforms (OutSystems, Mendix, Power Platform) · Embedded C/C++ · Erlang (OTP without Phoenix) · Anything where there is no repository at all

**Six classes so far.** The latest: don't assume the files in the repository are the source of truth (`kubernetes-client/python` — 91% generated). Still open: low-code with no repo.

---

## 2. Report a procedure that didn't fit 🧭

**37 of 65 skills have no recorded procedure trial.** Four have historical repository-based trials: `repo-recon`, `blast-radius`, `env-bootstrap`, and `characterization-tests`. Seven additions have synthetic artifact trials in [run 16](VALIDATION.md#run-16--seven-synthetic-procedure-trials). Native Codex trials in [run 17](VALIDATION.md#run-17--agent-neutral-procedures-and-native-codex-trials) additionally exercise `context-strategy` and `handover-pack`, alongside two previously tried skills. Fifteen more procedures have initial synthetic comparisons in [run 19](VALIDATION.md#run-19--wave-6-procedure-trials). Coverage is partial and does not establish live client-engagement effectiveness; shared-reference checks are counted separately.

If you used one on real work and the steps were wrong for your situation — a missing step, an ordering that doesn't hold, a stopping condition that fired too early — that's the highest-signal feedback available, and it can't be obtained any other way.

You don't need a fix. Describing the mismatch is the contribution.

---

## 3. Write or improve a skill ✍️

### House style

Full detail in [DESIGN.md §8](DESIGN.md). The rules that matter most:

**No stack specifics in a `SKILL.md` body.** Maven, npm, `pytest`, `@RestController`, `--include="*.java"` — none of it belongs in the main file. Bind search extensions from `stack-detection.md` after detection. Stack knowledge goes in `references/`, loaded only when detection matches. *Three of our ten defects were violations of exactly this*, so it's enforced rather than preferred.

**Qualify pack skill names.** If a core skill mentions `cutover-plan` or `db-change-management`, say which pack it lives in so a core-only install does not invoke a missing skill.

**Explain why, don't issue rules.** A skill that says "ALWAYS do X" gets followed mechanically. One that explains what goes wrong without X gets applied with judgment — which matters, because these run in environments we can't anticipate.

**Every skill produces a named artifact.** Output that lives only in the terminal doesn't survive the engagement.

**State the stopping condition.** Comprehension skills without one run until context is exhausted.

**Keep `SKILL.md` under ~250 lines.** Depth goes one level down into `references/`.

### Structure

```
skill-name/
├── SKILL.md              # frontmatter (name, description) + body
└── references/           # optional, loaded on demand
```

Body sections:
```markdown
## When this applies / when it doesn't
## Prerequisites          ← upstream artifacts, and what to do if missing
## Procedure              ← cheap steps first; explicit stopping condition
## Output template        ← the exact artifact structure
## Common traps           ← failure modes specific to this activity
```

### The description field

This is the primary signal for automatic selection; explicit invocation and discovery rules depend on the host. It must say what the skill does *and* the concrete situations that should invoke it, phrased the way someone would actually describe the moment.

Lean slightly assertive — under-triggering is the common failure. But bound it: our one triggering defect came from writing *"Run this before any other FDE skill,"* which turned an entry-point skill into a catch-all.

### Test portability and triggering

Keep procedures agent-neutral. Preserve the team's working guide rather than requiring `CLAUDE.md`; use the shared `agent-context.md` conventions. Do not require a built-in slash command, MCP integration, or subagent that the host may not provide.

Test installation with complete references and actual invocation in the host being claimed. Do not present a mocked judge or schema check as a runtime test. Before opening a PR, also check your skill doesn't steal queries from existing ones:

```bash
# Set up the evaluator in an isolated Python environment (3.10+).
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r eval/requirements.txt

# Offline regression tests; these make no model calls.
python3 -m unittest discover -s eval -p 'test_*.py' -v

# Optional model-backed runs. Each may incur charges.
python3 eval/run-trigger-eval.py
python3 eval/run-trigger-eval.py --judge claude
```

Offline CI covers Python 3.10–3.14 and a macOS shell run. The 120 distinct trigger prompts include paraphrases and ordered pairs. An empty expectation requires `NONE`, including R05. Cases with `then` require both names in order. The first case doubles as a probe. A malformed reply or process failure there stops the run, and a valid wrong choice still runs the remaining cases.

The evaluator defaults to timestamped files under ignored `eval/runs/`. Each result row includes run metadata, the Git revision where available, UTC start, planned/completed counts and hashes of the catalog, prompts fixture and evaluator. Use `--model-version` to record the externally configured model when known. It does not select the model. A custom `--out` must be a JSON path with an existing parent. Use `--overwrite` only for a prior result. Judge errors preserve an existing output. Existing evaluation files outside `eval/runs/` in the repository's `eval/` tree are protected. Inspect limits and review output before archiving a new run.

Or a single ad-hoc query:

```bash
# 1. Build the description list
python3 - <<'PY' > /tmp/skills.txt
import runpy
runner = runpy.run_path('eval/run-trigger-eval.py')
print(runner['load_skills']())
PY

# 2. Ask which skill fires for a realistic query
printf 'You are a coding agent. These skills are available:\n\n%s\n\nA user says:\n"%s"\n\nWhich skill(s) would you invoke? Reply with ONLY skill names, comma-separated, most relevant first (max 2). If none apply, reply exactly NONE. No explanation.' \
  "$(cat /tmp/skills.txt)" "your realistic test query here" | grok --single --output-format plain
```

Test both directions: your skill wins its own queries, **and** neighbouring skills still win theirs. Include the results in your PR.

The evaluator parses real YAML, including quoted and folded descriptions, and rejects malformed metadata before calling a judge. A reply must contain one or two known skill names, comma-separated, or exactly `NONE` (inline Markdown formatting is tolerated). Empty replies, explanatory prose, unknown names, subprocess failures, and timeouts are errors, not negative passes. Failed cases and errors both return a nonzero exit status. Historic result files retain their original parser's scores; do not present them as a fresh run of the repaired evaluator.

### Exercise complete handoffs

Use `eval/engagement-scenarios.json` to exercise the assessment install, connector release and export incident. Give a fresh tester the request and evidence in order. Withhold review checks and the [worked examples](VALIDATION.md#run-18--local-reliability-and-engagement-walkthroughs). Check artifact continuity, decision quality and what remains unknown. Keep the original snapshots and use a new run directory for a repeat.

### Trial the new procedures

`eval/procedure-scenarios.json` contains seven Wave 5 scenarios and `eval/wave6-scenarios.json` contains fifteen Wave 6 scenarios with requests, raw context, and review checks. Run each in a separate temporary engagement workspace. Give a fresh session the named skill, request, and context; withhold the review checks until inspecting the artifact. Compare with a baseline that has no skill. Use only permitted local resources and synthetic state; do not contact people, make paid model calls, or mutate external systems as part of a scenario without separate authorization.

Record the produced artifact, environment/revision, checks met/missed, evidence, and limitations in `VALIDATION.md`. A fixture that parses correctly or a well-formed template is not an executed procedure trial. Favor observed corrections over extra universal rules.

The first executed set is in `eval/procedure-results.json`, with complete synthetic artifact snapshots in `eval/procedure-trials/run-16/`. It includes seven baselines, seven skill-assisted trials, and three standalone optional-pack retests. Preserve those snapshots; use a new run directory and result file for later trials.

---

## 4. Propose a new pack 📦

`fde-core` plus seven optional packs is the current split. Sensible extensions:

- Industry verticals — `fde-fintech`, `fde-healthcare`, `fde-public-sector`
- Compliance regimes — regional data protection, sector-specific regulation
- Platform-specific — deeper SAP, Salesforce, or ServiceNow coverage

Open an issue to discuss the boundary before building. The test for a separate pack is whether the skills fire on a *specific engagement type* rather than universally — that's what keeps `fde-core`'s always-on context cost down.

---

## PR checklist

- [ ] `name:` in frontmatter matches the directory name exactly
- [ ] `description:` covers what it does **and** when to invoke it
- [ ] No stack-specific patterns in the `SKILL.md` body
- [ ] Under ~250 lines; depth pushed into `references/`
- [ ] Produces a named artifact with the standard header
- [ ] Has an explicit stopping condition, if it's a comprehension skill
- [ ] Procedures do not require a particular agent or automatically loaded filename
- [ ] Complete installed references and supported host behavior checked
- [ ] Cross-references resolve (`../_shared/...`, `references/...`)
- [ ] Triggering tested in both directions, results included

The offline suite above is the portable regression check and exercises actual installation into temporary projects. Run the optional plugin and reference checks when changing the Claude packaging or linked files:

```bash
# Optional: validate the retained Claude marketplace integration (requires Claude CLI).
claude plugin validate --strict . || exit 1
for pack in fde-core fde-data fde-migration fde-platform fde-operate fde-product fde-ai fde-engage; do
  claude plugin validate --strict "$pack" || exit 1
done

# Checks references as installed, including cross-pack shared resources.
python3 -m unittest discover -s eval -p 'test_install_skills.py' -v
```

---

## Release checklist

1. Choose a semantic version and update each plugin manifest, the release check and the changelog. Document any migration, compatibility limits and rollback.
2. Run offline tests across the supported Python matrix and strict marketplace and pack checks. Inspect the working tree and confirm archived evidence is unchanged.
3. Exercise a fresh install, profile expansion and an update with a deliberate local conflict. Recheck any claimed host behavior in the target agent. Record the exact candidate and limitations in `VALIDATION.md`.
4. After approval, date the changelog and tag the tested commit as `v<version>`. Publish the release from that tag with the matching changelog and upgrade notes. Keep earlier tags and trial results intact.

---

## What we won't merge

- Skills that duplicate available host review tools without adding an FDE-specific procedure
- Stack-specific patterns in a `SKILL.md` body — push them down a level
- Skills with unbounded procedures and no stopping condition
- Claims in the docs that aren't backed by a test result. [VALIDATION.md](VALIDATION.md) states what's untested precisely, and that honesty is load-bearing — it's the same standard the skills demand of their users.

---

## Ground rules

Be decent to each other. Assume good faith. Critique the procedure, not the person who wrote it.

Contributions are MIT licensed, same as the project.
