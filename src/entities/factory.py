from entities.tower_base import TOWER_REGISTRY
from entities.enemy_base import ENEMY_REGISTRY
from entities.projectile_base import PROJECTILE_REGISTRY
import entities.towers  # noqa: ensure tower classes are registered
import entities.enemies  # noqa: ensure enemy classes are registered
import entities.projectiles  # noqa: ensure projectile classes are registered


class EntityFactory:
    def __init__(self, config_loader):
        self.config_loader = config_loader

    def create_tower(self, tower_id, level=1):
        config = self.config_loader.load_tower_config(tower_id)
        behavior = config.behavior_class
        if behavior not in TOWER_REGISTRY:
            raise ValueError(f"Unknown tower behavior: {behavior}")
        cls = TOWER_REGISTRY[behavior]
        return cls(config, position=(0, 0), level=level)

    def create_enemy(self, enemy_id, path=None):
        config = self.config_loader.load_enemy_config(enemy_id)
        behavior = config.behavior_class
        if behavior not in ENEMY_REGISTRY:
            raise ValueError(f"Unknown enemy behavior: {behavior}")
        cls = ENEMY_REGISTRY[behavior]
        if path is None:
            path = []
        return cls(config, path)

    def create_projectile(self, behavior, start_pos, target, config):
        if behavior not in PROJECTILE_REGISTRY:
            raise ValueError(f"Unknown projectile behavior: {behavior}")
        cls = PROJECTILE_REGISTRY[behavior]
        return cls(start_pos, target, config)
