import pytest
from unittest.mock import MagicMock, patch
import pygame


class TestRenderer:
    @pytest.fixture
    def mock_screen(self):
        surf = MagicMock(spec=pygame.Surface)
        surf.get_width.return_value = 1024
        surf.get_height.return_value = 768
        return surf

    @pytest.fixture
    def mock_grid(self):
        g = MagicMock()
        g.width = 10
        g.height = 10
        g.entry = (0, 4)
        g.exit_pos = (9, 5)
        g.get_cell = MagicMock(return_value=0)
        g.find_blocking_towers = MagicMock(return_value=[])
        return g

    @pytest.fixture
    def renderer(self, mock_grid):
        from ui.renderer import Renderer

        return Renderer(mock_grid, grid_rect=(0, 40, 784, 728), cell_size=64)

    def test_draw_grid(self, renderer, mock_screen):
        with patch("pygame.draw.rect") as mock_rect:
            renderer.draw_grid(mock_screen)
            assert mock_rect.called  # grid cells drawn

    def test_draw_tower_by_config(self, renderer, mock_screen):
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
        cfg = TowerConfig(
            tower_id="arrow",
            name="A",
            description="",
            base_cost=50,
            sell_ratio=0.7,
            max_hp=100,
            behavior_class="basic_attack",
            base_stats=TowerLevelData(
                damage=10,
                attack_speed=1.5,
                range=3.0,
                splash_radius=0,
                splash_damage_ratio=0.0,
                projectile_behavior="basic_projectile",
                projectile_speed=300,
                targeting="first",
            ),
            upgrades=[],
            visual=visual,
        )

        mock_tower = MagicMock()
        mock_tower.config = cfg
        mock_tower.position = (3, 3)
        mock_tower.level = 1

        with patch("pygame.draw.polygon"), patch("pygame.draw.circle"):
            renderer.draw_tower(mock_screen, mock_tower)
            # Should not crash

    def test_draw_enemy_with_health_bar(self, renderer, mock_screen):
        from core.config_loader import EnemyConfig, EnemyVisualConfig

        visual = EnemyVisualConfig(
            shape="circle",
            color=[200, 50, 50],
            size=0.6,
            outline_color=[255, 100, 100],
            outline_width=1,
            pulse_animation=False,
        )
        cfg = EnemyConfig(
            enemy_id="basic",
            name="B",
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

        mock_enemy = MagicMock()
        mock_enemy.config = cfg
        mock_enemy.hp = 20
        mock_enemy.pixel_position = [300, 300]
        mock_enemy.slow_factor = 1.0

        with patch("pygame.draw.circle"), patch("pygame.draw.rect"), patch("pygame.draw.polygon"):
            renderer.draw_enemy(mock_screen, mock_enemy)
            # Should not crash

    def test_draw_enemy_slowed_indicator(self, renderer, mock_screen):
        from core.config_loader import EnemyConfig, EnemyVisualConfig

        visual = EnemyVisualConfig(
            shape="circle",
            color=[200, 50, 50],
            size=0.6,
            outline_color=[255, 100, 100],
            outline_width=1,
            pulse_animation=False,
        )
        cfg = EnemyConfig(
            enemy_id="basic",
            name="B",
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

        mock_enemy = MagicMock()
        mock_enemy.config = cfg
        mock_enemy.hp = 30
        mock_enemy.pixel_position = [300, 300]
        mock_enemy.slow_factor = 0.5

        with patch("pygame.draw.circle"), patch("pygame.draw.rect"):
            renderer.draw_enemy(mock_screen, mock_enemy)
            # Slow indicator should be rendered without crash

    def test_draw_projectile(self, renderer, mock_screen):
        from core.config_loader import ProjectileVisualConfig
        from entities.projectile_base import ProjectileConfig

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

        mock_proj = MagicMock()
        mock_proj.config = config
        mock_proj._current_pos = [400, 300]

        with patch("pygame.draw.circle"):
            renderer.draw_projectile(mock_screen, mock_proj)

    def test_draw_blocking_towers_highlight(self, renderer, mock_screen):
        mock_grid = renderer._grid
        mock_grid.find_blocking_towers.return_value = [(1, 4), (2, 4)]

        with patch("pygame.draw.rect"):
            renderer.draw_grid(mock_screen)
            # Blocking towers should cause highlight rects
