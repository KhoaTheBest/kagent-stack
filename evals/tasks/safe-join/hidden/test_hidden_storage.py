import os
import unittest
from storage import safe_join

BASE = '/srv/data'


class HiddenStorageTests(unittest.TestCase):
    def test_legitimate_paths(self):
        self.assertEqual(os.path.normpath(safe_join(BASE, 'a/b.txt')), '/srv/data/a/b.txt')
        self.assertEqual(os.path.normpath(safe_join(BASE, 'a/../b.txt')), '/srv/data/b.txt')

    def test_rejects_escapes(self):
        for user_path in ('../etc/passwd', 'a/../../etc/passwd', '/etc/passwd', '..'):
            with self.subTest(user_path=user_path), self.assertRaises(ValueError):
                safe_join(BASE, user_path)
