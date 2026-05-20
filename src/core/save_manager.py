from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
import json


@dataclass
class GameSnapshot:
    version: str
    grid_state: list[list[int]]
    towers: list[dict]
    currencies: dict[str, int]
    lives: int
    current_stage: int
    current_wave: int
    tech_levels: dict[str, int]
    phase: str
    active_enemies: list[dict] = field(default_factory=list)


class SaveManager:
    def __init__(self, save_dir, expected_version="1.0"):
        self._save_dir = Path(save_dir)
        self._expected_version = expected_version
        self._save_dir.mkdir(parents=True, exist_ok=True)

    def save(self, slot_name, snapshot):
        data = {
            "version": snapshot.version,
            "grid_state": snapshot.grid_state,
            "towers": snapshot.towers,
            "currencies": snapshot.currencies,
            "lives": snapshot.lives,
            "current_stage": snapshot.current_stage,
            "current_wave": snapshot.current_wave,
            "tech_levels": snapshot.tech_levels,
            "phase": snapshot.phase,
            "active_enemies": snapshot.active_enemies,
        }
        filepath = self._save_dir / f"{slot_name}.json"
        with open(filepath, "w") as f:
            json.dump(data, f, indent=2)

    def load(self, slot_name):
        filepath = self._save_dir / f"{slot_name}.json"
        if not filepath.exists():
            return None

        try:
            with open(filepath) as f:
                data = json.load(f)
        except (json.JSONDecodeError, OSError):
            return None

        version = data.get("version", "0.0")
        if version != self._expected_version:
            raise ValueError(
                f"Save version mismatch: expected {self._expected_version}, got {version}"
            )

        return GameSnapshot(
            version=version,
            grid_state=data.get("grid_state", []),
            towers=data.get("towers", []),
            currencies=data.get("currencies", {}),
            lives=data.get("lives", 0),
            current_stage=data.get("current_stage", 1),
            current_wave=data.get("current_wave", 1),
            tech_levels=data.get("tech_levels", {}),
            phase=data.get("phase", "build"),
            active_enemies=data.get("active_enemies", []),
        )

    def list_saves(self):
        saves = []
        if self._save_dir.exists():
            for f in self._save_dir.glob("*.json"):
                saves.append(f.stem)
        return saves
