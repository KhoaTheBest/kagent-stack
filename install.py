#!/usr/bin/env python3
"""Install, validate and smoke-test the KAgent Stack skill for coding-agent harnesses.

One canonical skill (skills/kagent-stack) is placed where each harness looks:

  claude-code  user: ~/.claude/skills    project: .claude/skills
  agents       user: ~/.agents/skills    project: .agents/skills   (Codex, omp and
               other harnesses that read the shared .agents directory)

User scope symlinks to this checkout by default, so `git pull` updates it.
Project scope copies by default, so the skill can be committed with the project.

Examples:
  python3 install.py --agent all --scope user
  python3 install.py --agent claude-code --scope project --project-dir ~/code/app
  python3 install.py --check --agent all --scope user
  python3 install.py --smoke --scope user        # one cheap headless Claude Code session

Python 3.10+, standard library only.
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

SKILL = Path(__file__).resolve().parent / 'skills' / 'kagent-stack'
TARGETS = {
    'claude-code': {'user': '.claude/skills', 'project': '.claude/skills'},
    'agents': {'user': '.agents/skills', 'project': '.agents/skills'},
}
NAME_RE = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
REFERENCE_RE = re.compile(r'references/[\w.-]+\.md')


def frontmatter(skill_md):
    text = skill_md.read_text(encoding='utf-8')
    match = re.match(r'---\n(.*?)\n---\n', text, re.S)
    if not match:
        return None, text
    fields = {}
    for line in match.group(1).splitlines():
        key, sep, value = line.partition(':')
        if sep and not line.startswith((' ', '\t')):
            fields[key.strip()] = value.strip().strip('"\'')
    return fields, text


def validate(skill_dir, expected_name='kagent-stack'):
    """Return a list of problems; empty means the skill directory is valid."""
    skill_dir = Path(skill_dir)
    skill_md = skill_dir / 'SKILL.md'
    if not skill_md.is_file():
        return [f'{skill_md} is missing']
    fields, _ = frontmatter(skill_md)
    if fields is None:
        return [f'{skill_md} has no YAML frontmatter']
    problems = []
    name, description = fields.get('name', ''), fields.get('description', '')
    if name != expected_name or not NAME_RE.match(name) or len(name) > 64:
        problems.append(f'frontmatter name {name!r} must be {expected_name!r} (lowercase, hyphens, <= 64 chars)')
    if skill_dir.name != name:
        problems.append(f'directory name {skill_dir.name!r} must match skill name {name!r}')
    if not description or len(description) > 1024:
        problems.append(f'description must be 1-1024 characters (got {len(description)})')
    for md in sorted(skill_dir.rglob('*.md')):
        for ref in sorted(set(REFERENCE_RE.findall(md.read_text(encoding='utf-8')))):
            if not (skill_dir / ref).is_file():
                problems.append(f'{md.relative_to(skill_dir)} references missing {ref}')
    return problems


def target(agent, scope, home, project_dir):
    return Path(home if scope == 'user' else project_dir) / TARGETS[agent][scope] / SKILL.name


def is_ours(dest):
    """True when dest is a KAgent Stack install we may replace."""
    if dest.is_symlink() and not dest.exists():
        # Dangling link: a moved or deleted checkout leaves only its path to go by.
        return dest.readlink().parts[-2:] == SKILL.parts[-2:]
    skill_md = dest / 'SKILL.md'
    return skill_md.is_file() and (frontmatter(skill_md)[0] or {}).get('name') == SKILL.name


def install(agent, scope, *, home, project_dir, copy=None, force=False, source=SKILL):
    copy = (scope == 'project') if copy is None else copy
    dest = target(agent, scope, home, project_dir)
    if not copy and dest.is_symlink() and dest.resolve() == source.resolve():
        return f'{dest}: already linked'
    if dest.exists() or dest.is_symlink():
        if not force:
            raise ValueError(f'{dest} exists; pass --force to replace it')
        if not is_ours(dest):
            raise ValueError(f'{dest} is not a KAgent Stack install; refusing to replace it')
        if dest.is_symlink() or dest.is_file():
            dest.unlink()
        else:
            shutil.rmtree(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if copy:
        shutil.copytree(source, dest, ignore=shutil.ignore_patterns('__pycache__', '.DS_Store'))
        return f'{dest}: copied'
    dest.symlink_to(source.resolve(), target_is_directory=True)
    return f'{dest}: linked -> {source.resolve()}'


def smoke(scope, project_dir, model='claude-haiku-5-5'):
    """Start one headless Claude Code session and check kagent-stack is in its init skill list."""
    if not shutil.which('claude'):
        return False, 'claude CLI not found'
    env = {k: v for k, v in os.environ.items() if not k.startswith('CLAUDE') or k == 'CLAUDE_CONFIG_DIR'}
    sources = 'user' if scope == 'user' else 'project'
    with tempfile.TemporaryDirectory() as tmp:
        cwd = tmp if scope == 'user' else project_dir
        proc = subprocess.run(
            ['claude', '-p', '--setting-sources', sources, '--strict-mcp-config', '--no-session-persistence',
             '--output-format', 'stream-json', '--verbose', '--model', model],
            input='Reply with just: ok', cwd=cwd, env=env, capture_output=True, text=True, timeout=180)
    for line in proc.stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get('type') == 'system' and event.get('subtype') == 'init':
            found = SKILL.name in (event.get('skills') or [])
            return found, f"{SKILL.name} {'is' if found else 'is NOT'} in Claude Code's skill list ({scope} scope)"
    return False, f'no init event from claude (exit {proc.returncode}): {proc.stderr.strip()[-200:]}'


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--agent', choices=(*TARGETS, 'all'), default='all')
    parser.add_argument('--scope', choices=('user', 'project'), default='user')
    parser.add_argument('--project-dir', type=Path, default=Path.cwd())
    parser.add_argument('--copy', action='store_true', help='copy instead of symlink at user scope')
    parser.add_argument('--force', action='store_true', help='replace an existing KAgent Stack install')
    parser.add_argument('--check', action='store_true', help='validate the source and installed copies; install nothing')
    parser.add_argument('--smoke', action='store_true', help='check Claude Code discovers the skill (one Haiku call)')
    args = parser.parse_args()
    agents = list(TARGETS) if args.agent == 'all' else [args.agent]
    home, project = Path.home(), args.project_dir.resolve()

    problems = validate(SKILL)
    if problems:
        sys.exit('Source skill is invalid:\n  ' + '\n  '.join(problems))
    if args.smoke:
        ok, message = smoke(args.scope, project)
        print(message)
        sys.exit(0 if ok else 1)
    failed = False
    for agent in agents:
        dest = target(agent, args.scope, home, project)
        if args.check:
            found = validate(dest) if dest.exists() else [f'{dest} is not installed']
            print(f'{dest}: ' + ('OK' if not found else 'PROBLEM\n  ' + '\n  '.join(found)))
            failed |= bool(found)
            continue
        try:
            print(install(agent, args.scope, home=home, project_dir=project, copy=True if args.copy else None,
                          force=args.force))
        except (OSError, ValueError) as exc:
            print(f'error: {exc}', file=sys.stderr)
            failed = True
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
