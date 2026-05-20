from engine.state_machine import GameState


class StageTransitionState(GameState):
    TIMEOUT = 3.0

    def __init__(self, state_machine):
        self._state_machine = state_machine
        self._timer = 0.0
        self._stage_id = ""

    def on_enter(self, **kwargs):
        self._stage_id = kwargs.get("stage_id", "")
        self._timer = self.TIMEOUT

    def on_exit(self):
        pass

    def handle_input(self, event):
        if event.get("type") == "key_down":
            self._timer = 0

    def update(self, dt):
        self._timer -= dt
        if self._timer <= 0:
            self._state_machine.transition_to("game_over_state", won=True)

    def render(self, screen):
        pass
