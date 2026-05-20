class GameState:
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


class StateMachine:
    def __init__(self):
        self._states = {}
        self.current_state = None

    def register(self, name, state):
        self._states[name] = state

    def transition_to(self, name, **kwargs):
        if name not in self._states:
            raise KeyError(f"State '{name}' is not registered")
        if self.current_state is not None:
            self.current_state.on_exit()
        self.current_state = self._states[name]
        self.current_state.on_enter(**kwargs)

    def update(self, dt):
        if self.current_state is not None:
            self.current_state.update(dt)

    def render(self, screen):
        if self.current_state is not None:
            self.current_state.render(screen)

    def handle_input(self, event):
        if self.current_state is not None:
            self.current_state.handle_input(event)
