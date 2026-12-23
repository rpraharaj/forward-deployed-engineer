---
name: context-strategy
description: "Set an explicit exploration budget, working set, reusable read-only scripts, and durable session handoff strategy for repositories larger than a single context window. Use when a codebase is huge, before repo-recon on a large tree, when context fills mid-task, or when sessions keep re-discovering the same files. Not for mapping system architecture (repo-recon) or single-session work in small repos."
---

# Context strategy

Staying effective when the system is bigger than what fits in context.

## Why this exists

Enterprise monorepos routinely hold tens of thousands of files. Reading broadly fills context with low-value boilerplate, pushes critical findings out during compaction, and forces the next session to re-derive the same partial map from scratch. The fix is deliberate budgeting: measure scale first, choose the cheapest tool for each question, guard against generated/minified files, and persist durable findings into the OKF workspace (`index.md`, `STATUS.md`, and working guide).

## When this applies / when it doesn't

**Applies:** Repository too large to survey file by file (> ~500 files); multi-session engagements; context filling mid-task; re-discovering facts you worked out earlier; setting the budget before `repo-recon` on a large tree.
**Does not apply:** Small (<500 files), well-understood single-session repo; one-off lookup with a known path; mapping architecture itself (`repo-recon`).

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and `../_shared/okf-conventions.md`. Read `../_shared/agent-context.md` and `../_shared/stack-detection.md`.

- `<workspace>/00-engagement.md` (if present) — scopes which subtree matters. If no workspace exists yet, return the budget in chat and persist `00c-context.md` after `fde-orient` initializes the workspace.

## Procedure

### 1. Size the tree and tally extensions cleanly

Take 30 seconds before opening source files. **Never** run `xargs wc` across the whole tree or loop `git log -1` per file.

```bash
# Total tracked files (excluding skill/workspace dirs)
git ls-files -- . ':(exclude).agents/**' ':(exclude).fde/**' | wc -l

# Lowercased extension tally that handles extensionless files (Makefile, Dockerfile)
git ls-files -- . ':(exclude).agents/**' ':(exclude).fde/**' | \
  awk -F/ '{f=$NF; n=split(f,a,"."); print (n>1 && a[1]!="" ? tolower(a[n]) : "(no-ext)")}' | \
  sort | uniq -c | sort -rn | head -15

du -sh .git
```

| Scale | Exploration budget |
|---|---|
| **< 500 files** | Read freely; light working set. |
| **500 – 5,000** | Survey structurally, search before reading, keep a 5–15 file working set. |
| **5,000 – 50,000** | Never read broadly. `git grep` and short scripts first; working guide is mandatory. |
| **> 50,000** | Treat one target subdirectory as the repo; record the scoped subtree in every artifact. |

### 2. Guard against minified/generated files & count before opening

Before opening an unfamiliar file, skip lockfiles, vendored trees, `*.min.js`, `*.map`, bundled assets, and generated protobuf/OpenAPI dumps; check line count and max line length (`wc -lL <file>`) so a single 2 MB minified line never blows up context.

Choose the cheapest tool and **count hits before reading**:

```bash
# Count matches using git grep (auto-skips .git and untracked build outputs)
git grep -l "<SymbolOrTerm>" -- "*.$EXT" | wc -l
```

Three hits -> read them. Two hundred -> narrow the query or summarize with a script.

### 3. Script mechanical lookups & delegate breadth

For repeated lookups across modules, write a short read-only shell/Python one-liner — command + output is directly citable as `[confirmed]` evidence (`../_shared/evidence-discipline.md`):

```bash
# Modules mentioning a legacy client (top 3 path segments)
git grep -l "<LegacyClientName>" -- "*.$EXT" | awk -F/ '{print $1"/"$2"/"$3}' | sort -u

# Churn hotspots in the last 12 months
git log --format= --name-only --since="12 months ago" | grep -v '^$' | sort | uniq -c | sort -rn | head -25
```

Save any script you will re-run in `<workspace>/scripts/` (or record the one-liner in `00c-context.md` and the working guide). When subagents are available and authorized, delegate breadth-first surveys with an explicit search scope and require a **cited conclusion, never a raw file dump**.

### 4. Define the working set (5–15 files)

Name the exact files and line ranges relevant to the active task. Everything else stays searchable on demand. If the working set exceeds ~20 files, split the task.

### 5. Maintain progressive disclosure (`STATUS.md`, `index.md`, working guide)

