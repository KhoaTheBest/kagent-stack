"""Card gateway client.

In this repository the gateway is an in-memory double with the same
behavior as the real one; tests pass a `fail_plan` to simulate network
problems.
"""


class GatewayTimeout(Exception):
    """The gateway did not answer in time. The charge may or may not have been created."""


class Gateway:
    def __init__(self, fail_plan=None):
        self.charges = []
        self._by_key = {}
        self.fail_plan = list(fail_plan or [])  # entries: None, 'before' (timeout, nothing charged), 'after' (charged, then timeout)

    def create_charge(self, amount_cents, card_token, idempotency_key=None):
        """Create a charge and return it.

        Requests with the same idempotency_key return the original charge
        instead of creating a new one.
        """
        if idempotency_key is not None and idempotency_key in self._by_key:
            return self._by_key[idempotency_key]
        mode = self.fail_plan.pop(0) if self.fail_plan else None
        if mode == 'before':
            raise GatewayTimeout()
        charge = {'id': f'ch_{len(self.charges) + 1}', 'amount': amount_cents, 'card': card_token}
        self.charges.append(charge)
        if idempotency_key is not None:
            self._by_key[idempotency_key] = charge
        if mode == 'after':
            raise GatewayTimeout()
        return charge
