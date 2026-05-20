import pytest
from unittest.mock import MagicMock


class TestCombatSystem:
    @pytest.fixture
    def bus(self):
        from engine.event_bus import EventBus

        return EventBus()

    @pytest.fixture
    def mock_grid(self):
        g = MagicMock()
        g.grid_distance = lambda a, b: ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
        return g

    @pytest.fixture
    def mock_tower(self):
        from unittest.mock import MagicMock

        t = MagicMock()
        t.position = (5, 5)
        t.attack_cooldown = 0.0
        t.can_attack.return_value = True
        t.level_data = MagicMock()
        t.level_data.projectile_behavior = "basic_projectile"
        t.level_data.damage = 10
        t.config = MagicMock()
        t.config.visual = MagicMock()
        t.config.visual.projectile = MagicMock()
        t.config.visual.projectile.shape = "circle"
        t.config.visual.projectile.color = [255, 255, 255]
        t.config.visual.projectile.size = 4
        t.config.visual.projectile.speed = 300
        t.reset_cooldown = MagicMock()
        t.find_target = MagicMock()
        t.attack = MagicMock()
        t.update = MagicMock()
        return t

    @pytest.fixture
    def mock_enemy(self):
        e = MagicMock()
        e.is_alive = True
        e.hp = 40
        e.pixel_position = [100, 100]
        e.grid_position = (5, 6)
        e.path_progress = 3
        e.take_damage = MagicMock()
        e.apply_slow = MagicMock()
        e.config = MagicMock()
        e.config.gold_reward = 10
        e.on_death = MagicMock(return_value=10)
        return e

    def test_towers_attack_when_ready(self, bus, mock_grid, mock_tower, mock_enemy):
        from systems.combat import CombatSystem
        import entities.projectiles  # noqa

        mock_tower.find_target.return_value = mock_enemy
        projectile_mock = MagicMock()
        projectile_mock.update = MagicMock(return_value=False)
        mock_tower.attack.return_value = [projectile_mock]

        cs = CombatSystem(bus, mock_grid)
        cs.add_tower(mock_tower)
        cs.add_enemy(mock_enemy)

        cs.update(0.016)

        mock_tower.update.assert_called()
        mock_tower.find_target.assert_called()
        mock_tower.attack.assert_called()
        mock_tower.reset_cooldown.assert_called()

    def test_tower_skips_when_on_cooldown(self, bus, mock_grid, mock_tower, mock_enemy):
        from systems.combat import CombatSystem

        mock_tower.can_attack.return_value = False

        cs = CombatSystem(bus, mock_grid)
        cs.add_tower(mock_tower)

        cs.update(0.016)

        mock_tower.find_target.assert_not_called()
        mock_tower.attack.assert_not_called()

    def test_projectile_hit_deals_damage(self, bus, mock_grid, mock_tower, mock_enemy):
        from systems.combat import CombatSystem
        import entities.projectiles  # noqa

        mock_tower.find_target.return_value = mock_enemy
        projectile_mock = MagicMock()
        projectile_mock.update = MagicMock(return_value=True)
        projectile_mock.on_hit = MagicMock()
        projectile_mock.target = mock_enemy
        mock_tower.attack.return_value = [projectile_mock]

        cs = CombatSystem(bus, mock_grid)
        cs.add_tower(mock_tower)
        cs.add_enemy(mock_enemy)
        cs.update(0.016)

        projectile_mock.on_hit.assert_called()

    def test_enemy_death_publishes_event(self, bus, mock_grid, mock_tower, mock_enemy):
        from systems.combat import CombatSystem
        import entities.projectiles  # noqa
        from constants import EVENT_ENEMY_KILLED

        received = []

        def handler(**kwargs):
            received.append(kwargs)

        bus.subscribe(EVENT_ENEMY_KILLED, handler)

        mock_tower.find_target.return_value = mock_enemy

        def on_hit_side_effect(enemies):
            mock_enemy.is_alive = False

        projectile_mock = MagicMock()
        projectile_mock.update = MagicMock(return_value=True)
        projectile_mock.on_hit = MagicMock(side_effect=on_hit_side_effect)
        projectile_mock.target = mock_enemy
        mock_tower.attack.return_value = [projectile_mock]

        cs = CombatSystem(bus, mock_grid)
        cs.add_tower(mock_tower)
        cs.add_enemy(mock_enemy)
        cs.update(0.016)

        assert len(received) == 1
        assert received[0]["gold_amount"] == 10

    def test_remove_dead_enemies(self, bus, mock_grid, mock_tower, mock_enemy):
        from systems.combat import CombatSystem

        mock_enemy.is_alive = False

        cs = CombatSystem(bus, mock_grid)
        cs.add_enemy(mock_enemy)
        cs.update(0.016)

        assert len(cs.get_enemies()) == 0

    def test_remove_projectile_after_hit(self, bus, mock_grid, mock_tower, mock_enemy):
        from systems.combat import CombatSystem
        import entities.projectiles  # noqa

        mock_tower.find_target.return_value = mock_enemy
        projectile_mock = MagicMock()
        projectile_mock.update = MagicMock(return_value=True)
        projectile_mock.on_hit = MagicMock()
        projectile_mock.target = mock_enemy
        mock_tower.attack.return_value = [projectile_mock]

        cs = CombatSystem(bus, mock_grid)
        cs.add_tower(mock_tower)
        cs.add_enemy(mock_enemy)
        cs.update(0.016)

        assert len(cs._projectiles) == 0
