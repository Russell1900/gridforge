from entities.tower_base import TowerBase, register_tower
from entities.projectile_base import ProjectileConfig, PROJECTILE_REGISTRY
import entities.projectiles  # noqa: ensure BasicProjectile is registered


@register_tower("basic_attack")
class BasicAttackTower(TowerBase):
    def find_target(self, enemies, grid):
        alive = [e for e in enemies if e.is_alive]
        if not alive:
            return None

        r_sq = self.level_data.range**2
        in_range = []
        for e in alive:
            if grid.grid_distance_sq(self.position, e.grid_position) <= r_sq:
                in_range.append(e)

        if not in_range:
            return None

        targeting = self.level_data.targeting
        if targeting == "first":
            return min(in_range, key=lambda e: e.path_progress)
        elif targeting == "last":
            return max(in_range, key=lambda e: e.path_progress)
        elif targeting == "strongest":
            return max(in_range, key=lambda e: e.hp)
        elif targeting == "closest":
            return min(
                in_range, key=lambda e: grid.grid_distance_sq(self.position, e.grid_position)
            )

    def attack(self, target):
        ld = self.level_data
        vis_proj = self.config.visual.projectile

        config = ProjectileConfig(
            speed=ld.projectile_speed,
            damage=ld.damage,
            splash_radius=ld.splash_radius,
            splash_damage_ratio=ld.splash_damage_ratio,
            visual=vis_proj,
            on_hit_effects=list(self._get_on_hit_effects()),
        )

        behavior = ld.projectile_behavior
        proj_cls = PROJECTILE_REGISTRY[behavior]
        start_pos = self._tower_pixel_pos()
        return [proj_cls(start_pos, target, config)]

    def _get_on_hit_effects(self):
        return []

    def _tower_pixel_pos(self):
        return list(self.position)


@register_tower("frost_effect")
class FrostTower(BasicAttackTower):
    def _get_on_hit_effects(self):
        return [("slow", {"factor": 0.5, "duration": 2.0})]
