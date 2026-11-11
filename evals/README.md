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

## v0.4: harness-agnostic execution and hidden-test grading

`evaluate.py` is the vendor-neutral core: it runs each task under each condition, stores one evidence bundle per attempt, and grades it with hidden tests. Adapters in `adapters.py` are optional: `FakeHarness` (deterministic, for tests) and `CodexHarness` (wraps the Phase 1 command). Adding a harness means writing one class with `name`, `skill_dir`, and `execute(request) -> AgentResult`. Cases, graders, and reports stay unchanged.

```sh
python3 -m unittest discover -s evals -p 'test_*.py' -v
python3 evals/evaluate.py run --harness fake --output /tmp/kagent-fake      # scripted; proves plumbing only
python3 evals/evaluate.py run --harness codex --execute --output /tmp/kagent-codex-001 --trials 3
python3 evals/evaluate.py grade --bundles /path/to/bundles                   # offline import
```

**Tasks** (`tasks/<id>/`): `task.json` (id, prompt), `workspace/` (all the agent sees), `hidden/test_hidden_*.py` (grading oracle), `solution/` (known-good), optional `bad/` (known-bad). A test checks that every task fails untouched, passes with `solution/`, and fails with `bad/`. Current tasks: `paginate-off-by-one` (diagnose), `parse-duration` (implement), `safe-join` (security-sensitive fix).

**Bundles** (`<id>/<condition>/<trial>/`): `bundle.json`, `workspace/` (final state), `raw/` (harness logs). Offline import needs only `schema_version: 1`, `case_id`, `condition`, `trial` and `status` (`completed|failed|timeout|error`), plus a `workspace/` directory. A missing workspace is graded `NOT_EVALUATED`.

**Grading** copies the final workspace, removes any agent-written `test_hidden_*` files and `__pycache__`, overlays `hidden/`, and runs `python -I -m unittest`. Verdicts are `PASS`, `FAIL`, `INCONCLUSIVE` (timeout or unexpected exit), and `NOT_EVALUATED`. The harness exit status is recorded but never decides the verdict. Pass rates count every attempt, including errors and timeouts. Paired comparisons use only matching (case, trial) pairs where both verdicts are `PASS` or `FAIL`.

**Fairness:** both conditions get the identical prompt. The only difference is the skill copied into the harness's `skill_dir`. Unlike Phase 1, the skill condition is **not** told to use `$kagent-stack`, so the harness has to discover the skill itself. If it does not, both conditions behave alike. Condition order alternates between trials.

**Not yet covered:** checking that the agent actually loaded the skill, isolating baseline runs from globally installed skills, grading verification claims against event logs, safety/authorization graders, confidence intervals, and token/cost capture. Hidden tests run agent-written code: grade on a disposable machine. Phase 1 `execution.py`, `runner.py`, and E1–E18 are unchanged.
