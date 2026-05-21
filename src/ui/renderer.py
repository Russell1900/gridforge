import math
import pygame


class Renderer:
    def __init__(self, grid, grid_rect, cell_size, get_ticks=None):
        self._grid = grid
        self.grid_rect = grid_rect
        self.cell_size = cell_size
        self._get_ticks = get_ticks if get_ticks is not None else pygame.time.get_ticks

    def _grid_to_pixel(self, col, row):
        return (
            self.grid_rect[0] + col * self.cell_size + self.cell_size // 2,
            self.grid_rect[1] + row * self.cell_size + self.cell_size // 2,
        )

    def draw_grid(self, screen):
        gx, gy, gw, gh = self.grid_rect
        cs = self.cell_size

        # Draw cells
        for col in range(self._grid.width):
            for row in range(self._grid.height):
                x = gx + col * cs
                y = gy + row * cs
                cell = self._grid.get_cell(col, row)
                color = (60, 60, 60) if cell == 0 else (80, 40, 40)
                pygame.draw.rect(screen, color, (x, y, cs, cs), 0)
                pygame.draw.rect(screen, (40, 40, 40), (x, y, cs, cs), 1)

        # Highlight blocking towers
        for pos in self._grid.find_blocking_towers():
            x = gx + pos[0] * cs
            y = gy + pos[1] * cs
            pygame.draw.rect(screen, (255, 60, 60), (x, y, cs, cs), 3)

        # Entry marker
        entry_px, entry_py = self._grid_to_pixel(*self._grid.entry)
        pygame.draw.rect(screen, (60, 200, 60), (entry_px - cs // 2, entry_py - cs // 2, cs, cs), 0)
        pygame.draw.rect(screen, (60, 200, 60), (entry_px - cs // 2, entry_py - cs // 2, cs, cs), 2)

        # Exit marker
        exit_px, exit_py = self._grid_to_pixel(*self._grid.exit_pos)
        pygame.draw.rect(screen, (200, 60, 60), (exit_px - cs // 2, exit_py - cs // 2, cs, cs), 0)
        pygame.draw.rect(screen, (200, 60, 60), (exit_px - cs // 2, exit_py - cs // 2, cs, cs), 2)

    def draw_tower(self, screen, tower):
        px, py = self._grid_to_pixel(*tower.position)
        vis = tower.config.visual
        half = int(self.cell_size * vis.size / 2)

        self._draw_shape(
            screen, vis.shape, (px, py), half, vis.color, vis.outline_color, vis.outline_width
        )

        # Level stars
        if tower.level > 1:
            star_y = py - half - 6
            for i in range(tower.level - 1):
                sx = px - (tower.level - 2) * 6 + i * 12
                pygame.draw.circle(screen, (255, 220, 50), (sx, star_y), 3)

    def draw_enemy(self, screen, enemy):
        px, py = enemy.pixel_position
        px = int(px)
        py = int(py)
        vis = enemy.config.visual
        half = int(self.cell_size * vis.size / 2)

        if vis.pulse_animation:
            pulse = 1.0 + 0.1 * math.sin(self._get_ticks() * 0.005)
            half = int(half * pulse)

        if enemy.slow_factor < 1.0:
            pygame.draw.circle(screen, (100, 150, 255), (px, py), half + 4, 2)

        self._draw_shape(
            screen, vis.shape, (px, py), half, vis.color, vis.outline_color, vis.outline_width
        )

        if enemy.hp < enemy.config.max_hp:
            bar_width = half * 2
            bar_height = 4
            bar_x = px - bar_width // 2
            bar_y = py - half - 8
            ratio = max(0, enemy.hp / enemy.config.max_hp)
            pygame.draw.rect(screen, (60, 60, 60), (bar_x, bar_y, bar_width, bar_height))
            fill_color = (
                (60, 200, 60) if ratio > 0.5 else (220, 180, 30) if ratio > 0.25 else (220, 60, 60)
            )
            pygame.draw.rect(screen, fill_color, (bar_x, bar_y, int(bar_width * ratio), bar_height))

    def draw_projectile(self, screen, projectile):
        px, py = projectile._current_pos
        px = int(px)
        py = int(py)
        vis = projectile.config.visual
        r = vis.size

        self._draw_shape(
            screen,
            vis.shape,
            (px, py),
            r,
            vis.color,
            vis.outline_color if hasattr(vis, "outline_color") else vis.color,
            1,
        )

    def _draw_shape(self, screen, shape, center, half, color, outline_color, outline_width):
        cx, cy = center
        if shape == "circle":
            if outline_width > 0:
                pygame.draw.circle(screen, outline_color, (cx, cy), half + outline_width)
            pygame.draw.circle(screen, color, (cx, cy), half)
        elif shape == "square":
            r = pygame.Rect(cx - half, cy - half, half * 2, half * 2)
            if outline_width > 0:
                pygame.draw.rect(
                    screen, outline_color, r.inflate(outline_width * 2, outline_width * 2)
                )
            pygame.draw.rect(screen, color, r)
        elif shape == "triangle":
            pts = [
                (cx, cy - half),
                (cx - half, cy + half),
                (cx + half, cy + half),
            ]
            if outline_width > 0:
                pygame.draw.polygon(screen, outline_color, pts, outline_width)
            pygame.draw.polygon(screen, color, pts)
        elif shape == "diamond":
            pts = [
                (cx, cy - half),
                (cx + half, cy),
                (cx, cy + half),
                (cx - half, cy),
            ]
            if outline_width > 0:
                pygame.draw.polygon(screen, outline_color, pts, outline_width)
            pygame.draw.polygon(screen, color, pts)
        elif shape == "hexagon":
            pts = []
            for i in range(6):
                angle = math.pi / 6 + i * math.pi / 3
                pts.append((cx + half * math.cos(angle), cy + half * math.sin(angle)))
            if outline_width > 0:
                pygame.draw.polygon(screen, outline_color, pts, outline_width)
            pygame.draw.polygon(screen, color, pts)
