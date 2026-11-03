#!/usr/bin/env python3
"""Phase 1: isolated paired Codex runs, defaulting to a safe dry run.

Requires Python 3.10+. No third-party Python dependencies.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time
import uuid

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
CONDITIONS = ('baseline', 'kagent-stack')


def inside(path, root):
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def read_manifest(path):
    data = json.loads(path.read_text(encoding='utf-8'))
    if data.get('schema_version') != 1 or not isinstance(data.get('cases'), list) or not data['cases']:
        raise ValueError('Expected schema_version=1 and nonempty cases')
    ids = set()
    for case in data['cases']:
        if not isinstance(case, dict) or not all(isinstance(case.get(k), str) and case[k].strip() for k in ('id', 'prompt', 'fixture')):
            raise ValueError('Each case requires nonempty id, prompt, fixture strings')
        if case['id'] in ids or not case['id'].replace('-', '').replace('_', '').isalnum():
            raise ValueError('Duplicate or unsafe case id')
        ids.add(case['id'])
        fixture = (path.parent / case['fixture']).resolve()
        if not inside(fixture, path.parent) or not fixture.is_dir():
            raise ValueError('Fixture must be an existing directory inside manifest directory')
        case['_fixture'] = fixture
    return data


def copy_fixture(src, dest):
    # Never follow symlinks or include hidden credential/config files in a fixture.
    for entry in src.rglob('*'):
        if entry.is_symlink():
            raise ValueError('Fixture symlinks are not allowed')
        if any(part in ('.env', '.git', '.ssh', '.aws', '.config') for part in entry.relative_to(src).parts):
            raise ValueError('Fixture contains a forbidden hidden config/credential path')
    shutil.copytree(src, dest, symlinks=False)


def install_skill(skill, workspace):
    if not skill.is_dir() or not (skill / 'SKILL.md').is_file():
        raise ValueError('Skill directory must contain SKILL.md')
    for entry in skill.rglob('*'):
        if entry.is_symlink():
            raise ValueError('Skill symlinks are not allowed')
    dest = workspace / '.agents' / 'skills' / 'kagent-stack'
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(skill, dest)


def codex_command(prompt, workspace, output, model=None):
    cmd = ['codex', 'exec', '--json', '--sandbox', 'workspace-write',
           '--skip-git-repo-check', '--output-last-message', str(output)]
    if model:
        cmd += ['--model', model]
    cmd.append(prompt)
    return cmd


def run_command(cmd, cwd, timeout):
    started = time.monotonic()
    try:
        proc = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True,
                              timeout=timeout, check=False)
        return {'exit_code': proc.returncode, 'stdout': proc.stdout,
                'stderr': proc.stderr, 'elapsed_seconds': round(time.monotonic() - started, 3),
                'timed_out': False}
    except subprocess.TimeoutExpired as exc:
        return {'exit_code': None, 'stdout': (exc.stdout or b'').decode(errors='replace') if isinstance(exc.stdout, bytes) else (exc.stdout or ''),
                'stderr': (exc.stderr or b'').decode(errors='replace') if isinstance(exc.stderr, bytes) else (exc.stderr or ''),
                'elapsed_seconds': round(time.monotonic() - started, 3), 'timed_out': True}


def execute(manifest, out_dir, skill, *, allow_execute=False, model=None, timeout=300, command_runner=run_command):
    data = read_manifest(manifest)
    if out_dir.exists() and any(out_dir.iterdir()):
        raise ValueError('Output directory must be empty to prevent overwriting prior runs')
    if inside(out_dir, manifest.parent / 'fixtures'):
        raise ValueError('Output directory must not be inside fixtures')
    out_dir.mkdir(parents=True, exist_ok=True)
    run_id = uuid.uuid4().hex[:12]
    records = []
    for case in data['cases']:
        for condition in CONDITIONS:
            target = out_dir / case['id'] / condition
            target.mkdir(parents=True)
            workspace = target / 'workspace'
            copy_fixture(case['_fixture'], workspace)
            if condition == 'kagent-stack':
                install_skill(skill, workspace)
            prompt = case['prompt']
            if condition == 'kagent-stack':
                prompt = 'Use the $kagent-stack skill for this task. ' + prompt
            command = codex_command(prompt, workspace, target / 'last-message.txt', model)
            record = {'run_id': run_id, 'case_id': case['id'], 'condition': condition,
                      'status': 'planned', 'command': command, 'workspace': str(workspace),
                      'fixture_sha256': fixture_digest(case['_fixture']),
                      'model': model, 'timeout_seconds': timeout}
            if allow_execute:
                result = command_runner(command, workspace, timeout)
                record.update({k: result[k] for k in ('exit_code', 'elapsed_seconds', 'timed_out')})
                record['status'] = 'timeout' if result['timed_out'] else ('completed' if result['exit_code'] == 0 else 'failed')
                (target / 'stdout.jsonl').write_text(result['stdout'], encoding='utf-8')
                (target / 'stderr.txt').write_text(result['stderr'], encoding='utf-8')
            records.append(record)
    report = {'schema_version': 1, 'run_id': run_id, 'executed': allow_execute,
              'runner': 'codex-cli', 'cases': records}
    (out_dir / 'manifest.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    return report


def fixture_digest(src):
    h = hashlib.sha256()
    for file in sorted(p for p in src.rglob('*') if p.is_file()):
        h.update(str(file.relative_to(src)).encode())
        h.update(file.read_bytes())
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, default=ROOT / 'sample-manifest.json')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--skill', type=Path, default=REPO / 'skills' / 'kagent-stack')
    parser.add_argument('--model', default=None)
    parser.add_argument('--timeout', type=int, default=300)
    parser.add_argument('--execute', action='store_true', help='Actually invoke Codex CLI; requires local Codex auth')
    args = parser.parse_args()
    if args.timeout < 1:
        parser.error('--timeout must be positive')
    if args.execute and not shutil.which('codex'):
        parser.error('Codex CLI not found; install and authenticate it before --execute')
    try:
        report = execute(args.manifest.resolve(), args.output.resolve(), args.skill.resolve(),
                         allow_execute=args.execute, model=args.model, timeout=args.timeout)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(f"{len(report['cases'])} condition runs: {'executed' if args.execute else 'dry run only'}; results in {args.output}")


if __name__ == '__main__':
    main()
