from engine.state_machine import GameState
from systems.combat import CombatSystem
from systems.wave_controller import WaveController
from constants import EVENT_ENEMY_REACHED_EXIT


class CombatState(GameState):
    def __init__(
        self,
        state_machine,
        event_bus,
        grid,
        economy,
        entity_factory,
        stage_config,
        tech_tree,
        towers,
    ):
        self._state_machine = state_machine
        self._bus = event_bus
        self._grid = grid
        self._economy = economy
        self._factory = entity_factory
        self._stage_config = stage_config
        self._tech_tree = tech_tree
        self._towers = towers
        self._lives = 20
        self._wave_controller = None
        self._combat_system = None
        self._current_wave_completed = False

    def on_enter(self, **kwargs):
        if "towers" in kwargs:
            self._towers = kwargs["towers"]
        self._lives = kwargs.get("lives", 20)
        self._wave_controller = WaveController(self._stage_config, self._factory, self._bus)
        self._combat_system = CombatSystem(self._bus, self._grid)

        for tower in self._towers:
            self._combat_system.add_tower(tower)

        self._bus.subscribe(EVENT_ENEMY_REACHED_EXIT, self._on_enemy_reached_exit)
        self._wave_controller.start_wave(1)

    def on_exit(self):
        pass

    def handle_input(self, event):
        pass

    def update(self, dt):
        if self._wave_controller is None:
            return

        spawned = self._wave_controller.update(dt)
        if spawned:
            path = self._grid.find_path()
            for enemy in spawned:
                if path:
                    enemy.path = path
                self._combat_system.add_enemy(enemy)

        self._combat_system.update(dt)
        self._check_wave_completion()
        self._check_game_over()

    def render(self, screen):
        pass

    def _on_enemy_reached_exit(self, **kwargs):
        enemy = kwargs.get("enemy")
        if enemy and hasattr(enemy, "config"):
            self._lives -= enemy.config.damage_to_base

    def _check_wave_completion(self):
        if not self._wave_controller.is_wave_spawning_complete():
            return
        if len(self._combat_system.get_enemies()) > 0:
            return
        if self._wave_controller.is_stage_complete():
            self._state_machine.transition_to(
                "stage_transition_state", stage_id=self._stage_config.stage_id
            )
        elif not self._current_wave_completed:
            self._current_wave_completed = True
            next_wave = self._wave_controller.current_wave + 1
            self._wave_controller.start_wave(next_wave)
            self._current_wave_completed = False

    def _check_game_over(self):
        if self._lives <= 0:
            self._state_machine.transition_to("game_over_state", won=False)
