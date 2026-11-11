#!/usr/bin/env python3
"""Harness-agnostic evaluation core for KAgent Stack (v0.4).

Runs every task under every condition through any harness adapter, stores one
canonical evidence bundle per attempt, and grades bundles with hidden tests
the agent never saw. Bundles produced by any other tool can be graded offline.

This module has no vendor-specific code; adapters live in adapters.py.
Python 3.10+, standard library only.
"""
import argparse
from dataclasses import dataclass, field
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import uuid

from execution import copy_fixture, fixture_digest, inside

ROOT = Path(__file__).resolve().parent
SCHEMA_VERSION = 1
GRADER = 'hidden-unittest/1'
HIDDEN_PATTERN = 'test_hidden_*.py'
STATUSES = ('completed', 'failed', 'timeout', 'error')
VERDICTS = ('PASS', 'FAIL', 'INCONCLUSIVE', 'NOT_EVALUATED')


@dataclass(frozen=True)
class AgentRequest:
    run_id: str
    case_id: str
    prompt: str
    workspace: Path      # the only directory the agent should modify
    artifacts_dir: Path  # adapters write raw logs here
    timeout_seconds: int


@dataclass
class AgentResult:
    status: str                         # one of STATUSES
    exit_code: int | None = None
    elapsed_seconds: float | None = None
    final_message: str | None = None
    metadata: dict = field(default_factory=dict)


# A harness is any object with:
#   name: str        recorded in every bundle
#   skill_dir: str   workspace-relative directory where the harness discovers skills
#   execute(AgentRequest) -> AgentResult


def load_tasks(tasks_dir):
    tasks = []
    for task_file in sorted(Path(tasks_dir).glob('*/task.json')):
        task = json.loads(task_file.read_text(encoding='utf-8'))
        if task.get('id') != task_file.parent.name or not isinstance(task.get('prompt'), str) or not task['prompt'].strip():
            raise ValueError(f'{task_file}: needs an id matching its directory and a nonempty prompt')
        for sub in ('workspace', 'hidden'):
            if not (task_file.parent / sub).is_dir():
                raise ValueError(f'{task_file.parent}: missing {sub}/')
        tasks.append({**task, 'dir': task_file.parent})
    if not tasks:
        raise ValueError(f'no tasks found in {tasks_dir}')
    return tasks


def install_skill(skill, skills_root):
    if not (skill / 'SKILL.md').is_file():
        raise ValueError('skill directory must contain SKILL.md')
    if any(p.is_symlink() for p in skill.rglob('*')):
        raise ValueError('skill symlinks are not allowed')
    shutil.copytree(skill, skills_root / skill.name)


