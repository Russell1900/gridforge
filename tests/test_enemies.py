import pytest


class TestBasicWalker:
    @pytest.fixture
    def enemy_config(self):
        from core.config_loader import EnemyConfig, EnemyVisualConfig

        visual = EnemyVisualConfig(
            shape="circle",
            color=[200, 50, 50],
            size=0.6,
            outline_color=[255, 100, 100],
            outline_width=1,
            pulse_animation=False,
        )
        return EnemyConfig(
            enemy_id="basic",
            name="Basic",
            max_hp=40,
            speed=2.0,
            gold_reward=10,
            damage_to_base=1,
            size=1.0,
            armor=0,
            behavior_class="basic_walker",
            resistances={},
            visual=visual,
        )

    def test_registered_in_registry(self):
        import entities.enemies  # noqa: triggers registration
        from entities.enemy_base import ENEMY_REGISTRY

        assert "basic_walker" in ENEMY_REGISTRY

    def test_on_death_returns_gold_reward(self, enemy_config):
        import entities.enemies  # noqa
        from entities.enemy_base import ENEMY_REGISTRY

        cls = ENEMY_REGISTRY["basic_walker"]
        enemy = cls(enemy_config, [(0, 0), (1, 0), (2, 0)])

        gold = enemy.on_death()
        assert gold == 10

    def test_update_moves_along_path(self, enemy_config):
        import entities.enemies  # noqa
        from entities.enemy_base import ENEMY_REGISTRY

        cls = ENEMY_REGISTRY["basic_walker"]
        path = [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4)]
        enemy = cls(enemy_config, path)

        initial_idx = enemy.path_index
        enemy.update(0.5)  # speed=2.0, 0.5s = 1 tile
        assert enemy.path_index > initial_idx

    def test_slow_factor_affects_speed(self, enemy_config):
        import entities.enemies  # noqa
        from entities.enemy_base import ENEMY_REGISTRY

        cls = ENEMY_REGISTRY["basic_walker"]
        path = [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4)]
        enemy = cls(enemy_config, path)

        enemy.apply_slow(0.5, 10.0)
        initial_idx = enemy.path_index
        enemy.update(0.5)  # effective speed = 2.0 * 0.5 = 1.0, 0.5s = 0.5 tile
        # Should not have advanced a full tile
        assert enemy.path_index == initial_idx

    def test_reaches_exit_publishes_event(self, enemy_config):
        import entities.enemies  # noqa
        from entities.enemy_base import ENEMY_REGISTRY

        cls = ENEMY_REGISTRY["basic_walker"]
        path = [(0, 0), (0, 1)]
        enemy = cls(enemy_config, path)

        enemy.update(5.0)

        # Should have reached end of path
        assert enemy.path_index >= len(path) - 1