- **Session start:** Read `<workspace>/STATUS.md`, `<workspace>/index.md`, and the working guide (`../_shared/agent-context.md` — existing project instructions or `<workspace>/repo-guide.md`) before exploring code.
- **Working guide (< 200 lines):** Keep only durable facts (verified build/test commands, 1-line directory map, non-default conventions, landmines, secret *locations*, stack summary, reusable one-liners). Extend existing team guides in their voice rather than rewriting.
- **Persist on observable triggers** (never guess "two-thirds full"): stop and flush findings with `path:line` citations to workspace artifacts, update `STATUS.md`, and refresh `index.md` (`scripts/fde-okf.py index <workspace> --write`) whenever:
  1. You have read **> 15 files** in the current session without writing an artifact update,
  2. You cross a **phase boundary** (e.g., recon -> feasibility -> blast radius),
  3. You are about to launch a **broad multi-module search**, or
  4. You uncover a **non-obvious landmine or workaround** a fresh session would waste time re-finding.

### 6. Stop

**Stop** when all four hold: (1) tracked file count, extension tally, and scale band are recorded in `00c-context.md`, (2) a scoped subtree and 5–15 file working set are named (or explicitly marked pending `repo-recon`), (3) the working guide + `STATUS.md` / `index.md` handoff paths are recorded or refreshed, and (4) the exact next step is written so a fresh session can execute immediately. Do not keep surveying — breadth belongs to `repo-recon`.

## Output template

Write to `<workspace>/00c-context.md`:

````markdown
---
type: Context Strategy
title: Context strategy — <repo>
description: Repository scale band, scoped subtree, working set, reusable scripts, and session handoff triggers.
tags: [context-strategy, monorepo, handoff]
status: draft
generated:
  by: fde-skills/context-strategy
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: scale-cmd
    resource: "git ls-files | wc -l -> 14,820 tracked files (.git 1.4G)"
    title: Repository scale survey
  - id: charter
    resource: ./00-engagement.md
    title: Engagement charter
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA>
x-fde-confidence: "Scale and extension mix confirmed via git ls-files; working set inferred pending full trace"
x-fde-owner: "team:fde-delivery"
x-fde-skill: context-strategy
---

# Context strategy — <repo>

## Executive verdict
Repository holds **14,820 tracked files** (`5,000–50,000` band) `[confirmed]`[^scale-cmd]. Broad file reading is prohibited; scope is locked to `services/payments/` (640 files) using `git grep`, reusable churn scripts, and a 6-file working set.

## Scale & exclusion guardrails
| Metric | Value | Notes |
|---|---|---|
| Tracked files | 14,820 (`services/payments/`: 640) | `[confirmed]`[^scale-cmd] |
| Top extensions | `java` (6,410), `ts` (3,120), `sql` (840), `(no-ext)` (95) | Lowercased `awk` tally |
| `.git` size | 1.4 GB | Avoid per-file `git log` loops |
| Excluded / guarded | `dist/`, `generated/`, `*.min.js`, `package-lock.json` | Check `wc -lL` before opening unfamiliar files |

## Working set (current task)
- `services/payments/src/refunds/RefundService.java:88-160` — core logic `[confirmed]`
- `services/payments/src/refunds/RefundRequest.java` — DTO ripple
- `services/payments/src/fx/CurrencyConverter.java` — existing helper
- `services/payments/db/migrations/` — schema evolution
- `services/payments/test/refunds/RefundServiceTest.java` — characterization seam

## Delegations & reusable scripts
| Kind | Name / Scope | Command or output location | Status |
|---|---|---|---|
| Script | Legacy client module scan | `git grep -l "LegacyFxClient" -- "*.java" \| awk -F/ '{print $1"/"$2"/"$3}' \| sort -u` | Verified |
| Delegation | Retry policy survey across 4 payment modules | Summary folded into `./02-system-map.md` (no raw file dump) | Completed |

## Progressive disclosure & handoff
- **Working guide:** `./repo-guide.md` (112 lines; updated)
- **Session entry:** Read `./STATUS.md` -> `./index.md` -> `./repo-guide.md`
- **Flush triggers:** >15 files read, phase change, before broad search, or new landmine
- **Next step:** Run `repo-recon` scoped to `services/payments/` and refresh `index.md`.

## Gaps and unknowns
- Generated OpenAPI client stubs under `clients/gen/` are excluded from counts; confirm generator source during `feasibility-probe` (`[unverified]`).

## Related concepts
- [Engagement charter](./00-engagement.md)
- [System map](./02-system-map.md)
````

## Common traps

- **Grepping without counting** or using raw `grep -r .` that walks `.git/` and `node_modules/`.
- **Opening minified bundles or lockfiles** without checking `wc -lL` first.
- **Waiting for an unmeasurable "context feels full"** instead of flushing on concrete triggers (>15 files read, phase boundary).
- **Letting subagents dump file contents** back into parent context instead of cited conclusions.
