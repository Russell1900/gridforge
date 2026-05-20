from entities.enemy_base import EnemyBase, register_enemy


@register_enemy("basic_walker")
class BasicWalker(EnemyBase):
    def on_death(self):
        return self.config.gold_reward
