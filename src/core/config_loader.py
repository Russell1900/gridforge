from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import yaml

# ── Settings dataclasses ──────────────────────────────────────────────


@dataclass
class GameWindowSettings:
    design_width: int
    design_height: int
    title: str
    resizable: bool


@dataclass
class GameplaySettings:
    starting_lives: int
    default_fps: int


@dataclass
class LayoutSettings:
    panel_width: int
    hud_height: int


@dataclass
class GameSettings:
    window: GameWindowSettings
    gameplay: GameplaySettings
    currencies: dict
    layout: LayoutSettings
    stages: list[str]


# ── Tower dataclasses ──────────────────────────────────────────────────


@dataclass
class ProjectileVisualConfig:
    shape: str
    color: list[int]
    size: int
    speed: int


@dataclass
class TowerVisualConfig:
    shape: str
    color: list[int]
    size: float
    outline_color: list[int]
    outline_width: int
    projectile: ProjectileVisualConfig


@dataclass
class TowerLevelData:
    damage: float
    attack_speed: float
    range: float
    splash_radius: float
    splash_damage_ratio: float
    projectile_behavior: str
    projectile_speed: float
    targeting: str


@dataclass
class TowerUpgrade:
    cost: int
    stats: TowerLevelData


@dataclass
class TowerConfig:
    tower_id: str
    name: str
    description: str
    base_cost: int
    sell_ratio: float
    max_hp: int
    behavior_class: str
    base_stats: TowerLevelData
    upgrades: list[TowerUpgrade]
    visual: TowerVisualConfig


# ── Enemy dataclasses ─────────────────────────────────────────────────


@dataclass
class EnemyVisualConfig:
    shape: str
    color: list[int]
    size: float
    outline_color: list[int]
    outline_width: int
    pulse_animation: bool


@dataclass
class EnemyConfig:
    enemy_id: str
    name: str
    max_hp: float
    speed: float
    gold_reward: int
    damage_to_base: int
    size: float
    armor: float
    behavior_class: str
    resistances: dict
    visual: EnemyVisualConfig


# ── Stage dataclasses ─────────────────────────────────────────────────


@dataclass
class GridConfig:
    width: int
    height: int
    entry: list[int]
    exit: list[int]


@dataclass
class EnemySpawnGroup:
    type: str
    count: int
    spawn_interval: float
    start_delay: float = 0.0


@dataclass
class WaveConfig:
    wave: int
    enemies: list[EnemySpawnGroup]


@dataclass
class StageConfig:
    stage_id: str
    name: str
    grid: GridConfig
    available_towers: list[str]
    waves: list[WaveConfig]


# ── Tech Tree dataclasses ─────────────────────────────────────────────


@dataclass
class EffectConfig:
    type: str
    value: float


@dataclass
class TechLevel:
    cost: int
    effect: EffectConfig


@dataclass
class TechNode:
    tech_id: str
    name: str
    description: str
    max_level: int
    levels: list[TechLevel]


# ── ConfigLoader ──────────────────────────────────────────────────────


