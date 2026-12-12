# Changelog

## 0.3.0 (2026-12-12)

- Added [guided setup and read-only checks](docs/agent-setup.md), skill search and a no-copy route for customer projects.
- Added [three offline exercises](examples/README.md), [ten engagement playbooks](playbooks/README.md), onboarding guides, handover and decision templates.
- Added a multi-session status record and clarified human authority for communication and delivery.
- Includes the earlier 0.2.0 draft changes below. For older installations read the [migration guide](docs/integrations.md#updating-an-installation).

## 0.2.0 (earlier unreleased draft)

### New procedures

- Added [15 experimental skills](USAGE.md#wave-6) for a total of 65 across eight packs. The new `fde-engage` pack covers workshops, prototypes, demos and production transition. AI gains six skills, product gains three and data gains two.
- Starter and core membership stay unchanged. The AI delivery profile now has 42 skills, enterprise has 49 and full has 65. Preview existing selections with `--dry-run` before updating.
- Recorded [paired synthetic exercises](VALIDATION.md#run-19--wave-6-procedure-trials) for every addition.

### Installation

- Added five [profiles](docs/integrations.md#profiles-and-naming), optional `fde-` naming, personal collision warnings, previews, drift checks and updates with a versioned manifest.
- Old installations remain usable. Identical existing folders are skipped. Review changed or untracked copies before [migrating](docs/integrations.md#updating-an-installation). Keep the manifest and installed folders together.
- The local installer includes data-shape examples for standalone data work. Separate plugins need the core resource or checkout.

### Procedures

- Workspace discovery checks only the project and its exact sibling. Multiple candidates require an explicit choice. Check older charters for identity and location before reuse.
- One recursive manifest inventory covers top-level and nested builds. Release decisions compare evidence with the actual candidate, including approval scope and rollback rehearsal.
- Added guidance for role-based contact records, preserving local edits and isolated mutation checks.

### Evaluation

- Recorded [15 paired synthetic trials](VALIDATION.md#run-19--wave-6-procedure-trials), one for each new skill, with separate reports from agents working with and without the procedure.
- Added offline CI, archive verification and [three worked handoffs](VALIDATION.md#run-18--local-reliability-and-engagement-walkthroughs).
- The trigger suite has 120 distinct prompts. R05 now requires an explicit negative and ordered pairs require both selections. Scores from different protocols should be reported separately.
- Results default to timestamped files in `eval/runs/`. Existing archives remain protected. See the [contributor guide](CONTRIBUTING.md#test-portability-and-triggering).

## 0.1.0

The original pack manifests used this version. Historical trials and later additions are recorded in [the validation history](VALIDATION.md).
