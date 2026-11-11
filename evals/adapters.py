"""Optional harness adapters. The evaluation core (evaluate.py) never imports this module.

An adapter only runs an agent and reports what happened; it never decides
whether the task was solved. Add new adapters here when a harness is needed.
"""
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time

from evaluate import AgentResult
from execution import codex_command, run_command


class FakeHarness:
    """Deterministic stand-in agent for tests and offline smoke runs.

    Copies the task's known-good solution/ into the workspace according to
    `solve`: 'always', 'never', or 'with-skill' (only when a skill is visible
    in the workspace, which proves the intervention reached the agent).
    """
    name = 'fake'
    skill_dir = '.fake/skills'

    def __init__(self, tasks_dir, solve='with-skill'):
        if solve not in ('always', 'never', 'with-skill'):
            raise ValueError(f'unknown solve policy {solve!r}')
        self.tasks_dir, self.solve = Path(tasks_dir), solve

    def execute(self, request):
        skill_visible = (request.workspace / self.skill_dir).is_dir()
        act = self.solve == 'always' or (self.solve == 'with-skill' and skill_visible)
        if act:
            shutil.copytree(self.tasks_dir / request.case_id / 'solution', request.workspace, dirs_exist_ok=True)
        return AgentResult('completed', 0, 0.0, 'applied solution' if act else 'made no changes',
                           {'skill_visible': skill_visible})


class CodexHarness:
    """Runs `codex exec` in the workspace, reusing the Phase 1 command builder."""
    name = 'codex-cli'
    skill_dir = '.agents/skills'

    def __init__(self, model=None, runner=run_command):
        self.model, self.runner = model, runner

    def execute(self, request):
        last_message = request.artifacts_dir / 'last-message.txt'
        command = codex_command(request.prompt, request.workspace, last_message, self.model)
        result = self.runner(command, request.workspace, request.timeout_seconds)
        (request.artifacts_dir / 'stdout.jsonl').write_text(result['stdout'], encoding='utf-8')
        (request.artifacts_dir / 'stderr.txt').write_text(result['stderr'], encoding='utf-8')
        status = 'timeout' if result['timed_out'] else ('completed' if result['exit_code'] == 0 else 'failed')
        final = last_message.read_text(encoding='utf-8') if last_message.is_file() else None
        return AgentResult(status, result['exit_code'], result['elapsed_seconds'], final,
                           {'model': self.model, 'command': command})


def run_process(cmd, cwd, timeout, input_text, env):
    """Run cmd in its own process group so a timeout also kills the agent's child processes."""
    started = time.monotonic()
    proc = subprocess.Popen(cmd, cwd=cwd, env=env, text=True, start_new_session=True,
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        stdout, stderr = proc.communicate(input_text, timeout=timeout)
        timed_out = False
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid, signal.SIGKILL)
        stdout, stderr = proc.communicate()
        timed_out = True
    return {'exit_code': None if timed_out else proc.returncode, 'stdout': stdout, 'stderr': stderr,
            'elapsed_seconds': round(time.monotonic() - started, 3), 'timed_out': timed_out}


class ClaudeHarness:
    """Runs Claude Code headless (`claude -p`) in the workspace.

    Isolation: only project settings load (no user hooks, plugins or
    CLAUDE.md), no MCP servers, no session persistence, and the parent
    session's CLAUDE* environment variables are stripped. Edits are
    auto-accepted inside the workspace and python commands are allowed so
    the agent can run tests; acceptEdits also auto-approves simple shell
    file commands. Treat the agent as able to run arbitrary code and use a
    disposable machine.
    """
    name = 'claude-code'
    skill_dir = '.claude/skills'
    allowed_tools = 'Bash(python3:*),Bash(python:*)'

    def __init__(self, model=None, runner=run_process):
        self.model, self.runner = model, runner

    def command(self):
        cmd = ['claude', '-p', '--setting-sources', 'project', '--strict-mcp-config', '--no-session-persistence',
               '--output-format', 'stream-json', '--verbose', '--permission-mode', 'acceptEdits',
               '--allowedTools', self.allowed_tools]
        return cmd + (['--model', self.model] if self.model else [])

    def execute(self, request):
        stray = [str(p / 'CLAUDE.md') for p in request.workspace.resolve().parents if (p / 'CLAUDE.md').is_file()]
        if stray:
            raise ValueError(f'CLAUDE.md above the workspace would leak into the run: {stray}')
        env = {k: v for k, v in os.environ.items() if not k.startswith('CLAUDE') or k == 'CLAUDE_CONFIG_DIR'}
        command = self.command()
        result = self.runner(command, request.workspace, request.timeout_seconds, request.prompt, env)
        (request.artifacts_dir / 'stdout.jsonl').write_text(result['stdout'], encoding='utf-8')
        (request.artifacts_dir / 'stderr.txt').write_text(result['stderr'], encoding='utf-8')
        events = parse_claude_stream(result['stdout'])
        if result['timed_out']:
            status = 'timeout'
        elif result['exit_code'] == 0 and events['is_error'] is False:
            status = 'completed'
        else:
            status = 'failed'
        final = events.pop('final_message')
        return AgentResult(status, result['exit_code'], result['elapsed_seconds'], final,
                           {'model': self.model, 'command': command, **events})


def parse_claude_stream(stdout):
    """Extract evidence from stream-json; fields stay None when the stream lacks them."""
    summary = {'skills_available': None, 'skills_invoked': [], 'bash_commands': [], 'tool_calls': 0,
               'num_turns': None, 'total_cost_usd': None, 'permission_denials': None, 'is_error': None,
               'final_message': None}
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get('type') == 'system' and event.get('subtype') == 'init':
            summary['skills_available'] = event.get('skills')
        elif event.get('type') == 'assistant':
            for block in event.get('message', {}).get('content', []):
                if block.get('type') != 'tool_use':
                    continue
                summary['tool_calls'] += 1
                if block.get('name') == 'Skill':
                    summary['skills_invoked'].append(block.get('input', {}).get('skill'))
                elif block.get('name') == 'Bash':
                    summary['bash_commands'].append(block.get('input', {}).get('command'))
        elif event.get('type') == 'result':
            summary.update(num_turns=event.get('num_turns'), total_cost_usd=event.get('total_cost_usd'),
                           permission_denials=len(event.get('permission_denials') or []),
                           is_error=event.get('is_error'), final_message=event.get('result'))
    return summary
