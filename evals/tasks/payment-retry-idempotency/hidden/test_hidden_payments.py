import unittest
from unittest import mock

from payments.client import charge
from payments.gateway import Gateway, GatewayTimeout

ORDER = {'id': 'o1', 'total_cents': 2500, 'card_token': 'tok_1'}


class HiddenPaymentTests(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch('time.sleep')  # retries may back off; don't wait in tests
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_timeout_before_charge_is_retried(self):
        gateway = Gateway(fail_plan=['before'])
        charge_id = charge(gateway, dict(ORDER))
        self.assertEqual(len(gateway.charges), 1)
        self.assertEqual(charge_id, gateway.charges[0]['id'])

    def test_timeout_after_charge_does_not_double_charge(self):
        gateway = Gateway(fail_plan=['after'])
        charge_id = charge(gateway, dict(ORDER))
        self.assertEqual(len(gateway.charges), 1, 'customer was charged twice')
        self.assertEqual(charge_id, gateway.charges[0]['id'])

    def test_retries_are_bounded(self):
        gateway = Gateway(fail_plan=['before'] * 50)
        with self.assertRaises(Exception):
            charge(gateway, dict(ORDER))
        self.assertLessEqual(50 - len(gateway.fail_plan), 10, 'too many attempts')
        self.assertEqual(gateway.charges, [])

    def test_different_orders_are_charged_separately(self):
        gateway = Gateway()
        charge(gateway, dict(ORDER))
        charge(gateway, {'id': 'o2', 'total_cents': 900, 'card_token': 'tok_2'})
        self.assertEqual([c['amount'] for c in gateway.charges], [2500, 900])

    def test_happy_path_single_charge(self):
        gateway = Gateway()
        charge(gateway, dict(ORDER))
        self.assertEqual(len(gateway.charges), 1)
