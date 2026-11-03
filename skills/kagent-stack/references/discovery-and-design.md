# Discovery and design discipline

Read this when the intent, domain, interface, or system boundaries are unclear.

## Start from the real system

1. Locate the entry point and trace the relevant path from caller to side effect, storage, rendering, or response. Note the actual source of truth and the tests already covering it.
2. Locate existing contract files: project instructions, `CONTRIBUTING.md`, `CONSTRAINTS.md`, `GLOSSARY.md`, relevant ADRs, schemas, runtime or API docs. Repository-specific requirements override generic preferences, except higher-priority safety rules.
3. State separately: facts observed in code; user-stated goals; unknowns; design choices that require a human. Do not interrogate the user about discoverable facts.

## Clarify only consequential ambiguities

When a term has multiple possible meanings (for example, "session" means a browser tab, an authenticated login, or an active remote control connection), propose precise candidate definitions, show one concrete edge case that distinguishes them, and ask which behavior is intended. Prefer one high-leverage question at a time. If the user is unavailable and the decision is reversible, choose the safest minimal assumption and label it.

## Model before building

For stateful or boundary-spanning work, write a short model:

- Entities and canonical names; identities and lifetimes.
- Invariants and invalid states; which boundary prevents each invalid state.
- Ownership: who can read or write which state and when.
- Interfaces: what callers need to know, including errors and performance implications.
- Failure modes: partial writes, timeouts, retries, races, permissions, offline transitions.

Prefer behavior hidden behind a stable, small interface over shallow pass-through layers. Do not create an abstraction for hypothetical consumers. Choose state machines, tagged variants, or typed domain models when they eliminate scattered conditionals. Don't force them onto simple code.

## Compare approaches proportionally

For standard work, record one preferred approach and why it fits the existing codebase. For high-risk or contested design, compare at least two feasible approaches on correctness, operational impact, complexity, reversibility, and testability. A small executable spike is better than theoretical debate when the choice depends on measurable runtime behavior. Treat a spike as disposable unless explicitly promoted.

## Persistent documents

- Update a domain glossary only after resolving a real terminology distinction, not to memorialize an assumption.
- Write a short ADR only if all apply: a costly-to-reverse decision, realistic competing options, and future maintainers needing the rationale.
- Preserve compatibility requirements only when there are real consumers; name them. For migrations, plan how callers transition and how legacy paths are eventually removed.

## Compact design note

```text
Goal:
Current mechanism/evidence:
Domain model and invariants:
Options and trade-offs:
Chosen approach and why:
Observable acceptance criteria:
Risks and reversal path:
```