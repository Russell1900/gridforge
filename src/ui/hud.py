from constants import EVENT_WAVE_STARTED, EVENT_LIFE_LOST
from ui.widgets import Button


class HUD:
    def __init__(self, x, y, width, height, event_bus, economy, stage_num=1, wave_num=1, lives=20):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self._bus = event_bus
        self._economy = economy
        self.stage_num = stage_num
        self.wave_num = wave_num
        self.lives = lives

        self.tech_button = Button(width - 100, y + 5, 90, height - 10, "Tech")

        event_bus.subscribe(EVENT_WAVE_STARTED, self._on_wave_started)
        event_bus.subscribe(EVENT_LIFE_LOST, self._on_life_lost)

    def _on_wave_started(self, **kwargs):
        self.wave_num = kwargs.get("wave_num", self.wave_num)

    def _on_life_lost(self, **kwargs):
        self.lives = kwargs.get("remaining_lives", self.lives)

    def get_currency_text(self, currency_id):
        return str(self._economy.get(currency_id))
