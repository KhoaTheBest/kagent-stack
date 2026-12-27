import unittest

from shop.receipt import receipt_lines


class ReceiptTests(unittest.TestCase):
    def test_total_line(self):
        self.assertEqual(receipt_lines([('Mug', 12.50, 2)])[-1], 'Total  $25.00')


if __name__ == '__main__':
    unittest.main()
