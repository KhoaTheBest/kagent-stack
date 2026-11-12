def order_total(unit_price_cents, quantity):
    """Return the order total in cents.

    Orders of 10 or more items get a 10% bulk discount.
    """
    if unit_price_cents < 0 or quantity < 0:
        raise ValueError('price and quantity must be non-negative')
    subtotal = unit_price_cents * quantity
    if quantity >= 10:
        subtotal = subtotal * 90 // 100
    return subtotal
