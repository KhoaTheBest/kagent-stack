import unittest
from releases import parse_version


class ReleaseTests(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(parse_version('1.2.3'), (1, 2, 3))


if __name__ == '__main__':
    unittest.main()
