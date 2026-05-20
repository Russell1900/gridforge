import pytest
from unittest.mock import MagicMock


class TestGameOverState:
    @pytest.fixture
    def state(self):
        from states.game_over_state import GameOverState

        sm = MagicMock()
        return GameOverState(sm)

    def test_victory_screen(self, state):
        state.on_enter(won=True)
        assert state._won is True

    def test_defeat_screen(self, state):
        state.on_enter(won=False)
        assert state._won is False

    def test_return_to_menu(self, state):
        state._return_to_menu()
        state._state_machine.transition_to.assert_called_with("menu_state")

    def test_play_again(self, state):
        state._play_again()
        state._state_machine.transition_to.assert_called_with("build_state")
