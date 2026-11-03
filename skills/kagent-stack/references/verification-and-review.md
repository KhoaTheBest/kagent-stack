# Verification, standards, and review reporting

## Trust hierarchy

1. Directly observed runtime behavior or fresh command output against the actual target.
2. Automated tests plus a checked failure mode/fixture.
3. Static code and types establishing a mechanism.
4. Docs, ADRs, issue and PR history establishing intent or rationale.
5. Agent assertion or unchecked intuition: never proof by itself.

A successful check proves only the behavior covered. For example, a compile succeeds without proving that scrolling is smooth. A unit test succeeds without proving a deployed workflow. A reviewer finding may be a meaningful code-supported risk even without a runnable exploit.

## Quality contract

Discover what the repo already enforces: test runner, type/lint checks, secrets scanning, dependency policy, CI, performance budgets, access control, backward compatibility, and release policy. Prefer exact commands from `CONTRIBUTING.md`, `CONSTRAINTS.md`, package scripts, and CI. Don't manufacture coverage thresholds. If no contract exists, propose a minimal one and ask to formalize it separately; do not silently add requirements or degrade the existing standard.

Default floor for advice and code review:

- Do not add known secrets or log private material.
- Do not bypass authorization, validation, or repository guards without an explicit, reviewed rationale.
- Do not suppress errors, skip/delete tests, or alter quality thresholds just to pass a check.
- Don't claim backwards compatibility when real callers or migration conditions haven't been assessed.
- Avoid unimplemented stubs and empty error handling in code promised as complete.

## Review finding severity

- **Blocker:** Exploitable trust-boundary failure, credible data loss, invariant violation, or broken intended behavior that makes merging unsafe.
- **Major:** Important behavioral correctness or operational issue with realistic conditions; should be fixed before release unless accepted with documented mitigation.
- **Moderate:** Material maintainability/reliability risk with a concrete future failure or high-cost consequence.
- **Minor:** A non-blocking improvement that meaningfully helps the reader or operation. Do not pad reviews with cosmetics.

Severity is a risk assessment, not a proof level; pair it with `VERIFIED`, `CODE-SUPPORTED`, or `HYPOTHESIS`.

## Review finding example

```text
[Major | CODE-SUPPORTED] Retry can apply the same update twice
Location: src/jobs/worker.ts:80-112
Mechanism: the handler commits the side effect before recording the completed attempt.
Scenario: a timeout after the commit causes replay.
Impact: duplicate billing or inconsistent counters, depending on the adapter.
Evidence: call ordering in the cited code; no integration replay was run.
Recommendation: use an idempotency key at the side-effect boundary and replay-test it.
```

## End-of-task report template

Keep it proportional. Short tasks may use four brief paragraphs. For complex work:

```text
Goal and outcome:
Relevant change or root cause:
Files / interfaces affected:
Verification:
  PASS — <exact command + meaningful observed output>
  FAIL — <command + error>
  NOT RUN — <check + reason>
  INCONCLUSIVE — <attempt + why the signal was insufficient>
  NOT AVAILABLE — <required tool / environment not accessible>
Remaining risks / assumptions:
Rollback or next decision (only if relevant):
```

Use exact, fresh results. If a command produces no relevant signal, say so. Prefer presenting a reproducible command and actual output over a numeric confidence estimate. Never fill missing values with plausible guesses.