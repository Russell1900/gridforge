import pygame
from engine.event_bus import EventBus
from engine.state_machine import StateMachine
from core.config_loader import ConfigLoader
from core.save_manager import SaveManager
from core.economy import Economy
from core.grid import Grid
from entities.factory import EntityFactory
from systems.tech_tree import TechTree
from states.menu_state import MenuState
from states.build_state import BuildState
from states.combat_state import CombatState
from states.stage_transition_state import StageTransitionState
from states.game_over_state import GameOverState


class Game:
    def __init__(self, data_dir):
        self._config_loader = ConfigLoader(data_dir)
        self._settings = self._config_loader.load_settings()
        self._save_manager = SaveManager("saves")

        pygame.init()
        self._screen = pygame.display.set_mode(
            (self._settings.window.design_width, self._settings.window.design_height),
            pygame.RESIZABLE if self._settings.window.resizable else 0,
        )
        pygame.display.set_caption(self._settings.window.title)
        self._clock = pygame.time.Clock()

        self._event_bus = EventBus()
        self._state_machine = StateMachine()

        self._setup_states()
        self._state_machine.transition_to("menu_state")
        self._running = True

    def _setup_states(self):
        settings = self._settings

        # Shared services
        grid = Grid(
            width=10,
            height=10,
            entry=(0, 4),
            exit_pos=(9, 5),
        )
        economy = Economy()
        for currency_id, cfg in settings.currencies.items():
            economy.register_currency(currency_id, cfg.get("initial", 0))
        economy.subscribe_to_events(self._event_bus)

        factory = EntityFactory(self._config_loader)

        # Tower configs for build panel
        tower_ids = self._config_loader.get_available_tower_ids()
        tower_configs = [self._config_loader.load_tower_config(tid) for tid in tower_ids]

        # Stage config
        stage_config = None
        if settings.stages:
            stage_config = self._config_loader.load_stage_config(settings.stages[0])

        # Tech tree
        tech_nodes = self._config_loader.load_tech_tree()
        tech_tree = TechTree(tech_nodes)

        # States
        menu_state = MenuState(self._state_machine, self._save_manager)

        build_state = BuildState(
            self._state_machine,
            self._event_bus,
            grid,
            economy,
            factory,
            tower_configs,
        )
        build_state.set_tech_tree(tech_tree)

        combat_state = CombatState(
            self._state_machine,
            self._event_bus,
            grid,
            economy,
            factory,
            stage_config,
            tech_tree,
            [],
        )

        stage_transition = StageTransitionState(self._state_machine)
        game_over = GameOverState(self._state_machine)

        self._state_machine.register("menu_state", menu_state)
        self._state_machine.register("build_state", build_state)
        self._state_machine.register("combat_state", combat_state)
        self._state_machine.register("stage_transition_state", stage_transition)
        self._state_machine.register("game_over_state", game_over)

    def run(self):
        while self._running:
            dt = self._clock.tick(self._settings.gameplay.default_fps) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self._running = False
                self._state_machine.handle_input(event)

            self._state_machine.update(dt)
            self._screen.fill((20, 20, 30))
            self._state_machine.render(self._screen)
            pygame.display.flip()

        pygame.quit()
