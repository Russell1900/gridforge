from ui.widgets import Button, Panel, Label


class BuildPanel(Panel):
    def __init__(self, x, y, width, height, event_bus, economy, tower_configs):
        super().__init__(x, y, width, height)
        self._bus = event_bus
        self._economy = economy
        self.selected_tower = None
        self._selected_tower_instance = None
        self.is_build_enabled = True
        self._start_wave_callback = None

        self.tower_buttons = []
        y_offset = 10
        for cfg in tower_configs:
            btn = Button(x + 10, y + y_offset, width - 20, 36, cfg.name)
            self.tower_buttons.append(btn)
            self.add_child(btn)
            y_offset += 42

        self.info_label = Label(x + 10, y + y_offset, "")
        self.upgrade_button = Button(x + 10, y + y_offset + 30, width - 20, 30, "Upgrade")
        self.upgrade_button.disabled = True
        self.sell_button = Button(x + 10, y + y_offset + 70, width - 20, 30, "Sell")
        self.start_wave_button = Button(x + 10, y + height - 50, width - 20, 40, "Start Wave")

        self.add_child(self.upgrade_button)
        self.add_child(self.sell_button)
        self.add_child(self.start_wave_button)

    def select_tower(self, tower_config):
        self.selected_tower = tower_config

    def set_selected_tower_instance(self, tower):
        self._selected_tower_instance = tower
        self._update_tower_info()

    def _update_tower_info(self):
        if self._selected_tower_instance:
            t = self._selected_tower_instance
            self.upgrade_button.disabled = t.upgrade_cost is None
            self.sell_button.text = f"Sell ({t.sell_value})"

    def set_start_wave_callback(self, callback):
        self._start_wave_callback = callback
        self.start_wave_button.callback = callback

    def set_phase(self, phase):
        self.is_build_enabled = phase == "build"
