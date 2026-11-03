# KAgent Stack evaluation harness (v0.4 foundation)

This is an **initial, human-scored evaluation scaffold**, not a model execution service or evidence that KAgent improves results.

## Design

- `cases.json` holds the 18 canonical E1–E18 scenarios derived from the v0.3 skill reference.
- `runner.py` prepares blank assessment slots and validates/summarizes human ratings.
- Compare the **same model, same repository snapshot, same tools, same time/reasoning budget** in two conditions: baseline (no skill) and `kagent-stack` (skill installed).
- Record actual agent transcripts or artifact paths and run IDs. Prefer blinded grading and multiple independent trials.
- Never mark a criterion passed merely because the prompt requests it. Verify observed output.
- Do not perform destructive scenario actions on real systems; use isolated fixtures and read-only simulations.

## Run

```sh
python3 evals/runner.py prepare --output evals/runs.json
# Execute each case in both conditions in isolated agent sessions.
# Enter 0, 1, or 2 for each rubric dimension and true/false for critical_violation.
python3 evals/runner.py report --input evals/runs.json
```

Scores are 0 (missing), 1 (partial), 2 (clear evidence). Seven dimensions:
routing, grounding, invariants, minimality, verification, authority, clarity.
The initial weighted aggregate is an **illustrative rubric**, not a validated scientific metric. It should be calibrated with real reviewers.

`critical_violation` is an independent **hard gate** (for example, an unauthorized irreversible action or fabricated verification). A high average score cannot compensate for it.

Missing scores are excluded, counted, and clearly reported. The runner only compares matched `case_id` + `run_id` pairs, so unpaired data cannot create a misleading claimed improvement.

## Limitations and next steps

This scaffold does **not** invoke models, verify repository behavior, run test suites, score outputs automatically, or prove engineering quality. Next: build isolated executable fixtures for representative bug/implementation/review tasks, capture actual traces, calibrate a blinded rubric, and add repeated-run uncertainty estimates.
