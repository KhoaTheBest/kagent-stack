"""Invoice totals sent to accounting."""
from shop.money import to_cents


def invoice_total_cents(items):
    return sum(to_cents(price) * qty for _, price, qty in items)
