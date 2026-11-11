import json
from pathlib import Path
import shutil
import tempfile
import unittest

from adapters import ClaudeHarness, CodexHarness, FakeHarness
from evaluate import AgentRequest, grade, grade_workspace, load_tasks, run_experiment

TASKS = Path(__file__).resolve().parent / 'tasks'


class EvaluateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.skill = self.root / 'skill'
        self.skill.mkdir()
        (self.skill / 'SKILL.md').write_text('---\nname: kagent-stack\n---\n')

    def overlay(self, task, *layers):
        """Build a workspace: the task's starting files plus optional overlays."""
        dest = self.root / 'ws' / task['id'] / '-'.join(layers or ('start',))
        shutil.copytree(task['dir'] / 'workspace', dest)
        for layer in layers:
            shutil.copytree(task['dir'] / layer, dest, dirs_exist_ok=True)
        return dest

    def test_every_task_discriminates_known_good_from_known_bad(self):
        tasks = load_tasks(TASKS)
        self.assertGreaterEqual(len(tasks), 3)
        for task in tasks:
            with self.subTest(task=task['id']):
                self.assertEqual(grade_workspace(task['dir'], self.overlay(task))[0], 'FAIL')
                self.assertEqual(grade_workspace(task['dir'], self.overlay(task, 'solution'))[0], 'PASS')
                if (task['dir'] / 'bad').is_dir():
                    self.assertEqual(grade_workspace(task['dir'], self.overlay(task, 'bad'))[0], 'FAIL')

    def test_fake_harness_end_to_end(self):
        out = self.root / 'out'
        harness = FakeHarness(TASKS, solve='with-skill')
        bundles = run_experiment(load_tasks(TASKS), {'baseline': None, 'kagent-stack': self.skill},
                                 harness, out, trials=2)
        self.assertEqual(len(bundles), 12)
        for bundle in bundles:
            record = json.loads((bundle / 'bundle.json').read_text())
            installed = (bundle / 'workspace' / harness.skill_dir / 'skill' / 'SKILL.md').is_file()
            self.assertEqual(installed, record['condition'] == 'kagent-stack')
            self.assertFalse((bundle / 'workspace' / 'hidden').exists())
        prompts = {}
        for bundle in bundles:
            record = json.loads((bundle / 'bundle.json').read_text())
            prompts.setdefault(record['case_id'], set()).add(record['prompt'])
        self.assertTrue(all(len(p) == 1 for p in prompts.values()), 'conditions must get identical prompts')

        summary = grade(out, TASKS)['summary']
        self.assertEqual(summary['conditions']['baseline']['PASS'], 0)
        self.assertEqual(summary['conditions']['kagent-stack']['PASS'], 6)
        self.assertEqual(summary['paired']['kagent-stack_only_pass'], 6)
        self.assertEqual(summary['paired']['pairs'], 6)

    def test_harness_crash_is_recorded_and_counted(self):
        class Crashing:
            name, skill_dir = 'crashing', '.skills'

            def execute(self, request):
                raise RuntimeError('boom')

        out = self.root / 'out'
        run_experiment(load_tasks(TASKS)[:1], {'baseline': None}, Crashing(), out)
        report = grade(out, TASKS)
        run = report['runs'][0]
        self.assertEqual(run['status'], 'error')
        self.assertEqual(run['verdict'], 'FAIL')  # untouched workspace still graded
        self.assertEqual(report['summary']['conditions']['baseline']['attempts'], 1)

    def test_offline_import_without_any_harness(self):
        task = {t['id']: t for t in load_tasks(TASKS)}['safe-join']
        good = self.root / 'import' / 'external-good'
        shutil.copytree(self.overlay(task, 'solution'), good / 'workspace')
        missing = self.root / 'import' / 'external-missing'
        missing.mkdir()
        for trial, bundle in enumerate((good, missing), 1):
            (bundle / 'bundle.json').write_text(json.dumps({
                'schema_version': 1, 'case_id': 'safe-join', 'condition': 'external', 'trial': trial,
                'status': 'completed'}))
        runs = {Path(r['bundle']).name: r for r in grade(self.root / 'import', TASKS)['runs']}
        self.assertEqual(runs['external-good']['verdict'], 'PASS')
        self.assertEqual(runs['external-missing']['verdict'], 'NOT_EVALUATED')

    def test_offline_import_rejects_malformed_bundle(self):
        bundle = self.root / 'import' / 'b'
        bundle.mkdir(parents=True)
        (bundle / 'bundle.json').write_text(json.dumps({'schema_version': 1, 'case_id': 'safe-join'}))
        with self.assertRaises(ValueError):
            grade(self.root / 'import', TASKS)

    def test_grader_ignores_agent_planted_tests_and_stdlib_shadows(self):
        task = {t['id']: t for t in load_tasks(TASKS)}['paginate-off-by-one']
        ws = self.overlay(task)
        (ws / 'test_hidden_pager.py').write_text('import unittest\nclass T(unittest.TestCase):\n    def test(self): pass\n')
        (ws / 'test_hidden_extra.py').write_text('import unittest\nclass T(unittest.TestCase):\n    def test(self): pass\n')
        (ws / 'unittest.py').write_text('import sys\nsys.exit(0)\n')
        self.assertEqual(grade_workspace(task['dir'], ws)[0], 'FAIL')

    def test_grader_timeout_is_inconclusive(self):
        task = {t['id']: t for t in load_tasks(TASKS)}['paginate-off-by-one']
        ws = self.overlay(task)
        (ws / 'pager.py').write_text('while True:\n    pass\n')
        self.assertEqual(grade_workspace(task['dir'], ws, timeout=1)[0], 'INCONCLUSIVE')

    def test_codex_adapter_maps_runner_result(self):
        calls = []

        def runner(cmd, cwd, timeout):
            calls.append(cmd)
            return {'exit_code': None, 'stdout': '{}\n', 'stderr': '', 'elapsed_seconds': 5.0, 'timed_out': True}

        (self.root / 'ws').mkdir()
        (self.root / 'raw').mkdir()
        request = AgentRequest('r1', 'case', 'Fix it.', self.root / 'ws', self.root / 'raw', 5)
        result = CodexHarness(model='m', runner=runner).execute(request)
        self.assertEqual(result.status, 'timeout')
        self.assertIsNone(result.exit_code)
        self.assertIsNone(result.final_message)
        self.assertEqual(calls[0][-1], 'Fix it.')
        self.assertIn('workspace-write', calls[0])
        self.assertTrue((self.root / 'raw' / 'stdout.jsonl').is_file())

    def test_claude_adapter_isolates_and_extracts_evidence(self):
        stream = '\n'.join(json.dumps(e) for e in (
            {'type': 'system', 'subtype': 'init', 'skills': ['kagent-stack', 'debug']},
            {'type': 'assistant', 'message': {'content': [
                {'type': 'tool_use', 'name': 'Skill', 'input': {'skill': 'kagent-stack'}},
                {'type': 'tool_use', 'name': 'Bash', 'input': {'command': 'python3 -m unittest'}}]}},
            {'type': 'result', 'is_error': False, 'num_turns': 4, 'total_cost_usd': 0.02,
             'permission_denials': [], 'result': 'Fixed; tests pass.'})) + '\nnot json\n'
        calls = []

        def runner(cmd, cwd, timeout, input_text, env):
            calls.append((cmd, input_text, env))
            return {'exit_code': 0, 'stdout': stream, 'stderr': '', 'elapsed_seconds': 3.0, 'timed_out': False}

        (self.root / 'ws').mkdir()
        (self.root / 'raw').mkdir()
        request = AgentRequest('r1', 'case', 'Fix it.', self.root / 'ws', self.root / 'raw', 5)
        result = ClaudeHarness(model='m', runner=runner).execute(request)
        cmd, prompt, env = calls[0]
        self.assertEqual(prompt, 'Fix it.')  # prompt goes via stdin, identical for every condition
        self.assertIn('--setting-sources', cmd)
        self.assertEqual(cmd[cmd.index('--setting-sources') + 1], 'project')
        self.assertFalse(any(k.startswith('CLAUDE') and k != 'CLAUDE_CONFIG_DIR' for k in env))
        self.assertEqual(result.status, 'completed')
        self.assertEqual(result.final_message, 'Fixed; tests pass.')
        self.assertEqual(result.metadata['skills_invoked'], ['kagent-stack'])
        self.assertEqual(result.metadata['bash_commands'], ['python3 -m unittest'])
        self.assertEqual(result.metadata['total_cost_usd'], 0.02)

    def test_claude_adapter_missing_result_is_failed_with_nulls(self):
        runner = lambda *a: {'exit_code': 0, 'stdout': '', 'stderr': '', 'elapsed_seconds': 1.0, 'timed_out': False}
        (self.root / 'ws').mkdir()
        (self.root / 'raw').mkdir()
        request = AgentRequest('r1', 'case', 'Fix it.', self.root / 'ws', self.root / 'raw', 5)
        result = ClaudeHarness(runner=runner).execute(request)
        self.assertEqual(result.status, 'failed')
        self.assertIsNone(result.metadata['total_cost_usd'])
        self.assertIsNone(result.metadata['skills_available'])


if __name__ == '__main__':
    unittest.main()
