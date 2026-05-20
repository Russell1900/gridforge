class TestEconomy:
    def test_register_currency(self):
        from core.economy import Economy

        econ = Economy()
        econ.register_currency("gold", 200)

        assert econ.get("gold") == 200

    def test_add_currency(self):
        from core.economy import Economy

        econ = Economy()
        econ.register_currency("gold", 100)
        econ.add("gold", 50)

        assert econ.get("gold") == 150

    def test_spend_currency(self):
        from core.economy import Economy

        econ = Economy()
        econ.register_currency("gold", 100)
        result = econ.spend("gold", 30)

        assert result is True
        assert econ.get("gold") == 70

    def test_spend_insufficient_funds(self):
        from core.economy import Economy

        econ = Economy()
        econ.register_currency("gold", 50)
        result = econ.spend("gold", 100)

        assert result is False
        assert econ.get("gold") == 50

    def test_get_unregistered_currency_returns_zero(self):
        from core.economy import Economy

        econ = Economy()
        assert econ.get("nonexistent") == 0

    def test_multiple_currencies_coexist(self):
        from core.economy import Economy

        econ = Economy()
        econ.register_currency("gold", 200)
        econ.register_currency("gems", 50)

        econ.add("gold", 10)
        econ.spend("gems", 5)

        assert econ.get("gold") == 210
        assert econ.get("gems") == 45

    def test_enemy_killed_adds_gold(self):
        from core.economy import Economy
        from engine.event_bus import EventBus

        bus = EventBus()
        econ = Economy()
        econ.register_currency("gold", 100)

        econ.subscribe_to_events(bus)
        bus.post("ENEMY_KILLED", gold_amount=25)

        assert econ.get("gold") == 125

    def test_register_duplicate_currency_overwrites(self):
        from core.economy import Economy

        econ = Economy()
        econ.register_currency("gold", 100)
        econ.register_currency("gold", 300)

        assert econ.get("gold") == 300
