from engine.state_machine import GameState


class GameOverState(GameState):
    def __init__(self, state_machine):
        self._state_machine = state_machine
        self._won = False

    def on_enter(self, **kwargs):
        self._won = kwargs.get("won", False)

    def on_exit(self):
        pass

    def handle_input(self, event):
        pass

    def update(self, dt):
        pass

    def render(self, screen):
        pass

    def _return_to_menu(self):
        self._state_machine.transition_to("menu_state")

    def _play_again(self):
        self._state_machine.transition_to("build_state")
