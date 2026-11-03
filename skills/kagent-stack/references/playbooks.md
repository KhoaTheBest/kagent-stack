# Task playbooks

Select the smallest route that matches the goal. These steps are conditional, not a universal checklist. Each route ends with the output and verification requirements in the entrypoint.

## Investigate

For read-only architecture, "how", "why", and "are we sure" questions.

1. State the precise question and the level of confidence needed.
2. Inspect the actual execution path, tests, configuration, commit or issue context if available. Corroborate historical "why" claims with decision records or source history; code alone usually proves how, not motivation.
3. Trace one concrete example end-to-end; name the source of truth, state transitions, failures, and boundaries.
4. Explain the answer at two levels: plain-language mechanism and technical evidence. Mark inferences and missing sources.
5. Make no modifications unless explicitly asked.

Exit condition: answer supported by sources, or a clearly stated gap and next probe.

## Implement

For new user-visible or developer-visible behavior.

1. State expected behavior as 2–5 observable examples, including one error/edge case. Match existing conventions and quality gates.
2. Identify data entities and the smallest interface that owns the behavior. If ambiguity changes product behavior, obtain a decision before implementing.
3. For standard/high-risk changes, sketch a small stepwise plan where every step has a check and independently useful state; high-risk changes also need a rollback/compatibility path.
4. Write a behavior-level failing test first where feasible and cheap. Otherwise explain the chosen validation method.
5. Implement the smallest coherent vertical slice. Avoid speculative reuse, extra dependencies, and broad cleanup unrelated to the goal.
6. Run targeted tests, then relevant wider checks and an end-to-end or real-surface check when available. Compare each acceptance example to evidence.
7. Review the diff for hidden compatibility changes, unsafe defaults, and unused code before reporting.

Exit condition: checks substantiate promised behavior, or explicit `INCONCLUSIVE`/`NOT RUN` limitations.

## Diagnose

For bugs, flaky failures, runtime anomalies, and performance regressions.

1. Establish a reproduction on the affected surface; capture input, environment, expected/actual output, and frequency. If impossible, state why and build the narrowest available probe.
2. Trace the first observable divergence. Form competing hypotheses; instrument or compare cases that distinguish them. Do not ship "just in case" guards without evidence.
3. Establish causal mechanism. For performance, record baseline, workload, run count, variability, and suspected limiter before optimizing; avoid mixing configuration changes into the comparison.
4. Fix the responsible boundary or invariant with the smallest patch. Add a regression check. Prefer a red-green cycle if feasible.
5. Rerun the original reproduction on the matching surface, targeted tests, and relevant regressions. For performance, use same methodology before/after and discuss variability.
6. Report initial symptom, cause, minimal fix, exact before/after evidence, and unresolved triggering conditions.

Exit condition: original symptom demonstrably resolved; otherwise report partial/inconclusive results, never "fixed".

## Design

For architecture, refactoring, migrations, state modeling, and API changes.

1. Start with the current architecture, real callers, and actual constraints. Write down the reason change is needed and the intended non-change guarantees.
2. Identify invariants, state ownership, failure and retry semantics, and public interfaces. Challenge whether deleting an existing layer would meet the goal.
3. Compare plausible designs proportionally to risk. For uncertain runtime claims, build a limited spike; do not let an untested diagram decide measured behavior.
4. For behavior-preserving refactors, pin observable checks before structural changes. For migrations, specify compatibility window, data movement, rollback, and eventual deletion of legacy paths.
5. If implementation is requested, migrate in verifiable slices with explicit checks. If only review/design is requested, do not silently implement.
6. Record one brief decision and its evidence. Add an ADR only under the entrypoint's criteria.

Exit condition: implementable architecture with named invariants and checks, or verified refactor.

## Review

For PRs, diffs, architecture plans, and security audits.

1. Pin the scope (commit base, files, PR, or document). Detect the intended behavior from issue/spec, and repository standards; don't invent either. If the spec is absent, record that limitation.
2. Review independently along two axes: **intent correctness** (what should happen) and **engineering health** (what should be maintained). Within them assess security, performance, reliability, and operational risk if applicable.
3. Prioritize defects that affect observable behavior, break invariants, cross trust boundaries, or expose a real failure mode. For each finding include location, mechanism, scenario, impact, and smallest reasonable repair.
4. Reproduce significant findings with a test or targeted command where possible. Label each as `VERIFIED`, `CODE-SUPPORTED`, or `HYPOTHESIS`; no evidence implies no definitive claim. Do not drop a serious security or concurrency risk merely because exploitation is hard to reproduce.
5. Check whether CI/test gates were actually run. Never assume green status from a bot's summary. Avoid stylistic nitpicks already covered by tools or justified by repo standards.
6. Return blockers first, then non-blockers, positive observations if useful, and precise coverage gaps. Make no edits in a read-only review.

Exit condition: actionable, prioritized findings with evidence levels and coverage limits.

## Multi-step coordination, only when warranted

Use independent agents for disjoint directories/components, competing designs, or adversarial review. Assign separate worktrees/branches to code writers when possible. Avoid concurrent writes to the same file or shared mutable resources. Give every delegate: the goal, scope, allowed tools/actions, baseline, expected artifacts, checks, and reporting format. The lead owns integration and reruns relevant verification. If no subagent facility exists, execute sequentially without implying a swarm ran.