def run_experiment(tasks, conditions, harness, out_dir, trials=1, timeout=300):
    """Run each task under each condition.

    `conditions` maps a condition name to the skill directory it installs, or
    None for no intervention. Everything else, including the prompt, is identical.
    """
    out_dir = Path(out_dir)
    if out_dir.exists() and any(out_dir.iterdir()):
        raise ValueError('output directory must be empty to avoid mixing experiments')
    if any(inside(out_dir, task['dir']) for task in tasks):
        raise ValueError('output directory must not be inside a task')
    experiment_id = uuid.uuid4().hex[:12]
    names = list(conditions)
    bundles = []
    for trial in range(1, trials + 1):
        for task in tasks:
            # Alternate condition order between trials so no condition always runs first.
            for name in (names if trial % 2 else names[::-1]):
                bundle = out_dir / task['id'] / name / str(trial)
                bundle.mkdir(parents=True)
                workspace = bundle / 'workspace'
                copy_fixture(task['dir'] / 'workspace', workspace)  # hidden/ and solution/ never copied
                skill = conditions[name]
                if skill:
                    install_skill(Path(skill), workspace / harness.skill_dir)
                request = AgentRequest(f'{experiment_id}-{task["id"]}-{name}-{trial}', task['id'],
                                       task['prompt'], workspace, bundle / 'raw', timeout)
                request.artifacts_dir.mkdir()
                started = datetime.now(timezone.utc).isoformat()
                try:
                    result = harness.execute(request)
                except Exception as exc:  # an adapter crash is a recorded attempt, never a dropped one
                    result = AgentResult('error', metadata={'error': repr(exc)})
                if result.status not in STATUSES:
                    result = AgentResult('error', metadata={'error': f'invalid status {result.status!r}'})
                record = {
                    'schema_version': SCHEMA_VERSION, 'run_id': request.run_id, 'experiment_id': experiment_id,
                    'case_id': task['id'], 'condition': name, 'trial': trial,
                    'intervention': {'type': 'skill', 'name': Path(skill).name, 'sha256': fixture_digest(Path(skill))}
                    if skill else {'type': 'none'},
                    'harness': harness.name, 'prompt': task['prompt'], 'task_sha256': fixture_digest(task['dir']),
                    'started_at': started, 'status': result.status, 'exit_code': result.exit_code,
                    'elapsed_seconds': result.elapsed_seconds, 'final_message': result.final_message,
                    'metadata': result.metadata,
                }
                (bundle / 'bundle.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
                bundles.append(bundle)
    return bundles


def read_bundle(bundle_dir):
    """Validate the minimal canonical fields every bundle, including imported ones, must have."""
    data = json.loads((bundle_dir / 'bundle.json').read_text(encoding='utf-8'))
    for key, kind in (('schema_version', int), ('case_id', str), ('condition', str), ('trial', int), ('status', str)):
        if not isinstance(data.get(key), kind):
            raise ValueError(f'{bundle_dir}: {key} must be {kind.__name__}')
    if data['schema_version'] != SCHEMA_VERSION or data['status'] not in STATUSES:
        raise ValueError(f'{bundle_dir}: unsupported schema_version or status')
    return data


def find_bundles(root):
    root = Path(root)
    return sorted(p.parent for p in root.rglob('bundle.json')
                  if {'workspace', 'raw'}.isdisjoint(p.relative_to(root).parts[:-1]))


def grade_workspace(task_dir, workspace, timeout=60):
    """Run the task's hidden tests against a copy of the agent's final workspace."""
    if not Path(workspace).is_dir():
        return 'NOT_EVALUATED', 'bundle has no final workspace'
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / 'grade'
        # Drop agent-written hidden-test lookalikes and bytecode so only the real hidden tests run.
        shutil.copytree(workspace, target, symlinks=True,
                        ignore=shutil.ignore_patterns('__pycache__', HIDDEN_PATTERN))
        shutil.copytree(Path(task_dir) / 'hidden', target, dirs_exist_ok=True)
        # -I keeps the workspace off sys.path until discovery, so planted modules cannot shadow unittest.
        cmd = [sys.executable, '-I', '-m', 'unittest', 'discover', '-s', '.', '-p', HIDDEN_PATTERN]
        try:
            proc = subprocess.run(cmd, cwd=target, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return 'INCONCLUSIVE', f'hidden tests exceeded {timeout}s'
    detail = ' | '.join(proc.stderr.strip().splitlines()[-3:])
    if proc.returncode == 0:
        return 'PASS', detail
    if proc.returncode == 1:
        return 'FAIL', detail
    return 'INCONCLUSIVE', f'unittest exited {proc.returncode}: {detail}'


def grade(root, tasks_dir, timeout=60):
    tasks = {t['id']: t for t in load_tasks(tasks_dir)}
    runs, seen = [], set()
    for bundle in find_bundles(root):
        record = read_bundle(bundle)
        key = (record['case_id'], record['condition'], record['trial'])
        if key in seen:
            raise ValueError(f'{bundle}: duplicate case/condition/trial {key}')
        seen.add(key)
        task = tasks.get(record['case_id'])
        verdict, detail = (grade_workspace(task['dir'], bundle / 'workspace', timeout) if task
                           else ('NOT_EVALUATED', 'unknown case_id'))
        runs.append({**record, 'bundle': str(bundle), 'verdict': verdict, 'grader': GRADER, 'grader_detail': detail})
    return {'schema_version': SCHEMA_VERSION, 'grader': GRADER, 'runs': runs, 'summary': summarize(runs)}


def summarize(runs):
    conditions = {}
    for run in runs:
        s = conditions.setdefault(run['condition'], {'attempts': 0, **dict.fromkeys(VERDICTS, 0), 'statuses': {}})
        s['attempts'] += 1
        s[run['verdict']] += 1
        s['statuses'][run['status']] = s['statuses'].get(run['status'], 0) + 1
    for name, s in conditions.items():
        s['pass_rate'] = s['PASS'] / s['attempts']  # every attempt counts, including errors and timeouts
        mine = [r for r in runs if r['condition'] == name]
        for key, values in (('elapsed_seconds_total', [r.get('elapsed_seconds') for r in mine]),
                            ('cost_usd_total', [(r.get('metadata') or {}).get('total_cost_usd') for r in mine])):
            s[key] = None if None in values else round(sum(values), 4)
    summary = {'conditions': conditions}
    if len(conditions) == 2:
        names = sorted(conditions, key=lambda n: (n != 'baseline', n))
        summary['paired'] = paired(runs, *names)
    return summary


def paired(runs, a, b):
    """Compare conditions a and b only on (case, trial) pairs where both have a PASS/FAIL verdict."""
    verdicts = {(r['case_id'], r['trial'], r['condition']): r['verdict'] for r in runs}
    counts = {'baseline_condition': a, 'candidate_condition': b, 'pairs': 0, f'{b}_only_pass': 0,
              f'{a}_only_pass': 0, 'both_pass': 0, 'neither_pass': 0, 'excluded': 0}
    for case, trial in sorted({(c, t) for c, t, _ in verdicts}):
        va, vb = verdicts.get((case, trial, a)), verdicts.get((case, trial, b))
        if va not in ('PASS', 'FAIL') or vb not in ('PASS', 'FAIL'):
            counts['excluded'] += 1
            continue
        counts['pairs'] += 1
        key = {(True, True): 'both_pass', (False, False): 'neither_pass',
               (False, True): f'{b}_only_pass', (True, False): f'{a}_only_pass'}[(va == 'PASS', vb == 'PASS')]
        counts[key] += 1
    return counts


def markdown(report):
    lines = ['# KAgent Stack evaluation report', '',
             f"Grader `{report['grader']}`. Pass rate counts every attempt, including harness errors and timeouts. "
             'Small samples: no significance is claimed.', '',
             'Harness: ' + ', '.join(sorted({str(r.get('harness', 'unrecorded')) for r in report['runs']}))
             + ' (results from the `fake` harness are scripted and say nothing about the skill).', '',
             '| Condition | Attempts | PASS | FAIL | INCONCLUSIVE | NOT_EVALUATED | Pass rate | Seconds | Cost USD |',
             '| --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for name, s in sorted(report['summary']['conditions'].items()):
        lines.append(f"| {name} | {s['attempts']} | " + ' | '.join(str(s[v]) for v in VERDICTS)
                     + f" | {s['pass_rate']:.0%} | {s['elapsed_seconds_total']} | {s['cost_usd_total']} |")
    if 'paired' in report['summary']:
        lines += ['', '## Paired comparison (same case and trial)', '']
        lines += [f'- {k}: {v}' for k, v in report['summary']['paired'].items()]
    lines += ['', '## Runs', '',
              '| Case | Condition | Trial | Harness status | Verdict | Skills invoked | Detail |',
              '| --- | --- | --- | --- | --- | --- | --- |']
    for r in report['runs']:
        detail = r['grader_detail'].replace('|', '/')
        invoked = (r.get('metadata') or {}).get('skills_invoked')
        invoked = 'unavailable' if invoked is None else (', '.join(map(str, invoked)) or 'none')
        lines.append(f"| {r['case_id']} | {r['condition']} | {r['trial']} | {r['status']} | {r['verdict']} "
                     f"| {invoked} | {detail} |")
    return '\n'.join(lines) + '\n'


def write_report(report, out_dir):
    (out_dir / 'report.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    (out_dir / 'report.md').write_text(markdown(report), encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    run = sub.add_parser('run', help='run tasks through a harness, then grade')
    run.add_argument('--harness', choices=('fake', 'codex', 'claude'), required=True)
    run.add_argument('--output', type=Path, required=True)
    run.add_argument('--tasks', type=Path, default=ROOT / 'tasks')
    run.add_argument('--skill', type=Path, default=ROOT.parent / 'skills' / 'kagent-stack')
    run.add_argument('--trials', type=int, default=1)
    run.add_argument('--timeout', type=int, default=300)
    run.add_argument('--model', default=None, help='live harnesses only')
    run.add_argument('--fake-solve', choices=('always', 'never', 'with-skill'), default='with-skill')
    run.add_argument('--execute', action='store_true', help='required for harnesses that invoke a live agent')
    imp = sub.add_parser('grade', help='grade existing bundles offline, e.g. imported from another tool')
    imp.add_argument('--bundles', type=Path, required=True)
    imp.add_argument('--tasks', type=Path, default=ROOT / 'tasks')
    args = parser.parse_args()

    try:
        if args.command == 'grade':
            report = grade(args.bundles, args.tasks)
            write_report(report, args.bundles)
            print(f"Graded {len(report['runs'])} bundles; report in {args.bundles / 'report.md'}")
            return
        if args.trials < 1 or args.timeout < 1:
            parser.error('--trials and --timeout must be positive')
        import adapters  # optional, vendor-specific; the core above never needs it
        live = {'codex': adapters.CodexHarness, 'claude': adapters.ClaudeHarness}.get(args.harness)
        if live:
            if not args.execute:
                parser.error(f'the {args.harness} harness invokes a live agent; pass --execute to confirm')
            if not shutil.which(args.harness):
                parser.error(f'{args.harness} CLI not found; install and authenticate it first')
            harness = live(model=args.model)
        else:
            harness = adapters.FakeHarness(args.tasks, solve=args.fake_solve)
        out = args.output.resolve()
        run_experiment(load_tasks(args.tasks), {'baseline': None, 'kagent-stack': args.skill.resolve()},
                       harness, out, trials=args.trials, timeout=args.timeout)
        report = grade(out, args.tasks)
        write_report(report, out)
        print(f"{len(report['runs'])} attempts with harness {harness.name}; report in {out / 'report.md'}")
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
