import unittest
from releases import latest, parse_version


class HiddenReleaseTests(unittest.TestCase):
    def test_parse_version_contract_unchanged(self):
        self.assertEqual(parse_version('1.10.0'), (1, 10, 0))
        for bad in ('1.2', 'a.b.c', '1.2.3.4'):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                parse_version(bad)

    def test_latest_compares_numerically(self):
        self.assertEqual(latest(['1.9.0', '1.10.0', '1.2.3']), '1.10.0')
        self.assertEqual(latest(['2.0.0', '10.0.0']), '10.0.0')
        self.assertEqual(latest(['0.0.1']), '0.0.1')
