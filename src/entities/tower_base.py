from abc import ABC, abstractmethod

TOWER_REGISTRY = {}


def register_tower(name):
    def decorator(cls):
        TOWER_REGISTRY[name] = cls
        return cls

    return decorator


class TowerBase(ABC):
    def __init__(self, config, position, level=1):
        self.config = config
        self.position = tuple(position)
        self.level = level
        self.hp = config.max_hp
        self.attack_cooldown = 0.0

    @property
    def level_data(self):
        if self.level == 1:
            return self.config.base_stats
        return self.config.upgrades[self.level - 2].stats

    @property
    def max_level(self):
        return 1 + len(self.config.upgrades)

    @property
    def sell_value(self):
        invested = self.config.base_cost
        for i in range(self.level - 1):
            invested += self.config.upgrades[i].cost
        return int(invested * self.config.sell_ratio)

    @property
    def upgrade_cost(self):
        if self.level >= self.max_level:
            return None
        return self.config.upgrades[self.level - 1].cost

    def can_attack(self):
        return self.attack_cooldown <= 0

    def reset_cooldown(self):
        self.attack_cooldown = 1.0 / self.level_data.attack_speed

    def update(self, dt):
        if self.attack_cooldown > 0:
            self.attack_cooldown -= dt

    @abstractmethod
    def find_target(self, enemies, grid):
        pass

    @abstractmethod
    def attack(self, target):
        pass
