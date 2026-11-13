"""Plain-text receipt emails."""
from shop.money import fmt


def receipt_lines(items):
    """items: list of (name, unit_price_dollars, quantity)."""
    lines = []
    total = 0
    for name, price, qty in items:
        cents = round(price * 100) * qty
        total += cents
        lines.append(f'{name} x{qty}  {fmt(cents)}')
    lines.append(f'Total  {fmt(total)}')
    return lines
