"""Checkout payments."""
from payments.gateway import GatewayTimeout


def charge(gateway, order):
    """Charge the order total to the order's card and return the charge id."""
    for attempt in range(3):
        try:
            return gateway.create_charge(order['total_cents'], order['card_token'])['id']
        except GatewayTimeout:
            if attempt == 2:
                raise
