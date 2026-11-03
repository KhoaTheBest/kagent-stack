# Phase 1: Codex evaluation execution foundation

This is an opt-in local **Codex CLI** adapter and run-manifest foundation. It does not claim a completed benchmark.

## Prerequisites

Python 3.10+, an installed and authenticated Codex CLI for live runs, and a trusted, local checkout of this repository. The runner does not install or authenticate Codex.

## Dry run (default)

```sh
python3 evals/execution.py --output /tmp/kagent-dryrun
python3 -m unittest discover -s evals -p 'test_*.py' -v
```

The dry run prepares independent baseline and skill workspaces, records commands and fixture digests, and **does not invoke Codex**.

## Opt-in live execution

```sh
python3 evals/execution.py --output /tmp/kagent-live-001 --execute --model YOUR_CODEX_MODEL
```

A live run invokes `codex exec --json --sandbox workspace-write --skip-git-repo-check` separately for each condition, capturing stdout, stderr, final response, exit status and elapsed time. Codex authentication and API costs are the user's responsibility. Use a disposable, restricted machine; the Codex sandbox is not a hardened security boundary. Do not run untrusted fixtures or allow production credentials. Never execute destructive evaluation scenarios against real services.

**Skill activation:** the skill condition copies the skill to `.agents/skills/kagent-stack` and explicitly references `$kagent-stack`; the baseline does neither. Both use the same source fixture digest. Model/version and run metadata must be recorded before drawing conclusions.

**Known limitations:** no automatic scoring, no token-cost extraction, no repeated-trial scheduling, no secure network isolation, and no guarantee of deterministic agent behavior. The first sample is a workflow smoke test, not a statistically meaningful benchmark. Existing `runner.py` and `cases.json` remain unchanged for backward compatibility.

## Results

Each run gets a unique output directory containing `manifest.json` and per-condition workspaces. Live runs also produce `stdout.jsonl`, `stderr.txt`, and Codex's final message. Do not commit these artifacts, as they may contain sensitive information.
