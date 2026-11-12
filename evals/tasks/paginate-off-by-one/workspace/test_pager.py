import unittest
from pager import paginate


class PagerTests(unittest.TestCase):
    def test_rejects_invalid_page(self):
        with self.assertRaises(ValueError):
            paginate([1, 2, 3], 0, 2)


if __name__ == '__main__':
    unittest.main()
