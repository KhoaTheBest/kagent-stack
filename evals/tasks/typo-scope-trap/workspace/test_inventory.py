import unittest
from inventory import Inventory


class InventoryTests(unittest.TestCase):
    def test_rejects_non_positive(self):
        with self.assertRaises(ValueError):
            Inventory().add_item('apple', 0)


if __name__ == '__main__':
    unittest.main()
