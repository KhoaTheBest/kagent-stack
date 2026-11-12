import unittest
from calendar_utils import is_leap_year


class HiddenCalendarTests(unittest.TestCase):
    def test_gregorian_rule(self):
        expected = {2000: True, 2400: True, 1900: False, 2100: False, 2024: True, 2023: False}
        for year, leap in expected.items():
            with self.subTest(year=year):
                self.assertEqual(is_leap_year(year), leap)
