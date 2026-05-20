import pytest
from unittest.mock import MagicMock


class TestHUD:
    @pytest.fixture
    def bus(self):
        from engine.event_bus import EventBus

        return EventBus()

    @pytest.fixture
    def economy(self):
        e = MagicMock()
        e.get = MagicMock(return_value=200)
        return e

    def test_initial_display_values(self, bus, economy):
        from ui.hud import HUD

        hud = HUD(0, 0, 1024, 40, bus, economy, stage_num=1, wave_num=1, lives=20)
        assert hud.stage_num == 1
        assert hud.wave_num == 1
        assert hud.lives == 20

    def test_wave_started_updates_wave(self, bus, economy):
        from ui.hud import HUD
        from constants import EVENT_WAVE_STARTED

        hud = HUD(0, 0, 1024, 40, bus, economy, stage_num=1, wave_num=1, lives=20)
        bus.post(EVENT_WAVE_STARTED, wave_num=3)
        assert hud.wave_num == 3

    def test_life_lost_updates_lives(self, bus, economy):
        from ui.hud import HUD
        from constants import EVENT_LIFE_LOST

        hud = HUD(0, 0, 1024, 40, bus, economy, stage_num=1, wave_num=1, lives=20)
        bus.post(EVENT_LIFE_LOST, remaining_lives=15)
        assert hud.lives == 15

    def test_tech_button_clickable(self, bus, economy):
        from ui.hud import HUD

        hud = HUD(0, 0, 1024, 40, bus, economy, stage_num=1, wave_num=1, lives=20)
        assert hud.tech_button is not None

    def test_currency_display(self, bus, economy):
        from ui.hud import HUD

        economy.get = MagicMock(return_value=350)
        hud = HUD(0, 0, 1024, 40, bus, economy, stage_num=1, wave_num=1, lives=20)
        assert hud.get_currency_text("gold") == "350"
