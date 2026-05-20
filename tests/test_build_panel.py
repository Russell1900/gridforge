import pytest
from unittest.mock import MagicMock


class TestBuildPanel:
    @pytest.fixture
    def bus(self):
        from engine.event_bus import EventBus

        return EventBus()

    @pytest.fixture
    def economy(self):
        e = MagicMock()
        e.get = MagicMock(return_value=500)
        e.spend = MagicMock(return_value=True)
        e.add = MagicMock()
        return e

    @pytest.fixture
    def tower_configs(self):
        from core.config_loader import (
            TowerConfig,
            TowerLevelData,
            TowerVisualConfig,
            ProjectileVisualConfig,
        )

        visual = TowerVisualConfig(
            shape="triangle",
            color=[100, 200, 100],
            size=0.7,
            outline_color=[150, 255, 150],
            outline_width=2,
            projectile=ProjectileVisualConfig(
                shape="circle",
                color=[255, 255, 100],
                size=4,
                speed=300,
            ),
        )
        base = TowerLevelData(
            damage=10,
            attack_speed=1.5,
            range=3.0,
            splash_radius=0,
            splash_damage_ratio=0.0,
            projectile_behavior="basic_projectile",
            projectile_speed=300,
            targeting="first",
        )
        cfg = TowerConfig(
            tower_id="arrow_tower",
            name="Arrow",
            description="Fast",
            base_cost=50,
            sell_ratio=0.7,
            max_hp=100,
            behavior_class="basic_attack",
            base_stats=base,
            upgrades=[],
            visual=visual,
        )
        return [cfg]

    def test_tower_buttons_created(self, bus, economy, tower_configs):
        from ui.build_panel import BuildPanel

        panel = BuildPanel(800, 40, 224, 728, bus, economy, tower_configs)
        assert len(panel.tower_buttons) == 1

    def test_select_tower_shows_info(self, bus, economy, tower_configs):
        from ui.build_panel import BuildPanel

        panel = BuildPanel(800, 40, 224, 728, bus, economy, tower_configs)
        panel.select_tower(tower_configs[0])
        assert panel.selected_tower is tower_configs[0]

    def test_start_wave_button_callback(self, bus, economy, tower_configs):
        from ui.build_panel import BuildPanel

        panel = BuildPanel(800, 40, 224, 728, bus, economy, tower_configs)
        callback_called = []

        panel.set_start_wave_callback(lambda: callback_called.append(True))
        panel.start_wave_button.callback()
        assert len(callback_called) == 1

    def test_upgrade_button_disabled_at_max_level(self, bus, economy, tower_configs):
        from ui.build_panel import BuildPanel
        from unittest.mock import MagicMock

        panel = BuildPanel(800, 40, 224, 728, bus, economy, tower_configs)
        mock_tower = MagicMock()
        mock_tower.config = tower_configs[0]
        mock_tower.upgrade_cost = None
        mock_tower.level = 1
        mock_tower.max_level = 1

        panel.select_tower(mock_tower.config)
        panel._selected_tower_instance = mock_tower
        panel._update_tower_info()
        assert panel.upgrade_button.disabled is True

    def test_sell_button_shows_value(self, bus, economy, tower_configs):
        from ui.build_panel import BuildPanel
        from unittest.mock import MagicMock

        panel = BuildPanel(800, 40, 224, 728, bus, economy, tower_configs)
        mock_tower = MagicMock()
        mock_tower.config = tower_configs[0]
        mock_tower.sell_value = 35

        panel.select_tower(mock_tower.config)
        panel._selected_tower_instance = mock_tower
        panel._update_tower_info()
        assert panel.sell_button is not None

    def test_set_phase_combat_disables_build(self, bus, economy, tower_configs):
        from ui.build_panel import BuildPanel

        panel = BuildPanel(800, 40, 224, 728, bus, economy, tower_configs)
        panel.set_phase("combat")
        assert panel.is_build_enabled is False

    def test_set_phase_build_enables(self, bus, economy, tower_configs):
        from ui.build_panel import BuildPanel

        panel = BuildPanel(800, 40, 224, 728, bus, economy, tower_configs)
        panel.set_phase("build")
        assert panel.is_build_enabled is True
