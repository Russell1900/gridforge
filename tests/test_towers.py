import pytest
from unittest.mock import MagicMock


class TestBasicAttackTower:
    @pytest.fixture
    def tower_config(self):
        from core.config_loader import (
            TowerConfig,
            TowerLevelData,
            TowerVisualConfig,
            ProjectileVisualConfig,
        )

        visual = TowerVisualConfig(
            shape="triangle",
            color=[100, 200, 100],
            size=0.7,
            outline_color=[150, 255, 150],
            outline_width=2,
            projectile=ProjectileVisualConfig(
                shape="circle",
                color=[255, 255, 100],
                size=4,
                speed=300,
            ),
        )
        base_stats = TowerLevelData(
            damage=10,
            attack_speed=1.5,
            range=3.0,
            splash_radius=0,
            splash_damage_ratio=0.0,
            projectile_behavior="basic_projectile",
            projectile_speed=300,
            targeting="first",
        )
        return TowerConfig(
            tower_id="arrow_tower",
            name="Arrow",
            description="",
            base_cost=50,
            sell_ratio=0.7,
            max_hp=100,
            behavior_class="basic_attack",
            base_stats=base_stats,
            upgrades=[],
            visual=visual,
        )

    def test_registered_in_registry(self):
        import entities.towers  # noqa: triggers registration
        from entities.tower_base import TOWER_REGISTRY

        assert "basic_attack" in TOWER_REGISTRY

    def test_find_target_first(self, tower_config):
        import entities.towers  # noqa
        from entities.tower_base import TOWER_REGISTRY

        tower_cls = TOWER_REGISTRY["basic_attack"]
        tower = tower_cls(tower_config, (5, 5))

        enemies = [
            self._make_enemy(path_progress=3, pixel_pos=(6, 6), hp=100),
            self._make_enemy(path_progress=7, pixel_pos=(7, 7), hp=100),
        ]
        grid = self._make_grid()

        target = tower.find_target(enemies, grid)
        assert target is enemies[0]  # FIRST = earliest in path

    def test_find_target_last(self, tower_config):
        import entities.towers  # noqa
        from entities.tower_base import TOWER_REGISTRY

        config = self._config_with_targeting(tower_config, "last")
        tower_cls = TOWER_REGISTRY["basic_attack"]
        tower = tower_cls(config, (5, 5))

        enemies = [
            self._make_enemy(path_progress=3, pixel_pos=(6, 6), hp=100),
            self._make_enemy(path_progress=7, pixel_pos=(7, 7), hp=100),
        ]
        grid = self._make_grid()

        target = tower.find_target(enemies, grid)
        assert target is enemies[1]  # LAST = latest in path

    def test_find_target_strongest(self, tower_config):
        import entities.towers  # noqa
        from entities.tower_base import TOWER_REGISTRY

        config = self._config_with_targeting(tower_config, "strongest")
        tower_cls = TOWER_REGISTRY["basic_attack"]
        tower = tower_cls(config, (5, 5))

        enemies = [
            self._make_enemy(path_progress=3, pixel_pos=(6, 6), hp=30),
            self._make_enemy(path_progress=4, pixel_pos=(7, 7), hp=80),
        ]
        grid = self._make_grid()

        target = tower.find_target(enemies, grid)
        assert target is enemies[1]  # STRONGEST = highest HP

    def test_find_target_closest(self, tower_config):
        import entities.towers  # noqa
        from entities.tower_base import TOWER_REGISTRY

        config = self._config_with_targeting(tower_config, "closest")
        tower_cls = TOWER_REGISTRY["basic_attack"]
        tower = tower_cls(config, (5, 5))

        enemies = [
            self._make_enemy(path_progress=3, pixel_pos=(9, 9), hp=100),
            self._make_enemy(path_progress=4, pixel_pos=(5, 6), hp=100),
        ]
        grid = self._make_grid()

        target = tower.find_target(enemies, grid)
        assert target is enemies[1]  # CLOSEST = nearest

    def test_find_target_out_of_range_returns_none(self, tower_config):
        import entities.towers  # noqa
        from entities.tower_base import TOWER_REGISTRY

        tower_cls = TOWER_REGISTRY["basic_attack"]
        tower = tower_cls(tower_config, (5, 5))

        enemies = [
            self._make_enemy(path_progress=3, pixel_pos=(9, 9), hp=100),
        ]
        grid = self._make_grid()

        target = tower.find_target(enemies, grid)
        # (5,5) to (9,9) grid distance ~5.66 > range 3.0
        assert target is None

    def test_attack_returns_projectile_list(self, tower_config):
        import entities.towers  # noqa
        from entities.tower_base import TOWER_REGISTRY
        from entities.projectile_base import ProjectileBase

        tower_cls = TOWER_REGISTRY["basic_attack"]
        tower = tower_cls(tower_config, (5, 5))

        target = self._make_enemy(path_progress=3, pixel_pos=(6, 6), hp=100)
        projectiles = tower.attack(target)

        assert isinstance(projectiles, list)
        assert len(projectiles) == 1
        assert isinstance(projectiles[0], ProjectileBase)

    # --- helpers ---

    def _make_enemy(self, path_progress, pixel_pos, hp):
        from unittest.mock import MagicMock

        e = MagicMock()
        e.path_progress = path_progress
        e.pixel_position = list(pixel_pos)
        e.grid_position = tuple(pixel_pos)
        e.hp = hp
        e.is_alive = True
        return e

    def _make_grid(self):
        from unittest.mock import MagicMock

        g = MagicMock()
        g.grid_distance = lambda a, b, method="euclidean": (
            ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
        )
        g.grid_distance_sq = lambda a, b: (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
        return g

    def _config_with_targeting(self, base_config, targeting):
        from core.config_loader import TowerConfig, TowerLevelData

        new_stats = TowerLevelData(
            damage=base_config.base_stats.damage,
            attack_speed=base_config.base_stats.attack_speed,
            range=base_config.base_stats.range,
            splash_radius=base_config.base_stats.splash_radius,
            splash_damage_ratio=base_config.base_stats.splash_damage_ratio,
            projectile_behavior=base_config.base_stats.projectile_behavior,
            projectile_speed=base_config.base_stats.projectile_speed,
            targeting=targeting,
        )
        return TowerConfig(
            tower_id=base_config.tower_id,
            name=base_config.name,
            description=base_config.description,
            base_cost=base_config.base_cost,
            sell_ratio=base_config.sell_ratio,
            max_hp=base_config.max_hp,
            behavior_class=base_config.behavior_class,
            base_stats=new_stats,
            upgrades=base_config.upgrades,
            visual=base_config.visual,
        )


class TestFrostTower:
    @pytest.fixture
    def frost_config(self):
        from core.config_loader import (
            TowerConfig,
            TowerLevelData,
            TowerVisualConfig,
            ProjectileVisualConfig,
        )

        visual = TowerVisualConfig(
            shape="diamond",
            color=[100, 150, 255],
            size=0.7,
            outline_color=[150, 200, 255],
            outline_width=2,
            projectile=ProjectileVisualConfig(
                shape="circle",
                color=[150, 200, 255],
                size=5,
                speed=250,
            ),
        )
        base_stats = TowerLevelData(
            damage=5,
            attack_speed=1.0,
            range=2.5,
            splash_radius=0,
            splash_damage_ratio=0.0,
            projectile_behavior="basic_projectile",
            projectile_speed=200,
            targeting="first",
        )
        return TowerConfig(
            tower_id="frost_tower",
            name="Frost",
            description="",
            base_cost=75,
            sell_ratio=0.7,
            max_hp=100,
            behavior_class="frost_effect",
            base_stats=base_stats,
            upgrades=[],
            visual=visual,
        )

    def test_registered_in_registry(self):
        import entities.towers  # noqa: triggers registration
        from entities.tower_base import TOWER_REGISTRY

        assert "frost_effect" in TOWER_REGISTRY

    def test_attack_applies_slow_effect(self, frost_config):
        import entities.towers  # noqa
        from entities.tower_base import TOWER_REGISTRY

        tower_cls = TOWER_REGISTRY["frost_effect"]
        tower = tower_cls(frost_config, (5, 5))

        target = MagicMock()
        target.pixel_position = [100, 100]
        target.hp = 100
        target.is_alive = True

        projectiles = tower.attack(target)
        assert len(projectiles) == 1

        # Check the projectile has slow effect in on_hit_effects
        effects = projectiles[0].config.on_hit_effects
        assert any(e[0] == "slow" for e in effects)
