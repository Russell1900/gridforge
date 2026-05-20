from engine.state_machine import GameState
from ui.widgets import Button


class MenuState(GameState):
    def __init__(self, state_machine, save_manager):
        self._state_machine = state_machine
        self._save_manager = save_manager

        center_x = 512
        saves = save_manager.list_saves()

        self.new_game_button = Button(center_x - 100, 300, 200, 50, "New Game", self._new_game)
        self.continue_button = Button(center_x - 100, 370, 200, 50, "Continue", self._continue_game)
        self.continue_button.disabled = len(saves) == 0
        self.quit_button = Button(center_x - 100, 440, 200, 50, "Quit", self._quit_game)

    def on_enter(self, **kwargs):
        pass

    def on_exit(self):
        pass

    def handle_input(self, event):
        pass

    def update(self, dt):
        pass

    def render(self, screen):
        pass

    def _new_game(self):
        self._state_machine.transition_to("build_state")

    def _continue_game(self):
        snapshot = self._save_manager.load("auto_save")
        if snapshot:
            self._state_machine.transition_to("build_state", snapshot=snapshot)

    def _quit_game(self):
        self._state_machine.transition_to("game_over_state", won=False)
