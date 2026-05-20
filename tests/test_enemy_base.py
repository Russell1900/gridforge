import pytest


class TestEnemyDataclasses:
    def test_enemy_config_with_resistances(self):
        from core.config_loader import EnemyConfig, EnemyVisualConfig

        visual = EnemyVisualConfig(
            shape="circle",
            color=[200, 50, 50],
            size=0.6,
            outline_color=[255, 100, 100],
            outline_width=1,
            pulse_animation=False,
        )
        config = EnemyConfig(
            enemy_id="boss",
            name="Boss",
            max_hp=500,
            speed=1.5,
            gold_reward=100,
            damage_to_base=10,
            size=1.0,
            armor=0,
            behavior_class="basic_walker",
            resistances={"slow": True},
            visual=visual,
        )
        assert config.enemy_id == "boss"
        assert config.resistances == {"slow": True}
        assert config.max_hp == 500


class TestEnemyRegistry:
    def test_register_enemy_decorator(self):
        from entities.enemy_base import ENEMY_REGISTRY, register_enemy, EnemyBase

        @register_enemy("test_enemy")
        class TestEnemy(EnemyBase):
            def on_death(self):
                return 10

        assert "test_enemy" in ENEMY_REGISTRY
        assert ENEMY_REGISTRY["test_enemy"] is TestEnemy


class TestEnemyBase:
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

    @pytest.fixture
    def enemy_cls(self):
        from entities.enemy_base import EnemyBase

        class SimpleEnemy(EnemyBase):
            def on_death(self):
                return self.config.gold_reward

        return SimpleEnemy

    def test_path_progress_returns_path_index(self, enemy_config, enemy_cls):
        path = [(0, 4), (1, 4), (2, 4), (3, 4)]
        enemy = enemy_cls(enemy_config, path)

        assert enemy.path_progress == 0
        enemy.update(1.0)  # speed=2.0, so should advance ~2 tiles in 1s
        assert enemy.path_progress > 0

    def test_grid_position_returns_current_node(self, enemy_config, enemy_cls):
        path = [(0, 4), (1, 4), (2, 4)]
        enemy = enemy_cls(enemy_config, path)

        assert enemy.grid_position == (0, 4)

    def test_is_alive_above_zero_hp(self, enemy_config, enemy_cls):
        enemy = enemy_cls(enemy_config, [(0, 4), (9, 5)])

        assert enemy.is_alive is True

    def test_is_alive_false_when_hp_depleted(self, enemy_config, enemy_cls):
        enemy = enemy_cls(enemy_config, [(0, 4), (9, 5)])
        enemy.take_damage(50)

        assert enemy.is_alive is False

    def test_take_damage_reduces_hp(self, enemy_config, enemy_cls):
        enemy = enemy_cls(enemy_config, [(0, 4), (9, 5)])
        enemy.take_damage(15)

        assert enemy.hp == 25

    def test_apply_slow_reduces_effective_speed(self, enemy_config, enemy_cls):
        enemy = enemy_cls(enemy_config, [(0, 0), (0, 1), (0, 2), (0, 3)])

        assert enemy.slow_factor == 1.0
        enemy.apply_slow(0.5, 3.0)
        assert enemy.slow_factor == 0.5
        assert enemy.slow_timer == 3.0

    def test_slow_expires_after_duration(self, enemy_config, enemy_cls):
        path = [(0, 0), (0, 1), (0, 2), (0, 3)]
        enemy = enemy_cls(enemy_config, path)

        enemy.apply_slow(0.5, 1.0)
        enemy.update(1.5)
        assert enemy.slow_factor == 1.0

    def test_update_moves_along_path(self, enemy_config, enemy_cls):
        path = [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4)]
        enemy = enemy_cls(enemy_config, path)

        initial_pos = enemy.pixel_position
        enemy.update(0.5)  # speed=2.0 tiles/sec, 0.5s = 1 tile
        assert enemy.pixel_position != initial_pos

    def test_reaches_end_of_path(self, enemy_config, enemy_cls):
        path = [(0, 0), (0, 1)]
        enemy = enemy_cls(enemy_config, path)
        enemy.update(2.0)
        assert enemy.path_index >= len(path) - 1
