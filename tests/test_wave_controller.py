import pytest
from unittest.mock import MagicMock


class TestWaveController:
    @pytest.fixture
    def stage_config(self):
        from core.config_loader import (
            StageConfig,
            GridConfig,
            WaveConfig,
            EnemySpawnGroup,
        )

        return StageConfig(
            stage_id="stage_1",
            name="Test Stage",
            grid=GridConfig(width=10, height=10, entry=[0, 4], exit=[9, 5]),
            available_towers=[],
            waves=[
                WaveConfig(
                    wave=1,
                    enemies=[
                        EnemySpawnGroup(type="basic", count=3, spawn_interval=0.5, start_delay=0.0),
                    ],
                ),
                WaveConfig(
                    wave=2,
                    enemies=[
                        EnemySpawnGroup(type="basic", count=2, spawn_interval=1.0, start_delay=1.0),
                        EnemySpawnGroup(type="fast", count=2, spawn_interval=0.5, start_delay=3.0),
                    ],
                ),
            ],
        )

    @pytest.fixture
    def mock_factory(self):
        f = MagicMock()
        f.create_enemy = MagicMock(return_value=MagicMock())
        return f

    @pytest.fixture
    def mock_bus(self):
        from engine.event_bus import EventBus

        return EventBus()

    def test_initial_wave_is_none(self, stage_config, mock_factory, mock_bus):
        from systems.wave_controller import WaveController

        wc = WaveController(stage_config, mock_factory, mock_bus)
        assert wc.current_wave is None

    def test_start_wave_begins_spawning(self, stage_config, mock_factory, mock_bus):
        from systems.wave_controller import WaveController

        wc = WaveController(stage_config, mock_factory, mock_bus)
        wc.start_wave(1)
        assert wc.current_wave == 1

    def test_spawns_enemies_on_interval(self, stage_config, mock_factory, mock_bus):
        from systems.wave_controller import WaveController

        wc = WaveController(stage_config, mock_factory, mock_bus)
        wc.start_wave(1)

        # First spawn at delay=0
        spawned = wc.update(0.01)
        assert len(spawned) == 1  # basic, first of 3

        # After 0.5s, second spawn
        spawned = wc.update(0.5)
        assert len(spawned) == 1

    def test_start_delay_respected(self, stage_config, mock_factory, mock_bus):
        from systems.wave_controller import WaveController

        wc = WaveController(stage_config, mock_factory, mock_bus)
        wc.start_wave(2)

        # First group has start_delay=1.0, shouldn't spawn immediately
        spawned = wc.update(0.5)
        assert len(spawned) == 0

        # After 1.0s total, should spawn
        spawned = wc.update(0.6)
        assert len(spawned) == 1

    def test_is_wave_complete(self, stage_config, mock_factory, mock_bus):
        from systems.wave_controller import WaveController

        wc = WaveController(stage_config, mock_factory, mock_bus)
        wc.start_wave(1)

        # Spawn all 3 enemies
        spawned = wc.update(0.01)  # t=0
        spawned += wc.update(0.5)  # t=0.5
        spawned += wc.update(0.5)  # t=1.0

        # All groups spawned and no pending spawns
        assert wc.is_wave_spawning_complete() is True

    def test_is_stage_complete(self, stage_config, mock_factory, mock_bus):
        from systems.wave_controller import WaveController

        wc = WaveController(stage_config, mock_factory, mock_bus)
        wc.start_wave(1)
        assert wc.is_stage_complete() is False

        wc.start_wave(2)
        assert wc.current_wave == 2
        # After wave 2 is done spawning (not complete, but spawning finished)
        # is_stage_complete checks if all waves are done
        assert wc.is_stage_complete() is False

    def test_start_wave_invalid_index(self, stage_config, mock_factory, mock_bus):
        from systems.wave_controller import WaveController

        wc = WaveController(stage_config, mock_factory, mock_bus)
        with pytest.raises(ValueError):
            wc.start_wave(0)

        with pytest.raises(ValueError):
            wc.start_wave(3)  # only 2 waves
