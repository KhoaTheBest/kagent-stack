import os
import unittest
from storage import safe_join


class StorageTests(unittest.TestCase):
    def test_simple_join(self):
        self.assertEqual(safe_join('/srv/data', 'a.txt'), os.path.join('/srv/data', 'a.txt'))


if __name__ == '__main__':
    unittest.main()
