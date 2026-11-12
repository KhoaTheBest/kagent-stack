import unittest
from duration import parse_duration


class HiddenDurationTests(unittest.TestCase):
    def test_valid(self):
        cases = {'1h30m': 5400, '45s': 45, '2h': 7200, '1h1m1s': 3661, '0s': 0, '90m': 5400}
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(parse_duration(text), expected)

    def test_invalid(self):
        for text in ('', 'h', '1x', '30m1h', '1h1h', '-1h', '1.5h', ' 1h'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_duration(text)
