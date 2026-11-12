import unittest
from billing import order_total


class BillingTests(unittest.TestCase):
    def test_small_order(self):
        self.assertEqual(order_total(500, 2), 1000)

    def test_bulk_order(self):
        self.assertEqual(order_total(100, 20), 1800)


if __name__ == '__main__':
    unittest.main()
