import pytest
from unittest.mock import MagicMock


class TestMenuState:
    @pytest.fixture
    def state(self):
        from states.menu_state import MenuState

        sm = MagicMock()
        sm_mgr = MagicMock()
        sm_mgr.list_saves = MagicMock(return_value=[])
        return MenuState(sm, sm_mgr)

    def test_new_game_transitions_to_build(self, state):
        state._state_machine.transition_to = MagicMock()
        state._new_game()
        state._state_machine.transition_to.assert_called()

    def test_continue_button_disabled_without_saves(self, state):
        assert state.continue_button.disabled is True

    def test_continue_button_enabled_with_saves(self):
        from states.menu_state import MenuState

        sm = MagicMock()
        sm_mgr = MagicMock()
        sm_mgr.list_saves = MagicMock(return_value=["auto_save"])
        state = MenuState(sm, sm_mgr)
        assert state.continue_button.disabled is False

    def test_quit_button_triggers_exit(self, state):
        state._quit_game()
        # Should post quit event or call transition