class ConfigLoader:
    def __init__(self, data_dir):
        self._data_dir = Path(data_dir)
        self._cache = {}

    def get_available_tower_ids(self):
        towers_dir = self._data_dir / "towers"
        if not towers_dir.exists():
            return []
        return sorted([f.stem for f in towers_dir.glob("*.yaml")])

    def _read_yaml(self, relative_path):
        full_path = self._data_dir / relative_path
        if not full_path.exists():
            raise FileNotFoundError(f"Config file not found: {full_path}")
        with open(full_path) as f:
            return yaml.safe_load(f)

    def _require(self, data, key, file_name):
        if key not in data:
            raise ValueError(f"Missing required field '{key}' in {file_name}")
        return data[key]

    def load_settings(self):
        if "settings" in self._cache:
            return self._cache["settings"]

        raw = self._read_yaml("settings.yaml")
        file_name = "settings.yaml"

        raw_win = self._require(raw, "window", file_name)
        window = GameWindowSettings(
            design_width=self._require(raw_win, "design_width", file_name),
            design_height=self._require(raw_win, "design_height", file_name),
            title=self._require(raw_win, "title", file_name),
            resizable=raw_win.get("resizable", True),
        )

        raw_game = self._require(raw, "gameplay", file_name)
        gameplay = GameplaySettings(
            starting_lives=self._require(raw_game, "starting_lives", file_name),
            default_fps=raw_game.get("default_fps", 60),
        )

        currencies = self._require(raw, "currencies", file_name)

        raw_layout = self._require(raw, "layout", file_name)
        layout = LayoutSettings(
            panel_width=self._require(raw_layout, "panel_width", file_name),
            hud_height=self._require(raw_layout, "hud_height", file_name),
        )

        stages = self._require(raw, "stages", file_name)

        settings = GameSettings(
            window=window, gameplay=gameplay, currencies=currencies, layout=layout, stages=stages
        )
        self._cache["settings"] = settings
        return settings

    def load_tower_config(self, tower_id):
        cache_key = f"tower_{tower_id}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        raw = self._read_yaml(f"towers/{tower_id}.yaml")
        file_name = f"towers/{tower_id}.yaml"

        base_raw = self._require(raw, "base_stats", file_name)
        base_stats = self._parse_level_data(base_raw, file_name)

        upgrades = []
        for i, up_raw in enumerate(raw.get("upgrades", [])):
            stats = self._parse_level_data(self._require(up_raw, "stats", file_name), file_name)
            upgrades.append(
                TowerUpgrade(cost=self._require(up_raw, "cost", file_name), stats=stats)
            )

        raw_vis = self._require(raw, "visual", file_name)
        raw_proj = self._require(raw_vis, "projectile", file_name)
        visual = TowerVisualConfig(
            shape=self._require(raw_vis, "shape", file_name),
            color=self._require(raw_vis, "color", file_name),
            size=raw_vis.get("size", 0.7),
            outline_color=raw_vis.get("outline_color", [255, 255, 255]),
            outline_width=raw_vis.get("outline_width", 1),
            projectile=ProjectileVisualConfig(
                shape=self._require(raw_proj, "shape", file_name),
                color=self._require(raw_proj, "color", file_name),
                size=raw_proj.get("size", 4),
                speed=raw_proj.get("speed", 250),
            ),
        )

        config = TowerConfig(
            tower_id=self._require(raw, "tower_id", file_name),
            name=self._require(raw, "name", file_name),
            description=raw.get("description", ""),
            base_cost=self._require(raw, "base_cost", file_name),
            sell_ratio=raw.get("sell_ratio", 0.7),
            max_hp=raw.get("max_hp", 100),
            behavior_class=self._require(raw, "behavior_class", file_name),
            base_stats=base_stats,
            upgrades=upgrades,
            visual=visual,
        )
        self._cache[cache_key] = config
        return config

    def _parse_level_data(self, data, file_name):
        return TowerLevelData(
            damage=self._require(data, "damage", file_name),
            attack_speed=self._require(data, "attack_speed", file_name),
            range=self._require(data, "range", file_name),
            splash_radius=data.get("splash_radius", 0),
            splash_damage_ratio=data.get("splash_damage_ratio", 0.0),
            projectile_behavior=data.get("projectile_behavior", "basic_projectile"),
            projectile_speed=data.get("projectile_speed", 300),
            targeting=data.get("targeting", "first"),
        )

    def load_enemy_config(self, enemy_id):
        cache_key = f"enemy_{enemy_id}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        raw = self._read_yaml(f"enemies/{enemy_id}.yaml")
        file_name = f"enemies/{enemy_id}.yaml"

        raw_vis = self._require(raw, "visual", file_name)
        visual = EnemyVisualConfig(
            shape=self._require(raw_vis, "shape", file_name),
            color=self._require(raw_vis, "color", file_name),
            size=raw_vis.get("size", 0.6),
            outline_color=raw_vis.get("outline_color", [255, 100, 100]),
            outline_width=raw_vis.get("outline_width", 1),
            pulse_animation=raw_vis.get("pulse_animation", False),
        )

        config = EnemyConfig(
            enemy_id=self._require(raw, "enemy_id", file_name),
            name=self._require(raw, "name", file_name),
            max_hp=self._require(raw, "max_hp", file_name),
            speed=self._require(raw, "speed", file_name),
            gold_reward=self._require(raw, "gold_reward", file_name),
            damage_to_base=self._require(raw, "damage_to_base", file_name),
            size=raw.get("size", 1.0),
            armor=raw.get("armor", 0),
            behavior_class=self._require(raw, "behavior_class", file_name),
            resistances=raw.get("resistances", {}),
            visual=visual,
        )
        self._cache[cache_key] = config
        return config

    def load_stage_config(self, stage_id):
        cache_key = f"stage_{stage_id}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        raw = self._read_yaml(f"stages/{stage_id}.yaml")
        file_name = f"stages/{stage_id}.yaml"

        raw_grid = self._require(raw, "grid", file_name)
        grid = GridConfig(
            width=self._require(raw_grid, "width", file_name),
            height=self._require(raw_grid, "height", file_name),
            entry=raw_grid.get("entry", [0, 4]),
            exit=raw_grid.get("exit", [9, 5]),
        )

        waves = []
        for w_raw in raw.get("waves", []):
            groups = []
            for g_raw in w_raw.get("enemies", []):
                groups.append(
                    EnemySpawnGroup(
                        type=self._require(g_raw, "type", file_name),
                        count=self._require(g_raw, "count", file_name),
                        spawn_interval=g_raw.get("spawn_interval", 1.0),
                        start_delay=g_raw.get("start_delay", 0.0),
                    )
                )
            waves.append(WaveConfig(wave=w_raw.get("wave", len(waves) + 1), enemies=groups))

        config = StageConfig(
            stage_id=self._require(raw, "stage_id", file_name),
            name=self._require(raw, "name", file_name),
            grid=grid,
            available_towers=raw.get("available_towers", []),
            waves=waves,
        )
        self._cache[cache_key] = config
        return config

    def load_tech_tree(self):
        if "tech_tree" in self._cache:
            return self._cache["tech_tree"]

        raw = self._read_yaml("tech_tree.yaml")
        file_name = "tech_tree.yaml"

        techs = []
        for t_raw in raw.get("techs", []):
            levels = []
            for l_raw in t_raw.get("levels", []):
                raw_effect = self._require(l_raw, "effect", file_name)
                effect = EffectConfig(
                    type=self._require(raw_effect, "type", file_name),
                    value=self._require(raw_effect, "value", file_name),
                )
                levels.append(
                    TechLevel(cost=self._require(l_raw, "cost", file_name), effect=effect)
                )

            techs.append(
                TechNode(
                    tech_id=self._require(t_raw, "tech_id", file_name),
                    name=self._require(t_raw, "name", file_name),
                    description=t_raw.get("description", ""),
                    max_level=self._require(t_raw, "max_level", file_name),
                    levels=levels,
                )
            )

        self._cache["tech_tree"] = techs
        return techs
