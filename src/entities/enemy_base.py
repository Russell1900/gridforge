from abc import ABC, abstractmethod

ENEMY_REGISTRY = {}


def register_enemy(name):
    def decorator(cls):
        ENEMY_REGISTRY[name] = cls
        return cls

    return decorator


class EnemyBase(ABC):
    def __init__(self, config, path):
        self.config = config
        self.hp = config.max_hp
        self.path = list(path)
        self.path_index = 0
        self._path_progress = 0.0
        self.pixel_position = list(self._grid_to_pixel(path[0]))
        self.slow_factor = 1.0
        self.slow_timer = 0.0
        self.active_effects = []

    @property
    def path_progress(self):
        return self.path_index

    @property
    def grid_position(self):
        if self.path_index >= len(self.path):
            return self.path[-1]
        return self.path[self.path_index]

    @property
    def is_alive(self):
        return self.hp > 0

    def take_damage(self, amount):
        self.hp -= amount

    def apply_slow(self, factor, duration):
        self.slow_factor = factor
        self.slow_timer = duration

    def update(self, dt):
        if self.slow_timer > 0:
            self.slow_timer -= dt
            if self.slow_timer <= 0:
                self.slow_factor = 1.0

        if self.path_index >= len(self.path) - 1:
            return

        effective_speed = self.config.speed * self.slow_factor
        self._path_progress += effective_speed * dt

        while self._path_progress >= 1.0 and self.path_index < len(self.path) - 1:
            self._path_progress -= 1.0
            self.path_index += 1

        if self.path_index >= len(self.path) - 1:
            self.path_index = len(self.path) - 1
            self._path_progress = 0.0
            self.pixel_position = list(self._grid_to_pixel(self.path[-1]))
        else:
            start = self._grid_to_pixel(self.path[self.path_index])
            end = self._grid_to_pixel(self.path[self.path_index + 1])
            t = min(self._path_progress, 1.0)
            self.pixel_position = [
                start[0] + (end[0] - start[0]) * t,
                start[1] + (end[1] - start[1]) * t,
            ]

    def _grid_to_pixel(self, pos):
        return (pos[0], pos[1])

    @abstractmethod
    def on_death(self):
        pass
