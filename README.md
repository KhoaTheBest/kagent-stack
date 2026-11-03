# KAgent Stack

**Engineering judgment. Adaptive execution. Verified outcomes.**

KAgent Stack is a portable, personal engineering framework that teaches an AI coding agent *how to approach software work*, not which model to impersonate or how much code to produce. The core methodology is **Engineering Rigor**, developed from ideas in PStack, Superpowers, Matt Pocock's skills, and Addy Osmani's agent skills.

- **Brand:** KAgent Stack
- **Suggested GitHub repository:** `kagent-stack`
- **Installable skill:** `kagent-stack` (`skills/kagent-stack/SKILL.md`)
- **Release:** v0.3.1 (KAgent Stack naming edition)

## What is included now

One core skill, five implemented task routes, three proportional rigor tiers, a separate action-authority model, and focused references for requirements, design, verification, and behavioral evaluation. The design **does not require** a proprietary model, subagent feature, or external connector.

| Route | Primary job | Example |
| --- | --- | --- |
| Investigate | Explain real behavior with evidence | Why does session cancellation fan out? |
| Implement | Build an observable change in checked slices | Add editor keyboard shortcut |
| Diagnose | Reproduce → explain cause → fix → verify | Canvas scroll drift, flaky replay, slow list |
| Design | Clarify domain, boundaries, trade-offs | Design idempotent offline sync |
| Review | Evaluate intent, standards, security, reliability | Review a PR or architecture document |

The agent chooses **Quick**, **Standard**, or **Deep** engineering rigor based on actual uncertainty, impact, blast radius, and reversibility. It separately respects **Advisory**, **Builder**, and explicitly authorized **Release** action boundaries.

## Usage

Install the `skills/kagent-stack/` directory using the skill installation instructions for your host. Package the installable skill as `skill.zip` where the host supports ZIP uploads. Exact slash-command syntax varies by tool; when in doubt, explicitly prompt **“Use KAgent Stack to…”**.

```text
Use KAgent Stack to investigate why the canvas scroll drifts every 750 ms.
Reproduce the issue before changing code. Show what you actually verified.
```

```text
Use KAgent Stack to review this architecture plan. No edits.
Challenge state ownership, concurrency, migrations, and failure handling.
Separate verified findings from plausible risks.
```

```text
Use KAgent Stack to implement an editor feature.
Choose proportional rigor, work in verifiable slices, and summarize
checks that actually ran.
```

## File map

- `skills/kagent-stack/SKILL.md`: entrypoint, intent routing, adaptive rigor and operating contract.
- `skills/kagent-stack/references/framework-charter.md`: identity, action permissions, capability-extension contract, roadmap.
- `skills/kagent-stack/references/adaptive-routing.md`: Quick / Standard / Deep risk policy and examples.
- `skills/kagent-stack/references/playbooks.md`: the five implemented task procedures.
- `skills/kagent-stack/references/discovery-and-design.md`: domain modeling, interfaces, consequential ambiguity.
- `skills/kagent-stack/references/verification-and-review.md`: quality contract, evidence hierarchy, review findings.
- `skills/kagent-stack/references/examples-and-evals.md`: manual behavior tests and usage examples.
- `skills/kagent-stack/agents/openai.yaml`: UI metadata.

## Roadmap and constraints

Keep this as **one installable core skill** until a capability genuinely needs its own invocation and checks. Candidate extensions include performance forensics, architecture analysis, adversarial code review, multi-PR execution, and a repeatable evaluation harness; these are **not yet separate shipped skills**.

The framework does not grant permission to merge, deploy, delete data, contact customers, bypass security gates, or execute destructive production operations. No skill instruction can substitute for actual repository tools or runtime evidence.

## Inspirations

- [PStack](https://github.com/cursor/plugins/tree/main/pstack): evidence-driven engineering, minimal fixes, selective parallel agents.
- [Superpowers](https://github.com/obra/superpowers): requirements clarity, small units, test-first feedback, verification.
- [Matt Pocock's skills](https://github.com/mattpocock/skills): domain modeling, deep interfaces, two-axis review.
- [Addy Osmani's agent skills](https://github.com/addyosmani/agent-skills): persistent constraints, production quality and engineering standards.

KAgent Stack is an original synthesis, not an official project or affiliation of these authors. The name **KAgent Stack** may be confused with the unrelated [kagent Kubernetes agent project](https://github.com/kagent-dev/kagent); check naming and trademark clearance before publishing a public product.

## Verification status

Package format and references can be validated mechanically. Agent behavior and effectiveness on live engineering tasks require actual evaluations; no performance improvements are claimed yet.