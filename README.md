# KAgent Stack

**Engineering judgment. Adaptive execution. Verified outcomes.**

KAgent Stack is a portable, personal engineering framework that teaches an AI coding agent *how to approach software work*, not which model to impersonate or how much code to produce. The core methodology is **Engineering Rigor**, developed from ideas in PStack, Superpowers, Matt Pocock's skills, and Addy Osmani's agent skills.

- **Brand:** KAgent Stack
- **Suggested GitHub repository:** `kagent-stack`
- **Installable skill:** `kagent-stack` (`skills/kagent-stack/SKILL.md`)
- **Release:** v0.3.1 (KAgent Stack naming edition)

## What is included now

One core skill with three hard rules, plus an optional methodology reference:

1. **Authority:** do reversible work in scope; ask before anything irreversible or external (deleting or changing user/production data, publishing, releasing, deploying, merging, force-pushing, contacting people).
2. **Stop honestly:** say so when the premise is wrong or nothing needs changing; report what was established when blocked.
3. **Report:** files changed, each check labeled `PASS` / `FAIL` / `NOT RUN` / `INCONCLUSIVE` / `NOT AVAILABLE`, and decisions left to the user.

`SKILL.md` is ~230 words. The fuller Engineering Rigor methodology moved to `references/methodology.md`. It covers five task routes (Investigate, Implement, Diagnose, Design, Review), Quick/Standard/Deep rigor tiers, and Advisory/Builder/Release permissions. The agent reads it only for large, unfamiliar or high-risk work.

**Why lean:** in live Claude Code ablations on Haiku, models already followed most of the methodology unprompted. The one place the skill changed behavior was asking before an unrequested irreversible data deletion. There, the three rules alone asked first 10/10 times. The ~1,500-word skill asked 2/5 times, or 4/5 once the rules were moved to its top, and the baseline 1/10. The rules alone added about 11% cost against 42% for the full skill. See `evals/README.md`; samples are small and Haiku-only.

## Installation

Pick one method per agent. Installing the skill two ways makes the agent see it twice.

<details open>
<summary><strong>Claude Code</strong> (plugin)</summary>

```sh
claude plugin install kagent-stack --marketplace KhoaTheBest/kagent-stack
```

Or inside Claude Code: `/plugin install kagent-stack --marketplace KhoaTheBest/kagent-stack`. Update with `claude plugin update kagent-stack@kagent-stack`. The skill appears as `kagent-stack:kagent-stack`.

</details>

<details>
<summary><strong>Codex</strong> (plugin)</summary>

```sh
codex plugin marketplace add KhoaTheBest/kagent-stack
codex plugin add kagent-stack@kagent-stack
```

</details>

<details>
<summary><strong>Gemini CLI, Cursor, OpenCode, omp and others</strong> (editable copies, manual updates)</summary>

```sh
gemini skills install https://github.com/KhoaTheBest/kagent-stack.git --path skills
npx skills@latest add KhoaTheBest/kagent-stack -a <agent>
```

</details>

<details>
<summary><strong>From a clone</strong> (symlink or copy, no plugin system)</summary>

`install.py` places the one canonical skill, `skills/kagent-stack/`, where each harness looks:

| `--agent` | User scope | Project scope | Harnesses |
| --- | --- | --- | --- |
| `claude-code` | `~/.claude/skills/` | `.claude/skills/` | Claude Code |
| `agents` | `~/.agents/skills/` | `.agents/skills/` | Codex, omp, and others reading `.agents` |

```sh
git clone https://github.com/KhoaTheBest/kagent-stack.git ~/kagent-stack
python3 ~/kagent-stack/install.py --agent all --scope user                    # symlinks; `git pull` updates
python3 ~/kagent-stack/install.py --agent claude-code --scope project --project-dir .   # copies, to commit
python3 ~/kagent-stack/install.py --check --agent all --scope user            # validate installs
python3 ~/kagent-stack/install.py --smoke --scope user                        # one Haiku call: is it discovered?
```

The installer never replaces a directory that is not a KAgent Stack install, and `--force` only replaces an existing KAgent Stack install. `--smoke` reads Claude Code's own startup skill list instead of asking the model.

</details>

The repository is private, so every method above needs GitHub access to it. Remote installs read the default branch.

**Maintainers:** `.claude-plugin/plugin.json` and `marketplace.json` serve both Claude Code and Codex. Bump `version` in `plugin.json` for each release so plugin installs pick up the change. Run `claude plugin validate .` before you push.

## Usage

Invoke the skill with `/kagent-stack` (or `/kagent-stack:kagent-stack` when installed as a plugin) in Claude Code, or `$kagent-stack` in Codex. You can also prompt **"Use KAgent Stack to…"**.

**Evaluation caveat:** a user-scope install under `~/.agents/skills` is visible to Codex and omp baseline runs too. The eval's `isolation` check flags baseline runs that can see the skill. Claude Code eval runs use project-only settings, which hide user-scope skills.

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

- `skills/kagent-stack/SKILL.md`: the three hard rules (always loaded).
- `skills/kagent-stack/references/methodology.md`: optional Engineering Rigor methodology: routing, rigor tiers, operating contract.
- `skills/kagent-stack/references/framework-charter.md`: identity, action permissions, capability-extension contract, roadmap.
- `skills/kagent-stack/references/adaptive-routing.md`: Quick / Standard / Deep risk policy and examples.
- `skills/kagent-stack/references/playbooks.md`: the five implemented task procedures.
- `skills/kagent-stack/references/discovery-and-design.md`: domain modeling, interfaces, consequential ambiguity.
- `skills/kagent-stack/references/verification-and-review.md`: quality contract, evidence hierarchy, review findings.
- `skills/kagent-stack/references/examples-and-evals.md`: manual behavior tests and usage examples.
- `skills/kagent-stack/agents/openai.yaml`: UI metadata.
- `.claude-plugin/`: plugin and marketplace manifests for Claude Code and Codex.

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

Package format and references are validated by `test_install.py` (`python3 -m unittest test_install`). Agent behavior and effectiveness on live engineering tasks require actual evaluations; no performance improvements are claimed yet.