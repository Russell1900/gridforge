import pytest


class TestTowerDataclasses:
    def test_tower_level_data_has_projectile_behavior(self):
        from core.config_loader import TowerLevelData

        data = TowerLevelData(
            damage=10,
            attack_speed=1.5,
            range=3.0,
            splash_radius=0,
            splash_damage_ratio=0.0,
            projectile_behavior="basic_projectile",
            projectile_speed=300,
            targeting="first",
        )
        assert data.projectile_behavior == "basic_projectile"
        assert data.projectile_speed == 300

    def test_tower_config_construction(self):
        from core.config_loader import (
            TowerConfig,
            TowerLevelData,
            TowerUpgrade,
            TowerVisualConfig,
            ProjectileVisualConfig,
        )

        visual = TowerVisualConfig(
            shape="square",
            color=[200, 60, 60],
            size=0.85,
            outline_color=[255, 180, 180],
            outline_width=2,
            projectile=ProjectileVisualConfig(
                shape="circle",
                color=[255, 120, 80],
                size=6,
                speed=250,
            ),
        )
        base_stats = TowerLevelData(
            damage=30,
            attack_speed=0.5,
            range=2.0,
            splash_radius=1.0,
            splash_damage_ratio=0.5,
            projectile_behavior="basic_projectile",
            projectile_speed=200,
            targeting="first",
        )
        upgrade = TowerUpgrade(
            cost=50,
            stats=TowerLevelData(
                damage=45,
                attack_speed=0.5,
                range=2.0,
                splash_radius=1.0,
                splash_damage_ratio=0.5,
                projectile_behavior="basic_projectile",
                projectile_speed=220,
                targeting="first",
            ),
        )
        config = TowerConfig(
            tower_id="cannon",
            name="Cannon",
            description="",
            base_cost=100,
            sell_ratio=0.7,
            max_hp=150,
            behavior_class="basic_attack",
            base_stats=base_stats,
            upgrades=[upgrade],
            visual=visual,
        )
        assert config.tower_id == "cannon"
        assert len(config.upgrades) == 1
        assert config.visual.projectile.shape == "circle"


class TestTowerRegistry:
    def test_register_tower_decorator(self):
        from entities.tower_base import TOWER_REGISTRY, register_tower, TowerBase

        @register_tower("test_tower")
        class TestTower(TowerBase):
            def find_target(self, enemies, grid):
                return None

            def attack(self, target):
                return []

        assert "test_tower" in TOWER_REGISTRY
        assert TOWER_REGISTRY["test_tower"] is TestTower


class TestTowerBase:
    @pytest.fixture
    def tower_config(self):
        from core.config_loader import (
            TowerConfig,
            TowerLevelData,
            TowerUpgrade,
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
        upgrades = [
            TowerUpgrade(
                cost=30,
                stats=TowerLevelData(
                    damage=15,
                    attack_speed=1.5,
                    range=3.0,
                    splash_radius=0,
                    splash_damage_ratio=0.0,
                    projectile_behavior="basic_projectile",
                    projectile_speed=300,
                    targeting="first",
                ),
            ),
            TowerUpgrade(
                cost=60,
                stats=TowerLevelData(
                    damage=22,
                    attack_speed=1.8,
                    range=3.5,
                    splash_radius=0,
                    splash_damage_ratio=0.0,
                    projectile_behavior="basic_projectile",
                    projectile_speed=350,
                    targeting="first",
                ),
            ),
        ]
        return TowerConfig(
            tower_id="arrow_tower",
            name="Arrow",
            description="",
            base_cost=50,
            sell_ratio=0.7,
            max_hp=100,
            behavior_class="basic_attack",
            base_stats=base_stats,
            upgrades=upgrades,
            visual=visual,
        )

    @pytest.fixture
    def tower_cls(self):
        from entities.tower_base import TowerBase

        class SimpleTower(TowerBase):
            def find_target(self, enemies, grid):
                return None

            def attack(self, target):
                return []

        return SimpleTower

    def test_level_data_lv1_returns_base_stats(self, tower_config, tower_cls):
        tower = tower_cls(tower_config, position=(0, 0), level=1)

        data = tower.level_data
        assert data.damage == 10
        assert data.attack_speed == 1.5
        assert data.range == 3.0

    def test_level_data_lv2_returns_upgrade_stats(self, tower_config, tower_cls):
        tower = tower_cls(tower_config, position=(0, 0), level=2)

        data = tower.level_data
        assert data.damage == 15  # From upgrades[0].stats

    def test_level_data_lv3_returns_upgrade_stats(self, tower_config, tower_cls):
        tower = tower_cls(tower_config, position=(0, 0), level=3)

        data = tower.level_data
        assert data.damage == 22  # From upgrades[1].stats

    def test_max_level(self, tower_config, tower_cls):
        tower = tower_cls(tower_config, position=(0, 0), level=1)
        assert tower.max_level == 3  # 1 base + 2 upgrades

    def test_sell_value(self, tower_config, tower_cls):
        # base_cost=50, sold at lv1: 50 * 0.7 = 35
        tower = tower_cls(tower_config, position=(0, 0), level=1)
        assert tower.sell_value == 35

        # lv2: (50 + 30) * 0.7 = 56
        tower2 = tower_cls(tower_config, position=(0, 0), level=2)
        assert tower2.sell_value == 56

    def test_upgrade_cost(self, tower_config, tower_cls):
        tower = tower_cls(tower_config, position=(0, 0), level=1)
        assert tower.upgrade_cost == 30

        tower2 = tower_cls(tower_config, position=(0, 0), level=2)
        assert tower2.upgrade_cost == 60

    def test_upgrade_cost_none_at_max_level(self, tower_config, tower_cls):
        tower = tower_cls(tower_config, position=(0, 0), level=3)
        assert tower.upgrade_cost is None

    def test_can_attack_initially_true(self, tower_config, tower_cls):
        tower = tower_cls(tower_config, position=(0, 0), level=1)
        assert tower.can_attack() is True

    def test_cannot_attack_after_reset(self, tower_config, tower_cls):
        tower = tower_cls(tower_config, position=(0, 0), level=1)
        tower.reset_cooldown()
        assert tower.can_attack() is False

    def test_cooldown_decreases_with_update(self, tower_config, tower_cls):
        tower = tower_cls(tower_config, position=(0, 0), level=1)
        tower.reset_cooldown()
        assert tower.can_attack() is False

        # attack_speed = 1.5, so cooldown = 1/1.5 ≈ 0.667s
        # update by half that
        tower.update(0.3)
        assert tower.can_attack() is False

        tower.update(0.5)
        assert tower.can_attack() is True

    def test_hp_tracks_config(self, tower_config, tower_cls):
        tower = tower_cls(tower_config, position=(0, 0), level=1)
        assert tower.hp == 100
