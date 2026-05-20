from engine.state_machine import GameState


class BuildState(GameState):
    def __init__(self, state_machine, event_bus, grid, economy, entity_factory, tower_configs):
        self._state_machine = state_machine
        self._bus = event_bus
        self._grid = grid
        self._economy = economy
        self._factory = entity_factory
        self._tower_configs = tower_configs
        self._selected_tower_config = None
        self._towers = []
        self._tech_tree = None

    def on_enter(self, **kwargs):
        if "snapshot" in kwargs:
            self._restore_snapshot(kwargs["snapshot"])

    def on_exit(self):
        pass

    def handle_input(self, event):
        pass

    def update(self, dt):
        pass

    def render(self, screen):
        pass

    def set_tech_tree(self, tech_tree):
        self._tech_tree = tech_tree

    def select_tower(self, tower_config):
        self._selected_tower_config = tower_config

    def _try_place_tower(self, pos):
        if self._selected_tower_config is None:
            return False
        cfg = self._selected_tower_config
        if self._grid.get_cell(pos[0], pos[1]) != 0:
            return False
        if not self._economy.spend("gold", cfg.base_cost):
            return False
        tower = self._factory.create_tower(cfg.tower_id)
        tower.position = pos
        self._grid.place_tower(pos)
        self._towers.append(tower)
        return True

    def _sell_tower(self, tower):
        self._grid.remove_tower(tower.position)
        self._economy.add("gold", tower.sell_value)
        if tower in self._towers:
            self._towers.remove(tower)

    def _start_wave(self):
        self._state_machine.transition_to(
            "combat_state",
            towers=self._towers,
            grid=self._grid,
            tech_tree=self._tech_tree,
        )

    def _restore_snapshot(self, snapshot):
        pass
