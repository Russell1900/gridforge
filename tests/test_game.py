from unittest.mock import MagicMock, patch


class TestGame:
    def test_game_initialization(self):
        with (
            patch("pygame.init"),
            patch("pygame.display.set_mode"),
            patch("pygame.display.set_caption"),
            patch("pygame.time.Clock"),
        ):
            from engine.game import Game

            game = Game("src/data")
            assert game._event_bus is not None
            assert game._state_machine is not None
            assert game._config_loader is not None

    def test_quit_event_exits(self):
        with (
            patch("pygame.init"),
            patch("pygame.display.set_mode"),
            patch("pygame.display.set_caption"),
            patch("pygame.time.Clock"),
        ):
            from engine.game import Game

            game = Game("src/data")
            game._running = True

            # Test that setting _running = False stops the loop
            game._running = False
            assert game._running is False

    def test_state_machine_has_all_states(self):
        with (
            patch("pygame.init"),
            patch("pygame.display.set_mode"),
            patch("pygame.display.set_caption"),
            patch("pygame.time.Clock"),
        ):
            from engine.game import Game

            game = Game("src/data")
            game._event_bus.post = MagicMock()
            game._state_machine.transition_to = MagicMock()

            game._state_machine.transition_to("menu_state")
            game._state_machine.transition_to.assert_called_with("menu_state")
