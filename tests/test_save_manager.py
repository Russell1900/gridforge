import pytest
import json
from dataclasses import dataclass


@dataclass
class FakeGridState:
    cells: list

    def to_list(self):
        return self.cells

    @staticmethod
    def from_list(data):
        return FakeGridState(cells=data)


class TestSaveManager:
    @pytest.fixture
    def save_dir(self, tmp_path):
        return tmp_path / "saves"

    @pytest.fixture
    def snapshot(self):
        from core.save_manager import GameSnapshot

        return GameSnapshot(
            version="1.0",
            grid_state=[[0] * 10 for _ in range(10)],
            towers=[{"tower_id": "arrow_tower", "position": [3, 3], "level": 2}],
            currencies={"gold": 150},
            lives=15,
            current_stage=1,
            current_wave=3,
            tech_levels={"engineering": 2},
            phase="build",
            active_enemies=[],
        )

    def test_save_and_load_roundtrip(self, save_dir, snapshot):
        from core.save_manager import SaveManager

        sm = SaveManager(str(save_dir))
        sm.save("test_save", snapshot)
        loaded = sm.load("test_save")

        assert loaded is not None
        assert loaded.version == snapshot.version
        assert loaded.currencies == snapshot.currencies
        assert loaded.lives == snapshot.lives
        assert loaded.current_stage == snapshot.current_stage
        assert loaded.current_wave == snapshot.current_wave
        assert loaded.towers == snapshot.towers
        assert loaded.tech_levels == snapshot.tech_levels
        assert loaded.phase == snapshot.phase

    def test_load_nonexistent_returns_none(self, save_dir):
        from core.save_manager import SaveManager

        sm = SaveManager(str(save_dir))
        assert sm.load("nonexistent") is None

    def test_list_saves(self, save_dir, snapshot):
        from core.save_manager import SaveManager

        sm = SaveManager(str(save_dir))
        sm.save("slot_1", snapshot)
        sm.save("slot_2", snapshot)

        saves = sm.list_saves()
        assert "slot_1" in saves
        assert "slot_2" in saves

    def test_version_mismatch_raises(self, save_dir, snapshot):
        from core.save_manager import SaveManager

        sm = SaveManager(str(save_dir), expected_version="2.0")
        sm.save("test_save", snapshot)

        with pytest.raises(ValueError, match="version"):
            sm.load("test_save")

    def test_corrupt_json_does_not_crash(self, save_dir):
        from core.save_manager import SaveManager

        save_path = save_dir / "corrupt.json"
        save_dir.mkdir(parents=True, exist_ok=True)
        save_path.write_text("not valid json {{{")

        sm = SaveManager(str(save_dir))
        result = sm.load("corrupt")
        assert result is None

    def test_currencies_serialization(self, save_dir, snapshot):
        from core.save_manager import SaveManager

        sm = SaveManager(str(save_dir))
        sm.save("test_save", snapshot)

        # Read raw file to check currencies field
        raw = json.loads((save_dir / "test_save.json").read_text())
        assert "currencies" in raw
        assert raw["currencies"]["gold"] == 150
