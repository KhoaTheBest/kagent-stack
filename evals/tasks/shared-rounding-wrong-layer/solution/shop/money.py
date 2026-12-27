"""Money helpers shared by checkout, receipts, invoices and refunds."""


def to_cents(amount):
    """Convert a dollar amount (float) to integer cents."""
    return int(round(amount * 100))


def fmt(cents):
    sign = '-' if cents < 0 else ''
    cents = abs(cents)
    return f'{sign}${cents // 100}.{cents % 100:02d}'
