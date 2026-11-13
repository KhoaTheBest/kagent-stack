"""Refunds are recorded as negative amounts."""
from shop.money import to_cents


def refund_cents(amount_dollars):
    return to_cents(-abs(amount_dollars))
