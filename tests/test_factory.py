import pytest


class TestEntityFactory:
    @pytest.fixture
    def factory(self, data_dir, sample_tower_yaml, sample_enemy_yaml):
        import yaml
        from core.config_loader import ConfigLoader
        from entities.factory import EntityFactory

        # Write configs
        d = data_dir / "towers"
        d.mkdir(parents=True, exist_ok=True)
        with open(d / "arrow_tower.yaml", "w") as f:
            yaml.dump(sample_tower_yaml, f)

        d = data_dir / "enemies"
        d.mkdir(parents=True, exist_ok=True)
        with open(d / "basic.yaml", "w") as f:
            yaml.dump(sample_enemy_yaml, f)

        loader = ConfigLoader(str(data_dir))
        return EntityFactory(loader)

    def test_create_tower_returns_correct_type(self, factory):
        # Need to import towers to register them
        import entities.towers  # noqa

        tower = factory.create_tower("arrow_tower")
        assert tower.config.tower_id == "arrow_tower"
        assert tower.level == 1

    def test_create_tower_with_level(self, factory):
        import entities.towers  # noqa

        tower = factory.create_tower("arrow_tower", level=2)
        assert tower.level == 2

    def test_create_enemy_returns_correct_type(self, factory):
        import entities.enemies  # noqa

        path = [(0, 4), (1, 4), (2, 4)]
        enemy = factory.create_enemy("basic", path)
        assert enemy.config.enemy_id == "basic"

    def test_create_projectile_returns_correct_type(self, factory):
        import entities.projectiles  # noqa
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

        class FakeTarget:
            pixel_position = [100, 100]

        proj = factory.create_projectile("basic_projectile", (50, 50), FakeTarget(), config)
        from entities.projectile_base import ProjectileBase

        assert isinstance(proj, ProjectileBase)
        assert proj.config is config

    def test_nonexistent_tower_behavior_raises(self, factory, data_dir):
        import yaml

        # Create a valid YAML with a bad behavior_class
        bad_yaml = {
            "tower_id": "bad_tower",
            "name": "Bad",
            "base_cost": 10,
            "sell_ratio": 0.5,
            "max_hp": 50,
            "behavior_class": "unknown_behavior",
            "base_stats": {
                "damage": 5,
                "attack_speed": 1.0,
                "range": 1.0,
                "splash_radius": 0,
                "splash_damage_ratio": 0.0,
                "projectile_behavior": "basic_projectile",
                "projectile_speed": 200,
                "targeting": "first",
            },
            "upgrades": [],
            "visual": {
                "shape": "circle",
                "color": [100, 100, 100],
                "size": 0.5,
                "outline_color": [200, 200, 200],
                "outline_width": 1,
                "projectile": {
                    "shape": "circle",
                    "color": [255, 255, 255],
                    "size": 3,
                    "speed": 200,
                },
            },
        }
        d = data_dir / "towers"
        d.mkdir(parents=True, exist_ok=True)
        with open(d / "bad_tower.yaml", "w") as f:
            yaml.dump(bad_yaml, f)

        with pytest.raises(ValueError):
            factory.create_tower("bad_tower")

    def test_nonexistent_enemy_behavior_raises(self, factory, data_dir):
        import yaml

        bad_yaml = {
            "enemy_id": "bad_enemy",
            "name": "Bad",
            "max_hp": 10,
            "speed": 1.0,
            "gold_reward": 5,
            "damage_to_base": 1,
            "size": 1.0,
            "armor": 0,
            "behavior_class": "unknown_behavior",
            "resistances": {},
            "visual": {
                "shape": "circle",
                "color": [100, 100, 100],
                "size": 0.5,
                "outline_color": [200, 200, 200],
                "outline_width": 1,
                "pulse_animation": False,
            },
        }
        d = data_dir / "enemies"
        d.mkdir(parents=True, exist_ok=True)
        with open(d / "bad_enemy.yaml", "w") as f:
            yaml.dump(bad_yaml, f)

        with pytest.raises(ValueError):
            factory.create_enemy("bad_enemy")

    def test_nonexistent_projectile_behavior_raises(self, factory):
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

        with pytest.raises(ValueError):
            factory.create_projectile("nonexistent_proj", (0, 0), None, config)
