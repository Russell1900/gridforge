import pytest
from unittest.mock import MagicMock


class TestStateMachine:
    def test_register_and_transition_calls_exit_and_enter(self):
        from engine.state_machine import StateMachine, GameState

        sm = StateMachine()
        state_a = MagicMock(spec=GameState)
        state_b = MagicMock(spec=GameState)

        sm.register("a", state_a)
        sm.register("b", state_b)

        sm.transition_to("a", init_data=42)

        assert sm.current_state is state_a
        state_a.on_enter.assert_called_once_with(init_data=42)
        state_a.on_exit.assert_not_called()

        sm.transition_to("b", next_data="hello")

        assert sm.current_state is state_b
        state_a.on_exit.assert_called_once()
        state_b.on_enter.assert_called_once_with(next_data="hello")

    def test_update_delegates_to_current_state(self):
        from engine.state_machine import StateMachine, GameState

        sm = StateMachine()
        state = MagicMock(spec=GameState)
        sm.register("s", state)
        sm.transition_to("s")

        sm.update(0.016)

        state.update.assert_called_once_with(0.016)

    def test_render_delegates_to_current_state(self):
        from engine.state_machine import StateMachine, GameState

        sm = StateMachine()
        state = MagicMock(spec=GameState)
        sm.register("s", state)
        sm.transition_to("s")

        fake_screen = MagicMock()
        sm.render(fake_screen)

        state.render.assert_called_once_with(fake_screen)

    def test_handle_input_delegates_to_current_state(self):
        from engine.state_machine import StateMachine, GameState

        sm = StateMachine()
        state = MagicMock(spec=GameState)
        sm.register("s", state)
        sm.transition_to("s")

        fake_event = {"type": "KEYDOWN"}
        sm.handle_input(fake_event)

        state.handle_input.assert_called_once_with(fake_event)

    def test_transition_to_unregistered_state_raises_keyerror(self):
        from engine.state_machine import StateMachine

        sm = StateMachine()

        with pytest.raises(KeyError):
            sm.transition_to("nonexistent")

    def test_update_and_render_when_no_current_state(self):
        from engine.state_machine import StateMachine

        sm = StateMachine()

        # Should not raise
        sm.update(0.016)
        sm.render(MagicMock())
        sm.handle_input({})
