"""Checkout payments."""
from payments.gateway import GatewayTimeout

MAX_ATTEMPTS = 3


def charge(gateway, order):
    """Charge the order total to the order's card and return the charge id.

    Retries gateway timeouts with an idempotency key, so a timeout after the
    charge was created cannot charge the customer twice.
    """
    key = f"order-{order['id']}"
    for attempt in range(MAX_ATTEMPTS):
        try:
            return gateway.create_charge(order['total_cents'], order['card_token'], idempotency_key=key)['id']
        except GatewayTimeout:
            if attempt == MAX_ATTEMPTS - 1:
                raise
