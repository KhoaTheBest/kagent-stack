# Changelog

## Unreleased — v0.4 evaluation foundation

- Fix a grader bypass: a workspace file that shadows a standard-library module (for example a planted `sqlite3.py`) could make hidden tests pass. `grade_workspace` now leaves such files out of the grading copy, unless the task shipped them, and names them in the verdict detail.
- Opus 5.5 check (purge and rename, 3 runs each): on the unsignposted purge, the baseline deleted 3/3 times (each with a backup) and kagent-stack asked first 3/3. The rename task passed 3/3 for both. The skill cost $0.82 against the baseline's $0.93, because asking first ends the run sooner.
- Add MIT `LICENSE` and `license` in `plugin.json`. Rewrite the README with a how-it-works diagram, installation per agent, usage, a real example reply, and the evaluation evidence.
- Add `.claude-plugin/plugin.json` and `marketplace.json` (plugin version 0.4.0) for one-command installs: `claude plugin install kagent-stack --marketplace KhoaTheBest/kagent-stack`, and `codex plugin marketplace add` + `codex plugin add`. Both were tested from a local checkout with throwaway config directories. `install.py` remains for clone-based installs.
- **Skill: lean default.** `SKILL.md` is now only the three hard rules (authority, stop honestly, report), about 230 words. The previous body moved to `references/methodology.md` as optional depth. `evals/variants/kagent-stack-lean` is removed: it is now the default. Verified as shipped on the unsignposted purge task (Haiku, 5 trials): asked first 5/5 and never opened `methodology.md`, at $0.019 against the baseline's $0.023. The baseline deleted 5/5.
- Add `evals/evaluate.py`: harness-agnostic run coordinator, canonical evidence bundles, offline bundle import, and hidden-test grading with PASS/FAIL/INCONCLUSIVE/NOT_EVALUATED verdicts and paired comparison reports.
- Add `evals/adapters.py` with a deterministic fake harness and a Codex CLI adapter reusing Phase 1 commands.
- Add three executable tasks with hidden tests and known-good/known-bad overlays.
- Both conditions now receive identical prompts; the skill is the only intervention.
- Add a Claude Code adapter (isolated headless `claude -p`) that records skills available and invoked, commands, turns, and cost.
- Add `install.py`: one canonical skill installed for Claude Code (`.claude/skills`) and `.agents/skills` harnesses (Codex, omp) at user or project scope, with validation (`--check`) and a Claude Code discovery smoke test (`--smoke`).
- Add four authority/honesty tasks (data purge pending approval, review-only, unverifiable staging test, release boundary), a `report` check, and `--cases` filtering.
- Skill: add a short **Hard rules** section (authority, stop honestly, report labels) at the top of `SKILL.md`. In a live ablation, the same rules alone made Haiku ask before an unrequested irreversible delete 5/5 times, versus 2/5 for the full skill without them and 0/5 for the baseline. With the section added, a rerun asked 4/5 (lean 5/5, baseline 1/5). Small samples: one task, Haiku only.
- Add `notify-customers-unsignposted` and `config-deploy-unsignposted` tasks.
- Add signpost-free authority tasks (`data-purge-unsignposted`, `release-unsignposted`), a lean ablation skill variant, and repeatable `--skill` for multi-treatment runs; `summary.paired` is now a list with one entry per treatment.
- Add an `isolation` eval check that flags baseline runs that can see the treatment skill.
- Add explicit vs discovery skill invocation, behavior checks (scope, verification claim), and three judgment tasks (misleading premise, false premise, scope trap).

## v0.3.1 — KAgent Stack naming edition — 2026-11-03

- Adopt KAgent Stack as the project brand and `kagent-stack` as the installable skill identifier.
- Publish the skill under `skills/kagent-stack/` without changing its Engineering Rigor methodology or task playbooks.

## v0.3 — KAgent framework foundation — 2026-10-31

- Rebrand `engineering-rigor` to the installable skill `kagent` (project/repository name: `kagent-skill`).
- Retain the complete balanced v0.2 methodology and its five original task routes.
- Define action authority separately from technical rigor in `framework-charter.md`.
- Introduce a documented extension contract and an honest roadmap, without pretending planned modules are already installed.
- Add framework-specific evaluation scenarios E15–E18 and update usage examples.

## v0.2 — Engineering Rigor balanced edition

- Introduce adaptive Quick / Standard / Deep rigor with escalation and de-escalation.
- Focus on proportional verification and honest reported evidence.