from constants import EVENT_ENEMY_KILLED


class CombatSystem:
    def __init__(self, event_bus, grid):
        self._bus = event_bus
        self._grid = grid
        self._towers = []
        self._enemies = []
        self._projectiles = []

    def add_tower(self, tower):
        self._towers.append(tower)

    def add_enemy(self, enemy):
        self._enemies.append(enemy)

    def get_enemies(self):
        return [e for e in self._enemies if e.is_alive]

    def update(self, dt):
        # Tower attack phase
        for tower in self._towers:
            tower.update(dt)
            if tower.can_attack():
                target = tower.find_target(self.get_enemies(), self._grid)
                if target is not None:
                    projectiles = tower.attack(target)
                    self._projectiles.extend(projectiles)
                    tower.reset_cooldown()

        # Projectile update phase
        dead_projectiles = []
        for proj in self._projectiles:
            hit = proj.update(dt)
            if hit:
                proj.on_hit(self.get_enemies())
                if not proj.target.is_alive:
                    gold = proj.target.on_death()
                    self._bus.post(EVENT_ENEMY_KILLED, enemy=proj.target, gold_amount=gold)
                dead_projectiles.append(proj)

        for proj in dead_projectiles:
            if proj in self._projectiles:
                self._projectiles.remove(proj)

        # Remove dead enemies
        self._enemies = [e for e in self._enemies if e.is_alive]
