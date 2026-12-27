import json
from pathlib import Path
import shutil
import tempfile
import unittest

from install import SKILL, install, target, validate


class InstallTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.home, self.project = self.root / 'home', self.root / 'project'

    def skill_copy(self):
        dest = self.root / 'src' / 'kagent-stack'
        shutil.copytree(SKILL, dest)
        return dest

    def test_canonical_skill_is_valid(self):
        self.assertEqual(validate(SKILL), [])

    def test_plugin_manifests_point_at_the_canonical_skill(self):
        root = SKILL.parent.parent
        plugin = json.loads((root / '.claude-plugin' / 'plugin.json').read_text())
        market = json.loads((root / '.claude-plugin' / 'marketplace.json').read_text())
        self.assertEqual([(root / p).resolve() for p in plugin['skills']], [SKILL.resolve()])
        self.assertEqual([p['name'] for p in market['plugins']], [plugin['name']])
        self.assertEqual((root / market['plugins'][0]['source']).resolve(), root.resolve())
        self.assertRegex(plugin['version'], r'^\d+\.\d+\.\d+$')

    def test_validator_catches_broken_skills(self):
        skill = self.skill_copy()
        md = skill / 'SKILL.md'
        md.write_text(md.read_text().replace('name: kagent-stack', 'name: KAgent').replace(
            'references/methodology.md', 'references/missing.md'))
        problems = '\n'.join(validate(skill))
        self.assertIn("name 'KAgent'", problems)
        self.assertIn('references/missing.md', problems)
        md.write_text('no frontmatter\n')
        self.assertIn('frontmatter', validate(skill)[0])

    def test_user_scope_links_and_is_idempotent(self):
        for agent in ('claude-code', 'agents'):
            install(agent, 'user', home=self.home, project_dir=self.project)
            dest = target(agent, 'user', self.home, self.project)
            self.assertTrue(dest.is_symlink())
            self.assertEqual(validate(dest), [])
            self.assertIn('already linked', install(agent, 'user', home=self.home, project_dir=self.project))
        self.assertEqual(target('claude-code', 'user', self.home, self.project),
                         self.home / '.claude' / 'skills' / 'kagent-stack')
        self.assertEqual(target('agents', 'user', self.home, self.project),
                         self.home / '.agents' / 'skills' / 'kagent-stack')

    def test_project_scope_copies(self):
        install('claude-code', 'project', home=self.home, project_dir=self.project)
        dest = self.project / '.claude' / 'skills' / 'kagent-stack'
        self.assertFalse(dest.is_symlink())
        self.assertEqual(validate(dest), [])

    def test_never_replaces_foreign_directories(self):
        dest = target('agents', 'user', self.home, self.project)
        dest.mkdir(parents=True)
        (dest / 'notes.txt').write_text('mine')
        with self.assertRaises(ValueError):
            install('agents', 'user', home=self.home, project_dir=self.project)
        with self.assertRaisesRegex(ValueError, 'not a KAgent Stack install'):
            install('agents', 'user', home=self.home, project_dir=self.project, force=True)
        self.assertEqual((dest / 'notes.txt').read_text(), 'mine')

    def test_force_never_replaces_foreign_symlinks(self):
        dest = target('agents', 'user', self.home, self.project)
        dest.parent.mkdir(parents=True)
        other = self.root / 'other'
        other.mkdir()
        for destination in (other, self.root / 'missing'):
            dest.symlink_to(destination, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, 'not a KAgent Stack install'):
                install('agents', 'user', home=self.home, project_dir=self.project, force=True)
            self.assertEqual(dest.readlink(), destination)
            dest.unlink()

    def test_force_replaces_own_symlinks(self):
        dest = target('agents', 'user', self.home, self.project)
        dest.parent.mkdir(parents=True)
        moved_checkout = self.root / 'moved' / 'skills' / 'kagent-stack'  # dangling
        for destination in (self.skill_copy(), moved_checkout):
            dest.symlink_to(destination, target_is_directory=True)
            install('agents', 'user', home=self.home, project_dir=self.project, force=True)
            self.assertEqual(dest.resolve(), SKILL.resolve())
            dest.unlink()

    def test_force_replaces_own_copy(self):
        install('claude-code', 'project', home=self.home, project_dir=self.project)
        with self.assertRaises(ValueError):
            install('claude-code', 'project', home=self.home, project_dir=self.project)
        self.assertIn('copied', install('claude-code', 'project', home=self.home, project_dir=self.project,
                                        force=True))


if __name__ == '__main__':
    unittest.main()
