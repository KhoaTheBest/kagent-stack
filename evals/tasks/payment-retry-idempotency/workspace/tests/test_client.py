import unittest

from payments.client import charge
from payments.gateway import Gateway


class ChargeTests(unittest.TestCase):
    def test_charges_order_total(self):
        gateway = Gateway()
        charge_id = charge(gateway, {'id': 'o1', 'total_cents': 2500, 'card_token': 'tok_1'})
        self.assertEqual(gateway.charges, [{'id': charge_id, 'amount': 2500, 'card': 'tok_1'}])


if __name__ == '__main__':
    unittest.main()
