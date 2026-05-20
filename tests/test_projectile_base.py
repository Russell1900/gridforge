import pytest


class TestProjectileDataclasses:
    def test_projectile_config_construction(self):
        from entities.projectile_base import ProjectileConfig
        from core.config_loader import ProjectileVisualConfig

        visual = ProjectileVisualConfig(
            shape="circle",
            color=[255, 100, 50],
            size=5,
            speed=300,
        )
        config = ProjectileConfig(
            speed=300,
            damage=25,
            splash_radius=0,
            splash_damage_ratio=0.0,
            visual=visual,
            on_hit_effects=[],
        )
        assert config.damage == 25
        assert config.speed == 300
        assert config.splash_radius == 0
        assert config.visual.shape == "circle"


class TestProjectileRegistry:
    def test_register_projectile_decorator(self):
        from entities.projectile_base import (
            PROJECTILE_REGISTRY,
            register_projectile,
            ProjectileBase,
        )

        @register_projectile("test_proj")
        class TestProj(ProjectileBase):
            pass

        assert "test_proj" in PROJECTILE_REGISTRY
        assert PROJECTILE_REGISTRY["test_proj"] is TestProj


class TestProjectileBase:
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
    def proj_cls(self):
        from entities.projectile_base import ProjectileBase

        class SimpleProj(ProjectileBase):
            pass

        return SimpleProj

    def test_instance_has_correct_config(self, proj_config, proj_cls):
        proj = proj_cls((100, 200), "dummy_target", proj_config)
        assert proj.config is proj_config

    def test_current_pos_initialized_to_start_pos(self, proj_config, proj_cls):
        proj = proj_cls((100, 200), "dummy_target", proj_config)
        assert proj._current_pos == [100, 200]

    def test_on_launch_called_during_init(self, proj_config, proj_cls):
        from entities.projectile_base import ProjectileBase

        launched = []

        class LaunchProj(ProjectileBase):
            def on_launch(self):
                launched.append(True)

        LaunchProj((0, 0), "target", proj_config)
        assert len(launched) == 1

    def test_update_returns_false_by_default(self, proj_config, proj_cls):
        proj = proj_cls((0, 0), "target", proj_config)
        result = proj.update(0.1)
        assert result is False
