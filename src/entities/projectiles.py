import math
from entities.projectile_base import ProjectileBase, register_projectile


@register_projectile("basic_projectile")
class BasicProjectile(ProjectileBase):
    def update(self, dt):
        target_pos = self.target.pixel_position
        dx = target_pos[0] - self._current_pos[0]
        dy = target_pos[1] - self._current_pos[1]
        dist = math.hypot(dx, dy)

        travel = self.config.speed * dt
        if travel >= dist:
            self._current_pos = list(target_pos)
            return True

        if dist > 0:
            self._current_pos[0] += (dx / dist) * travel
            self._current_pos[1] += (dy / dist) * travel

        return False

    def on_hit(self, enemies):
        # Deal damage to primary target
        self.target.take_damage(self.config.damage)

        # Splash damage
        if self.config.splash_radius > 0:
            hit_pos = self._current_pos
            for enemy in enemies:
                if enemy is self.target:
                    continue
                if not enemy.is_alive:
                    continue
                dx = enemy.pixel_position[0] - hit_pos[0]
                dy = enemy.pixel_position[1] - hit_pos[1]
                if math.hypot(dx, dy) <= self.config.splash_radius:
                    splash_dmg = self.config.damage * self.config.splash_damage_ratio
                    enemy.take_damage(splash_dmg)

        # Apply on-hit effects
        for effect_type, params in self.config.on_hit_effects:
            if effect_type == "slow":
                self.target.apply_slow(params["factor"], params["duration"])
