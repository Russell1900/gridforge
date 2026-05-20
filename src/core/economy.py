class Economy:
    def __init__(self):
        self._currencies = {}

    def register_currency(self, currency_id, initial_amount):
        self._currencies[currency_id] = initial_amount

    def add(self, currency_id, amount):
        if currency_id not in self._currencies:
            self._currencies[currency_id] = 0
        self._currencies[currency_id] += amount

    def spend(self, currency_id, amount):
        if self.get(currency_id) < amount:
            return False
        self._currencies[currency_id] -= amount
        return True

    def get(self, currency_id):
        return self._currencies.get(currency_id, 0)

    def subscribe_to_events(self, event_bus):
        from constants import EVENT_ENEMY_KILLED

        def _on_enemy_killed(**kwargs):
            gold = kwargs.get("gold_amount", 0)
            if gold > 0:
                self.add("gold", gold)

        event_bus.subscribe(EVENT_ENEMY_KILLED, _on_enemy_killed)
