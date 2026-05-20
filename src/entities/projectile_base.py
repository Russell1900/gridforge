from dataclasses import dataclass, field


@dataclass
class ProjectileConfig:
    speed: float
    damage: float
    splash_radius: float
    splash_damage_ratio: float
    visual: object
    on_hit_effects: list = field(default_factory=list)


PROJECTILE_REGISTRY = {}


def register_projectile(name):
    def decorator(cls):
        PROJECTILE_REGISTRY[name] = cls
        return cls

    return decorator


class ProjectileBase:
    HIT_THRESHOLD = 5.0

    def __init__(self, start_pos, target, config):
        self.start_pos = list(start_pos)
        self.target = target
        self.config = config
        self._current_pos = list(start_pos)
        self.on_launch()

    def update(self, dt):
        return False

    def on_hit(self, enemies):
        pass

    def on_launch(self):
        pass
