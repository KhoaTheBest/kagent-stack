import unittest
from calendar_utils import is_leap_year


class CalendarTests(unittest.TestCase):
    def test_ordinary_years(self):
        self.assertTrue(is_leap_year(2024))
        self.assertFalse(is_leap_year(2023))


if __name__ == '__main__':
    unittest.main()
