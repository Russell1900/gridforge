EFFECT_HANDLERS = {}


def register_effect(effect_type):
    def decorator(func):
        EFFECT_HANDLERS[effect_type] = func
        return func

    return decorator


class TechTree:
    def __init__(self, tech_nodes):
        self._nodes = {t.tech_id: t for t in tech_nodes}
        self._levels = {t.tech_id: 0 for t in tech_nodes}

    def get_level(self, tech_id):
        return self._levels.get(tech_id, 0)

    def can_upgrade(self, tech_id, economy):
        node = self._nodes.get(tech_id)
        if node is None:
            return False
        current = self._levels[tech_id]
        if current >= node.max_level:
            return False
        cost = node.levels[current].cost
        return economy.get("gold") >= cost

    def upgrade(self, tech_id, economy):
        if not self.can_upgrade(tech_id, economy):
            return False
        node = self._nodes[tech_id]
        current = self._levels[tech_id]
        cost = node.levels[current].cost
        if not economy.spend("gold", cost):
            return False
        self._levels[tech_id] += 1
        return True

    def get_effect_value(self, tech_id):
        node = self._nodes.get(tech_id)
        if node is None:
            return self._default_effect_value(None)
        level = self._levels[tech_id]
        if level == 0:
            return self._default_effect_value(node.levels[0].effect.type if node.levels else None)
        return node.levels[level - 1].effect.value

    def _default_effect_value(self, effect_type):
        if effect_type in ("tower_damage_multiplier", "tower_attack_speed_multiplier"):
            return 1.0
        if effect_type == "tower_range_bonus":
            return 0.0
        if effect_type == "starting_gold_bonus":
            return 0
        return 0
