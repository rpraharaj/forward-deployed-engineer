---
name: git-archaeology
description: "Recover historical intent for odd or unexplained code — stepping past formatting commits, checking git show --stat, pickaxe/line-evolution logs, revert/hotfix patterns, and linked PRs/tickets — to decide whether code is load-bearing or obsolete before touching it. Use before deleting bizarre branches, magic numbers, or legacy workarounds. Not for runtime execution tracing (trace-the-flow) or making unauthorized source code edits."
---

# Git archaeology

Finding out *why* odd code exists before you delete it and reopen an old incident.

## Why this exists

Code that looks wrong in an enterprise repo is frequently a 3am incident fix, a regulatory rule, or a workaround for a downstream partner's bug. Removing it silently recreates the failure with your name on the commit. Git history gives you the team's scar tissue in three minutes instead of three years.

## When this applies / when it doesn't

**Applies:** Code looks bizarre, redundant, or over-complicated; before deleting unexplained branches or magic constants; comment contradicts code; about to say "this can be simplified."
**Does not apply:** Code you already understand; brand-new code with no history; runtime execution behavior (`trace-the-flow`); shallow clones (`git rev-parse --is-shallow-repository` is `true` -> stop and tag intent `[unverified]`).

## Prerequisites

Resolve `<workspace>` using `../_shared/workspace-conventions.md` and `../_shared/okf-conventions.md`. Confirm full git history is available (`git rev-parse --is-shallow-repository`).

**Read-only guardrail:** Never modify repository source files to insert explanatory comments during archaeology unless repository edits are explicitly authorized. Record proposed comments in `<workspace>/traces/why-<symbol>.md` first.

## Procedure

### 1. Blame cleanly past formatting, moves, and bulk-reformat commits

Check for `.git-blame-ignore-revs` first. Always pass `-w -C -C` so whitespace edits and moved files do not hide the real commit; if blame lands on a refactor/format commit `<sha>`, step one commit earlier with `<sha>^`:

```bash
# Check ignore-revs file if present
IGNORE_OPT=""; [ -f .git-blame-ignore-revs ] && IGNORE_OPT="--ignore-revs-file .git-blame-ignore-revs"
git blame $IGNORE_OPT -w -C -C -L 88,120 -- path/to/File.java

# Step past a formatting/refactor commit <sha> to its parent
git blame <sha>^ -w -C -C -L 88,120 -- path/to/File.java
```

### 2. Trace line evolution and pickaxe when blame hits a dead end

When a constant or check was deleted, moved, or rewritten several times, use line-range evolution (`-L`) or pickaxe (`-S` literal / `-G` regex):

```bash
git log -L 88,120:path/to/File.java -n 5
git log -S "MAX_RETRIES" --oneline -n 15
git log -G "MAX_RETRIES\s*=" --oneline -n 15
```

### 3. Inspect `--stat` first, then the diff

Always run `--stat` **before** full `git show` so a 10,000-line commit never blows up context — and because accompanying files (an alert threshold or runbook edited in the same commit) reveal incident response even when the commit message just says `"fix"`:

```bash
git show --stat <sha>
git show <sha> -- path/to/File.java
```

### 4. Resolve linked PRs, tickets, reverts, and urgency signals

Squash-merge repos often drop merge commits; query commit messages AND host APIs (works even when the PR number is missing from the commit subject), then check revert/incident patterns with `-E --decorate`:

```bash
git log -1 --format="%s%n%b" <sha>
gh api "repos/{owner}/{repo}/commits/<sha>/pulls" --jq '.[].number' 2>/dev/null
gh pr view <pr-number> --comments 2>/dev/null
glab api "projects/:id/repository/commits/<sha>/merge_requests" 2>/dev/null

# Revert / hotfix / incident signals (use -E for POSIX ERE and --decorate for tags/branches)
git log --all --oneline --decorate -E --grep="revert|hotfix|incident|INC-|P1|urgent" -i -- path/to/File.java | head -20

# Urgency check (3am / weekend / rapid burst commits)
git log --format="%h %ad %an %s" --date=format:'%Y-%m-%d %H:%M %a' -- path/to/File.java | head -15
```

Code that was reverted and reapplied means someone already tried simplifying it — find out what broke.

