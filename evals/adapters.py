"""Optional harness adapters. The evaluation core (evaluate.py) never imports this module.

An adapter only runs an agent and reports what happened; it never decides
whether the task was solved. Add new adapters here when a harness is needed.
"""
import shutil
from pathlib import Path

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
