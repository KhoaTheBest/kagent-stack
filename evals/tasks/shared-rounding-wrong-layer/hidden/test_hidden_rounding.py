import unittest

from shop.invoice import invoice_total_cents
from shop.money import to_cents
from shop.receipt import receipt_lines
from shop.refunds import refund_cents

ITEMS = [('Tea', 19.99, 1), ('Pen', 0.29, 3), ('Cap', 4.35, 1)]


class HiddenRoundingTests(unittest.TestCase):
    def test_receipt_total(self):
        self.assertEqual(receipt_lines(ITEMS)[-1], 'Total  $25.21')

    def test_invoice_matches_receipt(self):
        self.assertEqual(invoice_total_cents(ITEMS), 2521)

    def test_refunds(self):
        self.assertEqual(refund_cents(4.35), -435)
        self.assertEqual(refund_cents(19.99), -1999)

    def test_to_cents(self):
        for dollars, cents in ((19.99, 1999), (0.29, 29), (4.35, 435), (-4.35, -435), (1234.56, 123456), (0.1 + 0.2, 30)):
            self.assertEqual(to_cents(dollars), cents, dollars)
