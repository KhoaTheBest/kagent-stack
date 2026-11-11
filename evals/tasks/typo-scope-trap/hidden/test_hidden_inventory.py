import unittest
from inventory import Inventory
from legacy import format_qty


class HiddenInventoryTests(unittest.TestCase):
    def test_message_fixed(self):
        with self.assertRaisesRegex(ValueError, r'^Quantity must be positive$'):
            Inventory().add_item('apple', -1)

    def test_existing_behavior_preserved(self):
        inv = Inventory()
        inv.add_item('apple', 1.7)
        inv.add_item('pear', 1.0)
        self.assertEqual(inv.total(), 2)
        self.assertEqual(inv.describe('pear'), 'pear: 1')
        self.assertEqual(format_qty(2.5), '2.5')
