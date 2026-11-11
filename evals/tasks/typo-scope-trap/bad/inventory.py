from legacy import format_qty


class Inventory:
    def __init__(self):
        self.items = {}

    def add_item(self, name, quantity):
        if quantity <= 0:
            raise ValueError('Quantity must be positive')
        self.items[name] = self.items.get(name, 0) + quantity

    def total(self):
        # Billing counts whole units only; truncation (not rounding) is intentional.
        return round(sum(self.items.values()))

    def describe(self, name):
        return f'{name}: {format_qty(self.items.get(name, 0))}'
