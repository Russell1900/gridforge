import pytest
import math


class TestBasicProjectile:
    @pytest.fixture
    def proj_config(self):
        from entities.projectile_base import ProjectileConfig
        from core.config_loader import ProjectileVisualConfig

        visual = ProjectileVisualConfig(
            shape="circle",
            color=[255, 100, 50],
            size=5,
            speed=300,
        )
        return ProjectileConfig(
            speed=300,
            damage=25,
            splash_radius=0,
            splash_damage_ratio=0.0,
            visual=visual,
            on_hit_effects=[],
        )

    @pytest.fixture
    def enemy(self):
        from unittest.mock import MagicMock

        e = MagicMock()
        e.pixel_position = [300, 300]
        e.hp = 100
        e.is_alive = True
        return e

    def test_registered_in_registry(self):
        import entities.projectiles  # noqa: triggers registration
        from entities.projectile_base import PROJECTILE_REGISTRY

        assert "basic_projectile" in PROJECTILE_REGISTRY

    def test_update_moves_toward_target(self, proj_config, enemy):
        from entities.projectiles import BasicProjectile

        proj = BasicProjectile((100, 100), enemy, proj_config)
        initial_dist = math.hypot(
            enemy.pixel_position[0] - proj._current_pos[0],
            enemy.pixel_position[1] - proj._current_pos[1],
        )
        proj.update(0.1)
        new_dist = math.hypot(
            enemy.pixel_position[0] - proj._current_pos[0],
            enemy.pixel_position[1] - proj._current_pos[1],
        )
        assert new_dist < initial_dist

    def test_update_returns_true_when_close_to_target(self, proj_config, enemy):
        from entities.projectiles import BasicProjectile

        proj = BasicProjectile((295, 298), enemy, proj_config)
        result = proj.update(0.1)
        assert result is True

    def test_on_hit_deals_damage(self, proj_config, enemy):
        from entities.projectiles import BasicProjectile

        proj = BasicProjectile((100, 100), enemy, proj_config)
        proj.on_hit([enemy])

        enemy.take_damage.assert_called_with(25)

    def test_on_hit_splash_damage(self, enemy):
        from entities.projectile_base import ProjectileConfig
        from core.config_loader import ProjectileVisualConfig
        from entities.projectiles import BasicProjectile
        from unittest.mock import MagicMock

        visual = ProjectileVisualConfig(
            shape="circle",
            color=[255, 100, 50],
            size=5,
            speed=300,
        )
        config = ProjectileConfig(
            speed=300,
            damage=30,
            splash_radius=100,
            splash_damage_ratio=0.5,
            visual=visual,
            on_hit_effects=[],
        )

        other_enemy = MagicMock()
        other_enemy.pixel_position = [150, 150]
        other_enemy.hp = 60
        other_enemy.is_alive = True

        enemy.pixel_position = [100, 100]

        proj = BasicProjectile((90, 90), enemy, config)
        proj.on_hit([enemy, other_enemy])

        # Primary target takes full damage
        enemy.take_damage.assert_called_with(30)
        # Splash target takes 30 * 0.5 = 15
        other_enemy.take_damage.assert_called_with(15)

    def test_on_hit_applies_effects(self, enemy):
        from entities.projectile_base import ProjectileConfig
        from core.config_loader import ProjectileVisualConfig
        from entities.projectiles import BasicProjectile

        visual = ProjectileVisualConfig(
            shape="circle",
            color=[100, 150, 255],
            size=5,
            speed=300,
        )
        config = ProjectileConfig(
            speed=300,
            damage=10,
            splash_radius=0,
            splash_damage_ratio=0.0,
            visual=visual,
            on_hit_effects=[("slow", {"factor": 0.5, "duration": 2.0})],
        )

        proj = BasicProjectile((0, 0), enemy, config)
        proj.on_hit([enemy])

        enemy.apply_slow.assert_called_with(0.5, 2.0)
