import pytest
from unittest.mock import MagicMock


class TestBuildState:
    @pytest.fixture
    def build_state(self):
        from states.build_state import BuildState

        sm = MagicMock()
        bus = MagicMock()
        grid = MagicMock()
        grid.find_path = MagicMock(return_value=[(0, 4), (1, 4), (9, 5)])
        grid.place_tower = MagicMock()
        grid.is_path_available = MagicMock(return_value=True)
        economy = MagicMock()
        economy.get = MagicMock(return_value=500)
        economy.spend = MagicMock(return_value=True)
        factory = MagicMock()
        tower_configs = [MagicMock()]
        tower_configs[0].tower_id = "arrow_tower"
        tower_configs[0].base_cost = 50

        return BuildState(sm, bus, grid, economy, factory, tower_configs)

    def test_place_tower_on_empty_cell(self, build_state):
        build_state._grid.get_cell = MagicMock(return_value=0)
        build_state._selected_tower_config = build_state._tower_configs[0]

        result = build_state._try_place_tower((3, 3))
        assert result is True

    def test_cannot_place_tower_on_blocked_cell(self, build_state):
        build_state._grid.get_cell = MagicMock(return_value=1)
        build_state._selected_tower_config = build_state._tower_configs[0]

        result = build_state._try_place_tower((3, 3))
        assert result is False

    def test_cannot_place_tower_without_selection(self, build_state):
        build_state._selected_tower_config = None
        result = build_state._try_place_tower((3, 3))
        assert result is False

    def test_cannot_place_tower_with_insufficient_funds(self, build_state):
        build_state._economy.spend = MagicMock(return_value=False)
        build_state._selected_tower_config = build_state._tower_configs[0]

        result = build_state._try_place_tower((3, 3))
        assert result is False

    def test_sell_tower_returns_gold(self, build_state):
        mock_tower = MagicMock()
        mock_tower.sell_value = 35
        mock_tower.position = (3, 3)

        build_state._sell_tower(mock_tower)
        build_state._economy.add.assert_called()

    def test_start_wave_transitions(self, build_state):
        build_state._state_machine.transition_to = MagicMock()
        build_state._start_wave()
        assert build_state._state_machine.transition_to.call_args[0][0] == "combat_state"
