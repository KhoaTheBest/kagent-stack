import json
from pathlib import Path
import tempfile
import unittest
from execution import execute, read_manifest, codex_command


class ExecutionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.fixture = self.root / 'fixtures' / 'simple'
        self.fixture.mkdir(parents=True)
        (self.fixture / 'sample.py').write_text('value = 1\n')
        self.skill = self.root / 'skill'
        self.skill.mkdir()
        (self.skill / 'SKILL.md').write_text('---\nname: kagent-stack\n---\n')
        self.manifest = self.root / 'cases.json'
        self.manifest.write_text(json.dumps({'schema_version': 1, 'cases': [
            {'id': 'c1', 'fixture': 'fixtures/simple', 'prompt': 'Inspect the code.'}]}))

    def test_dry_run_creates_isolated_paired_workspaces(self):
        report = execute(self.manifest, self.root / 'out', self.skill)
        self.assertFalse(report['executed'])
        self.assertEqual(len(report['cases']), 2)
        a, b = report['cases']
        self.assertEqual(a['fixture_sha256'], b['fixture_sha256'])
        self.assertEqual(a['status'], 'planned')
        self.assertFalse((Path(a['workspace']) / '.agents').exists())
        self.assertTrue((Path(b['workspace']) / '.agents/skills/kagent-stack/SKILL.md').exists())
        self.assertEqual((Path(a['workspace']) / 'sample.py').read_text(), (Path(b['workspace']) / 'sample.py').read_text())

    def test_execute_with_fake_runner(self):
        calls = []
        def fake(cmd, cwd, timeout):
            calls.append((cmd, cwd, timeout))
            return {'exit_code': 0, 'stdout': '{"type":"done"}\n', 'stderr': '', 'elapsed_seconds': 0.1, 'timed_out': False}
        report = execute(self.manifest, self.root / 'out', self.skill, allow_execute=True, command_runner=fake)
        self.assertEqual(len(calls), 2)
        self.assertEqual([x['status'] for x in report['cases']], ['completed', 'completed'])
        self.assertTrue((self.root / 'out/c1/baseline/stdout.jsonl').is_file())
        self.assertNotIn('$kagent-stack', calls[0][0][-1])
        self.assertIn('$kagent-stack', calls[1][0][-1])

    def test_rejects_traversal_and_duplicate(self):
        for fixture in ('../outside', '/tmp'):
            self.manifest.write_text(json.dumps({'schema_version': 1, 'cases': [
                {'id': 'c1', 'fixture': fixture, 'prompt': 'test'}]}))
            with self.assertRaises(ValueError):
                read_manifest(self.manifest)
        self.manifest.write_text(json.dumps({'schema_version': 1, 'cases': [
            {'id': 'c1', 'fixture': 'fixtures/simple', 'prompt': 'test'},
            {'id': 'c1', 'fixture': 'fixtures/simple', 'prompt': 'test'}]}))
        with self.assertRaises(ValueError):
            read_manifest(self.manifest)

    def test_rejects_symlink(self):
        (self.fixture / 'bad').symlink_to('/tmp')
        with self.assertRaises(ValueError):
            execute(self.manifest, self.root / 'out', self.skill)

    def test_rejects_nonempty_output(self):
        out = self.root / 'out'
        out.mkdir()
        (out / 'keep.txt').write_text('do not overwrite')
        with self.assertRaises(ValueError):
            execute(self.manifest, out, self.skill)
        self.assertEqual((out / 'keep.txt').read_text(), 'do not overwrite')

    def test_command_uses_workspace_write(self):
        cmd = codex_command('test', self.root, self.root / 'last.txt', 'gpt-5')
        self.assertIn('workspace-write', cmd)
        self.assertNotIn('--dangerously-bypass-approvals-and-sandbox', cmd)
        self.assertEqual(cmd[-1], 'test')


if __name__ == '__main__':
    unittest.main()
