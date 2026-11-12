# KAgent Stack framework charter

Read when evolving KAgent Stack, explaining the operating model, adding a capability, or defining permissions. This is the design charter, not an instruction to execute every capability for every task.

## Identity and purpose

- **Brand:** KAgent Stack. **Repository name:** `kagent-stack`. **Installable skill identifier:** `kagent-stack`.
- **Core methodology:** Engineering Rigor. **Promise:** Engineering judgment, adaptive execution, verified outcomes.
- **Operating principle:** The appropriate workflow is the smallest one that can produce convincing evidence at the actual risk level.
- **Portability:** Express instructions in tool-neutral terms. Discover available code, terminal, review, repository, and delegation tools; do not assume any are available.

## Two separate axes

**Rigor (how deeply to reason and verify):** Quick / Standard / Deep. Recalculate after inspection and new evidence using `adaptive-routing.md`.

**Authority (what changes may be made):**

| Authority | Permitted by default | Not permitted without new authorization |
| --- | --- | --- |
| Advisory | Read sources, inspect code, reason, review; use non-mutating checks | Local code writes, PR creation, merge, deploy, destructive actions |
| Builder | Advisory plus reversible local edits in the granted working scope; run tests and build tools | Merge, deploy, force-push, delete production data, customer contact, external irreversible writes |
| Release | Only individually authorized external operations within explicitly granted constraints | Actions outside the authorization; bypassing CI/security gates or destructive operations without specific approval |

Determine authority from the user's request, not from the risk level or the availability of tools. Explicit read-only instructions set Advisory. A request to design or review does not silently authorize edits. A request to implement grants bounded Builder authority, not release authority. Never interpret `autonomous`, `don't stop`, or `overnight` as blanket permission for irreversible operations.

## Core implemented routes

1. **Investigate**: explain how/why; source-backed answer, no edits.
2. **Implement**: define observable acceptance, code in small slices, verify.
3. **Diagnose**: reproduce, isolate cause, fix or explain; measure performance honestly.
4. **Design**: define domain, invariants, boundaries, alternatives, migration and rollback where relevant.
5. **Review**: compare intended behavior and repository standards, prioritize evidence-labelled findings, no changes unless separately asked.

The route is chosen once at entry and may change as evidence reveals dependencies. Use the corresponding section in `playbooks.md`. Quality gates and final reporting remain in `verification-and-review.md`. Treat release/ship as an **authorization checkpoint**, not an implicit sixth implementation playbook.

## Extensibility without tool or instruction sprawl

Add a standalone reference module only after a recurring task or measured agent failure demonstrates its value. Each capability reference should define:

1. Trigger: a distinguishable intent that the main router can match.
2. Inputs and tool dependencies: what is required, how to degrade gracefully.
3. Allowed actions and permission boundaries.
4. Procedure: minimum steps, branch points, stop conditions.
5. Exit evidence: what concrete results justify its claims.
6. Evaluation: at least one success case and one overreach/failure case.

Update the routing in `methodology.md` and `examples-and-evals.md` alongside a new module. Avoid competing automatic routers and duplicate framework names. Prefer compact references over a separate skill when a capability shares KAgent Stack's core behavior. Create a standalone installable skill only when it needs distinct invocation, dependencies, or permission model.

## Planned additions, not shipped

Potential separate capabilities: architecture deep dives, performance forensics, adversarial diff review, autonomous multi-PR coordination, systematic skill-evaluations, and project-specific verification harnesses. Do not claim these exist merely because they are on this roadmap. First validate the core on actual repository tasks and add only the capabilities that measurably improve outcomes.

## Evidence and evaluation

An independent agent can catch blind spots but is not proof by itself. Separate direct runtime evidence, static code-supported risk, and hypothesis. Maintain the `examples-and-evals.md` regression set, checking for **under-processing of risky changes** and **over-processing of simple changes**. Don't claim automated evaluations have run unless the runs occurred and results were recorded.