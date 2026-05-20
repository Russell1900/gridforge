class TestTargetingMode:
    def test_values_are_unique(self):
        from constants import TargetingMode

        values = [e.value for e in TargetingMode]
        assert len(values) == len(set(values))

    def test_contains_all_modes(self):
        from constants import TargetingMode

        names = {e.name for e in TargetingMode}
        assert "FIRST" in names
        assert "LAST" in names
        assert "STRONGEST" in names
        assert "CLOSEST" in names


class TestGridCellState:
    def test_empty_and_blocked_are_different(self):
        from constants import EMPTY, BLOCKED

        assert EMPTY != BLOCKED
        assert isinstance(EMPTY, int)
        assert isinstance(BLOCKED, int)


class TestEventTypes:
    def test_all_event_types_defined(self):
        from constants import (
            EVENT_ENEMY_KILLED,
            EVENT_ENEMY_REACHED_EXIT,
            EVENT_TOWER_PLACED,
            EVENT_TOWER_SOLD,
            EVENT_TOWER_DESTROYED,
            EVENT_WAVE_STARTED,
            EVENT_WAVE_COMPLETED,
            EVENT_STAGE_COMPLETED,
            EVENT_LIFE_LOST,
            EVENT_GAME_OVER,
        )

        events = {
            EVENT_ENEMY_KILLED,
            EVENT_ENEMY_REACHED_EXIT,
            EVENT_TOWER_PLACED,
            EVENT_TOWER_SOLD,
            EVENT_TOWER_DESTROYED,
            EVENT_WAVE_STARTED,
            EVENT_WAVE_COMPLETED,
            EVENT_STAGE_COMPLETED,
            EVENT_LIFE_LOST,
            EVENT_GAME_OVER,
        }
        assert len(events) == 10

    def test_event_types_are_strings(self):
        from constants import (
            EVENT_ENEMY_KILLED,
            EVENT_TOWER_PLACED,
            EVENT_WAVE_STARTED,
        )

        assert isinstance(EVENT_ENEMY_KILLED, str)
        assert isinstance(EVENT_TOWER_PLACED, str)
        assert isinstance(EVENT_WAVE_STARTED, str)
