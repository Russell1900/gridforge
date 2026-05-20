"""
End-to-end verification: ensure the full game initializes and runs without crashing.

This test exercises the complete module dependency graph:
  engine → core → entities → systems → ui → states → Game
"""

from unittest.mock import patch


class TestEndToEnd:
    def test_full_initialization_chain(self):
        """Verify Game constructs without crashing (with mocked pygame display)."""
        with (
            patch("pygame.init"),
            patch("pygame.display.set_mode"),
            patch("pygame.display.set_caption"),
            patch("pygame.time.Clock"),
            patch("pygame.display.flip"),
            patch("pygame.event.get", return_value=[]),
        ):
            from engine.game import Game

            game = Game("src/data")
            assert game._state_machine is not None
            assert game._event_bus is not None

    def test_all_modules_importable(self):
        """Every source module should import without errors."""
        modules = [
            "constants",
            "engine.event_bus",
            "engine.state_machine",
            "engine.game",
            "core.grid",
            "core.config_loader",
            "core.economy",
            "core.save_manager",
            "entities.tower_base",
            "entities.enemy_base",
            "entities.projectile_base",
            "entities.towers",
            "entities.enemies",
            "entities.projectiles",
            "entities.factory",
            "systems.combat",
            "systems.wave_controller",
            "systems.tech_tree",
            "ui.widgets",
            "ui.hud",
            "ui.build_panel",
            "ui.tech_panel",
            "ui.renderer",
            "states.menu_state",
            "states.build_state",
            "states.combat_state",
            "states.stage_transition_state",
            "states.game_over_state",
        ]
        for mod in modules:
            __import__(mod)

    def test_config_loading_chain(self):
        """All YAML configs load without errors."""
        from core.config_loader import ConfigLoader

        loader = ConfigLoader("src/data")

        settings = loader.load_settings()
        assert settings.window.title == "GridForge"

        for tid in loader.get_available_tower_ids():
            cfg = loader.load_tower_config(tid)
            assert cfg.tower_id == tid

        techs = loader.load_tech_tree()
        assert len(techs) == 4

        for sid in settings.stages:
            sc = loader.load_stage_config(sid)
            assert sc.stage_id == sid

    def test_entity_factory_chain(self):
        """Factory creates all configured entity types."""
        from core.config_loader import ConfigLoader
        from entities.factory import EntityFactory

        loader = ConfigLoader("src/data")
        factory = EntityFactory(loader)

        for tid in loader.get_available_tower_ids():
            tower = factory.create_tower(tid)
            assert tower.config.tower_id == tid

    def test_simulation_loop(self):
        """Simulate a few frames of the game loop without a display."""
        with (
            patch("pygame.init"),
            patch("pygame.display.set_mode"),
            patch("pygame.display.set_caption"),
            patch("pygame.time.Clock"),
            patch("pygame.display.flip"),
            patch("pygame.event.get", return_value=[]),
        ):
            from engine.game import Game

            game = Game("src/data")
            game._state_machine.transition_to("build_state")

            # Simulate a few frames
            for _ in range(3):
                game._state_machine.update(0.016)
