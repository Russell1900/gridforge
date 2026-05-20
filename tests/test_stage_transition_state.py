import pytest
from unittest.mock import MagicMock


class TestStageTransitionState:
    @pytest.fixture
    def state(self):
        from states.stage_transition_state import StageTransitionState

        sm = MagicMock()
        return StageTransitionState(sm)

    def test_key_press_transitions_to_next_stage(self, state):
        state.on_enter(stage_id="stage_1")

        state.handle_input({"type": "key_down"})
        state.update(0.1)
        state._state_machine.transition_to.assert_called()

    def test_timeout_transitions_automatically(self, state):
        state.on_enter(stage_id="stage_1")
        state._timer = 0.01

        state.update(1.0)
        state._state_machine.transition_to.assert_called()
