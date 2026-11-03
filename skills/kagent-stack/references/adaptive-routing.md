# Adaptive routing: balanced execution policy

Load this when a task's appropriate depth is unclear, when risk changes during execution, or when evaluating whether the skill over- or under-processed a task. Rigor is **not** a numeric score; choose the smallest sufficient level and let serious risks override apparent task size.

## Risk scan (read before choosing)

| Question | Low-risk signal | Escalation signal |
| --- | --- | --- |
| **Uncertainty** | Repro, desired outcome, and relevant code path are known | Unknown behavior, conflicting evidence, ambiguous invariant, missing acceptance criteria |
| **Blast radius** | Single internal implementation with bounded callers | Public API, shared subsystem, multiple clients, distributed process, or persistent data |
| **Impact** | Cosmetic or easily contained functional issue | Privacy, authorization, billing, data loss, security, availability, or material user impact |
| **Reversibility** | Local change with instant safe rollback | Schema/data migration, external side effect, rollout with irrecoverable state, costly downgrade |

### Selection rules

1. **Quick** when all four are low, and no mandatory repository control requires more. Don't demand ADRs, agents, broad lint sweeps, or approval for ordinary reversible edits.
2. **Standard** when requirements or integration touch several components but risk is bounded. Spend effort on the relevant interfaces and failure modes; a concise acceptance note is enough.
3. **Deep** when any important high-risk signal exists. Address correctness and safety even if the diff is tiny. Deep review/design does **not** automatically permit edits, release, or production actions.
4. **Investigate first** when it is unclear what is actually broken or desired. Questions should resolve product choices; source reads, probes, and experiments should resolve discoverable facts.
5. **Reduce level after proof** when an initially scary scenario is ruled out. Record the reason briefly; don't persist with a high-ceremony process to justify prior planning.

## Effort budgets and exit conditions

| Level | Preparation | Execution | Evidence necessary before status claim |
| --- | --- | --- | --- |
| Quick | Relevant code and nearby test | Small direct fix or answer | Closest appropriate command, inspection, or observed result; say if unavailable |
| Standard | A few explicit acceptance cases; concise plan if steps depend | Checked vertical slices | Targeted tests plus one relevant boundary/integration check when feasible; diff reviewed |
| Deep | Invariants, threat/failure scenarios, options, compatibility and rollback | Safe staged increments; independent reviewer for contested assumptions if supported | Checks for high-impact behavior or failure modes, relevant system-level verification, documented gaps; irreversible work authorized |

These budgets apply to **requested work only**. Read-only questions do not need fabricated build/test runs; a PR review does not require altering code. Do not equate number of tests with relevance of tests.

## When to stop, switch, or ask

- **Stop** if code or experiments disprove the requested change's premise. Explain evidence and propose no edit.
- **Switch** to Diagnose for observable defects, Investigate for unknown mechanisms, or Design for a newly exposed cross-boundary contract; return to Implement only when the dependency is resolved.
- **Ask one decisive question** when requirements conflict and a wrong choice changes product behavior, sensitive data handling, or contract semantics. State the practical alternatives. For reversible details, make a disclosed assumption.
- **Pause for authorization** before merging, deploying, force-pushing, contacting external parties, or destructive production changes. Autonomy over coding work is not blanket authority over external effects.
- **Escalate** if a small change unexpectedly touches auth, access checks, shared state, retries, schema, data integrity, a public interface, or a hard-to-rollback operation.
- **De-escalate** if inspection proves the change isolated, tests give a clear signal, and the feared dependency is absent.

## Distinguish sound independence from ceremony

Use a second agent/model when its independent view could plausibly change the decision: adversarial review for sensitive changes, competing approaches for a contested design, or separate workstreams with independent ownership. Do not parallelize tiny edits, repeat the same analysis without new evidence, or count consensus as proof. When no review agent is available, clearly describe what was self-reviewed.

## Representative decisions

| User request | Route and tier | Why |
| --- | --- | --- |
| "Fix a typo in a CLI error" | Implement · Quick | No domain redesign needed; check exact output |
| "Change one auth guard" | Implement or Review · Deep | Trust boundary overrides tiny diff size |
| "Why does canvas scroll drift every 750ms?" | Diagnose · Standard, potentially Deep | Repro and inspect runtime; escalate if concurrency/shared state is involved |
| "Rename a private TypeScript function" | Design/Implement · Quick | Local refactor, targeted type/test check |
| "Add an editor keyboard shortcut" | Implement · Standard | User-visible interaction and existing bindings; verify actual surface |
| "Migrate customer conversations between databases" | Design → Implement · Deep | Persistent state, clients, reconciliation and rollback |
| "Review this PR, no edits" | Review · tier determined by content | Read-only boundary is absolute; cite findings and limitations |
| "Is our idempotency strategy safe?" | Investigate/Review · Deep | Examine retry ordering and conflicting state transitions |