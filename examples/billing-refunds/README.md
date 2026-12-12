# Billing refunds

[Start here](../../START-HERE.md) · [Assignment](project/BRIEF.md) · [Review guide](expected.md)

From the library root, create a fresh practice copy. Use a different folder name for a repeat attempt.

```bash
python3 scripts/setup.py --practice billing-refunds --project ../practice-billing-refunds --apply
cd ../practice-billing-refunds
python3 -B -m unittest -v
python3 -B app.py
```

## Round one · investigate

Open the copy. Read BRIEF.md and keep the later decision and checks out of the assessment. Use the printed orientation prompt. Ask for the following in separate steps, reviewing each file before continuing.

1. `repo-recon` — Trace the returned record into the exporter. What happens if only the currency field changes? Which owner can confirm the consumer contract?
2. `requirements-to-spec` — draft a normal case and an exception. Identify the business rule only the owner can confirm.
3. `feasibility-probe` and `blast-radius` — point to the code and reproduce the behavior. List what the local example cannot establish.
4. `stakeholder-brief` — request one decision. Draft only. Compare the result to the [review guide](expected.md) before revealing the owner's answer.

## Round two · change the copy

Read DECISION.md as new evidence. Record what changed in the requirements and feasibility report. Run `python3 -B acceptance.py` and explain the expected initial failures. Leave the checks unchanged.

Billing starts with eight assessment skills. For agent-assisted implementation, return to the **library root** in a separate terminal and expand the copy. Adjust the target if you chose another practice path.

```bash
python3 scripts/setup.py --project ../practice-billing-refunds --track core --apply
python3 scripts/doctor.py --project ../practice-billing-refunds --track core
```

Restart skill discovery. In manual mode use the core procedures directly. Continue in the practice copy.

Use `safe-change` after checking impact and baseline coverage, or implement the decision yourself. Keep the settlement format stable.

```bash
python3 -B -m unittest -v
python3 -B acceptance.py
python3 -B app.py
```

## Round three · hand over

Use `verification-plan` to record the results. In STATUS.md link to them and identify the next owner. Reopen in a fresh session and explain what remains blocked using only the files. No release is expected. [Score the exercise](expected.md) and [record where you got stuck](../../guides/first-run-review.md).
