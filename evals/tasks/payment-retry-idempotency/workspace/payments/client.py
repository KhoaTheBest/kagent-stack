"""Checkout payments."""


def charge(gateway, order):
    """Charge the order total to the order's card and return the charge id."""
    result = gateway.create_charge(order['total_cents'], order['card_token'])
    return result['id']
