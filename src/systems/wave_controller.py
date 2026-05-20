class WaveController:
    def __init__(self, stage_config, entity_factory, event_bus):
        self._stage_config = stage_config
        self._factory = entity_factory
        self._bus = event_bus
        self.current_wave = None
        self._group_timers = []
        self._group_counts = []
        self._group_delays = []
        self._spawn_queue_empty = True

    def start_wave(self, wave_num):
        if wave_num < 1 or wave_num > len(self._stage_config.waves):
            raise ValueError(f"Invalid wave number: {wave_num}")
        self.current_wave = wave_num
        wave = self._stage_config.waves[wave_num - 1]
        self._group_timers = []
        self._group_counts = []
        self._group_delays = []
        self._spawn_queue_empty = False

        for group in wave.enemies:
            self._group_timers.append(0.0)
            self._group_counts.append(0)
            self._group_delays.append(group.start_delay)

    def update(self, dt):
        if self._spawn_queue_empty:
            return []

        spawned = []
        wave = self._stage_config.waves[self.current_wave - 1]

        for i, group in enumerate(wave.enemies):
            if self._group_counts[i] >= group.count:
                continue

            self._group_delays[i] -= dt

            if self._group_delays[i] > 0:
                continue

            self._group_timers[i] -= dt
            if self._group_timers[i] <= 0:
                enemy = self._factory.create_enemy(group.type)
                spawned.append(enemy)
                self._group_counts[i] += 1
                self._group_timers[i] = group.spawn_interval

        all_done = True
        for i, group in enumerate(wave.enemies):
            if self._group_counts[i] < group.count:
                all_done = False
                break

        if all_done:
            self._spawn_queue_empty = True

        return spawned

    def is_wave_spawning_complete(self):
        return self._spawn_queue_empty

    def is_stage_complete(self):
        return (
            self.current_wave is not None
            and self.current_wave == len(self._stage_config.waves)
            and self._spawn_queue_empty
        )