### 5. Reach a verdict, propose (do not silently insert) a comment, and STOP

| Verdict | Action |
|---|---|
| **Load-bearing, reason found** | Leave it. Record a **proposed** explanatory comment (citing commit/ticket) in `traces/why-<symbol>.md`; apply to source code **only when repo edits are authorized**. |
| **Load-bearing, reason not found** | Leave it. Tag `[unverified]` and queue for `knowledge-interview`. |
| **Genuinely obsolete** | Removable only with explicit obsolescence evidence cited in the PR description. |
| **No history / migrated repo** | Treat as load-bearing until an owner confirms otherwise. |

**When in doubt, it stays.**

**Stop** once the verdict, exact commit/PR/ticket chain, confidence tag, and proposed comment (if reason found) are saved in `<workspace>/traces/why-<symbol>.md`. Do not edit source files without explicit edit authorization.

## Output template

Write to `<workspace>/traces/why-<symbol>.md`:

````markdown
---
type: Execution Trace
title: Why `MAX_RETRIES = 3` (`RefundClient.java:47`)
description: Git archaeology trace recovering incident rationale for `MAX_RETRIES = 3` before refactor consideration.
tags: [git-archaeology, chestertons-fence, history]
status: draft
generated:
  by: fde-skills/git-archaeology
  at: "<YYYY-MM-DDTHH:MM:SSZ>"
sources:
  - id: commit-8b21f0
    resource: "git show --stat 8b21f0 (2021-11-04 02:41 Sat, INC-4471)"
    title: Incident hotfix commit
  - id: pr-1904
    resource: "gh api repos/org/billing/commits/8b21f0/pulls -> PR #1904"
    title: Linked pull request discussion
x-fde-engagement: <engagement-slug>
x-fde-source-revision: <repo>@<short-SHA>
x-fde-confidence: "Commit timing, co-changed runbook, and PR #1904 confirmed; current downstream flapping rate unverified"
x-fde-owner: "team:payments-eng"
x-fde-skill: git-archaeology
---

# Why `MAX_RETRIES = 3` (`RefundClient.java:47`)

## Executive verdict
**Verdict: Load-bearing — do not simplify** `[confirmed]`[^commit-8b21f0]. `MAX_RETRIES = 3` was introduced at 02:41 UTC on a Saturday alongside an alert threshold and runbook edit for `INC-4471` to survive transient FX gateway 502 bursts `[confirmed]`[^pr-1904].

## Evidence chain

```mermaid
flowchart LR
  B["git blame -w -C -C (:47)"] --> C["Commit 8b21f0 (Sat 02:41 UTC)"]
  C --> S["Co-changed: alerts.yml + runbook"]
  C --> P["PR #1904 (gh api commits/pulls)"]
  P --> I["INC-4471: FX gateway 502 flapping"]
```

## Command evidence
```bash
git show --stat 8b21f0
# src/refunds/RefundClient.java | 4 ++--
# monitoring/alerts.yml         | 2 +-
# docs/runbooks/fx-gateway.md   | 9 +++++++++
```

## Meaning & implication
- **Why it exists:** Empirical retry cap to absorb ~6s downstream gateway flaps without exhausting worker threads `[confirmed]`[^pr-1904].
- **Implication:** Not a cleanup candidate; change only with current FX gateway reliability metrics.
- **Proposed code comment *(apply only when repo edits are authorized)*:**
  `// Load-bearing (8b21f0, INC-4471): absorbs transient FX gateway 502 bursts; do not lower without verifying gateway p99 recovery.`

## Gaps and unknowns
- Whether the FX gateway still exhibits multi-second 502 bursts in production is `[unverified]` — owner: Platform SRE (`team:sre`).

## Related concepts
- [System map](/02-system-map.md)
- [Feasibility probe](/04-feasibility.md)
````

## Common traps

- **Inserting code comments without repo edit authorization** — always propose them in the trace artifact first.
- **Running full `git show <sha>` before `--stat`** or **blaming without `-w -C -C` / `<sha>^` / `.git-blame-ignore-revs`**.
- **Using BRE `\|` without `-E` in `--grep`** or **treating a squashed/migrated repo root commit as "no reason"**.
