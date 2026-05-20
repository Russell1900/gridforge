import pytest
from unittest.mock import MagicMock


class TestCombatState:
    @pytest.fixture
    def combat_state(self):
        from states.combat_state import CombatState

        sm = MagicMock()
        bus = MagicMock()
        grid = MagicMock()
        grid.find_path = MagicMock(return_value=[(0, 4), (1, 4), (9, 5)])
        economy = MagicMock()
        factory = MagicMock()
        stage_config = MagicMock()
        stage_config.waves = [MagicMock()]
        stage_config.stage_id = "stage_1"

        tech_tree = MagicMock()
        towers = [MagicMock()]

        return CombatState(sm, bus, grid, economy, factory, stage_config, tech_tree, towers)

    def test_on_enter_initializes_systems(self, combat_state):
        combat_state.on_enter()
        assert combat_state._wave_controller is not None
        assert combat_state._combat_system is not None

    def test_update_drives_combat(self, combat_state):
        combat_state.on_enter()
        combat_state._wave_controller.start_wave(1)
        combat_state.update(0.016)
        # Should not crash

    def test_wave_complete_triggers_checkpoint(self, combat_state):
        combat_state.on_enter()
        combat_state._wave_controller._spawn_queue_empty = True
        combat_state._combat_system.get_enemies = MagicMock(return_value=[])
        combat_state._wave_controller.current_wave = 1
        combat_state._check_wave_completion()
        # Should not crash

    def test_all_waves_complete_transitions(self, combat_state):
        combat_state.on_enter()
        combat_state._wave_controller.current_wave = 1
        combat_state._wave_controller._spawn_queue_empty = True
        combat_state._wave_controller.is_stage_complete = MagicMock(return_value=True)
        combat_state._combat_system.get_enemies = MagicMock(return_value=[])
        combat_state._state_machine.transition_to = MagicMock()

        combat_state._check_wave_completion()
        combat_state._state_machine.transition_to.assert_called()

    def test_lives_depleted_transitions_to_game_over(self, combat_state):
        combat_state._lives = 0
        combat_state._state_machine.transition_to = MagicMock()

        combat_state._check_game_over()
        combat_state._state_machine.transition_to.assert_called_with("game_over_state", won=False)
