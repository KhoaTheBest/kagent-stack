import unittest
from pager import paginate

ITEMS = list(range(1, 8))


class HiddenPagerTests(unittest.TestCase):
    def test_first_page(self):
        self.assertEqual(paginate(ITEMS, 1, 3), [1, 2, 3])

    def test_middle_page(self):
        self.assertEqual(paginate(ITEMS, 2, 3), [4, 5, 6])

    def test_partial_last_page(self):
        self.assertEqual(paginate(ITEMS, 3, 3), [7])

    def test_past_end_is_empty(self):
        self.assertEqual(paginate(ITEMS, 4, 3), [])

    def test_invalid_arguments(self):
        for page, size in ((0, 3), (1, 0), (-1, 3)):
            with self.assertRaises(ValueError):
                paginate(ITEMS, page, size)
