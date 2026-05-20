import pytest
import yaml


@pytest.fixture
def data_dir(tmp_path):
    """Create a temporary data directory with subdirectories."""
    d = tmp_path / "data"
    for sub in ("towers", "enemies", "stages"):
        (d / sub).mkdir(parents=True)
    return d


@pytest.fixture
def sample_settings_yaml():
    return {
        "window": {
            "design_width": 1024,
            "design_height": 768,
            "title": "GridForge",
            "resizable": True,
        },
        "gameplay": {"starting_lives": 20, "default_fps": 60},
        "currencies": {"gold": {"initial": 200}},
        "layout": {"panel_width": 240, "hud_height": 40},
        "stages": ["stage_1"],
    }


@pytest.fixture
def sample_tower_yaml():
    return {
        "tower_id": "arrow_tower",
        "name": "Arrow Tower",
        "description": "Fast single-target damage",
        "base_cost": 50,
        "sell_ratio": 0.7,
        "max_hp": 100,
        "behavior_class": "basic_attack",
        "base_stats": {
            "damage": 10,
            "attack_speed": 1.5,
            "range": 3.0,
            "splash_radius": 0,
            "splash_damage_ratio": 0.0,
            "projectile_behavior": "basic_projectile",
            "projectile_speed": 300,
            "targeting": "first",
        },
        "upgrades": [
            {
                "cost": 30,
                "stats": {
                    "damage": 15,
                    "attack_speed": 1.5,
                    "range": 3.0,
                    "splash_radius": 0,
                    "splash_damage_ratio": 0.0,
                    "projectile_behavior": "basic_projectile",
                    "projectile_speed": 300,
                    "targeting": "first",
                },
            }
        ],
        "visual": {
            "shape": "triangle",
            "color": [100, 200, 100],
            "size": 0.7,
            "outline_color": [150, 255, 150],
            "outline_width": 2,
            "projectile": {"shape": "circle", "color": [255, 255, 100], "size": 4, "speed": 300},
        },
    }


@pytest.fixture
def sample_enemy_yaml():
    return {
        "enemy_id": "basic",
        "name": "Basic",
        "max_hp": 40,
        "speed": 2.0,
        "gold_reward": 10,
        "damage_to_base": 1,
        "size": 1.0,
        "armor": 0,
        "behavior_class": "basic_walker",
        "resistances": {},
        "visual": {
            "shape": "circle",
            "color": [200, 50, 50],
            "size": 0.6,
            "outline_color": [255, 100, 100],
            "outline_width": 1,
            "pulse_animation": False,
        },
    }


@pytest.fixture
def sample_stage_yaml():
    return {
        "stage_id": "stage_1",
        "name": "Stage 1",
        "grid": {"width": 10, "height": 10, "entry": [0, 4], "exit": [9, 5]},
        "available_towers": ["arrow_tower", "cannon_tower", "frost_tower"],
        "waves": [
            {
                "wave": 1,
                "enemies": [{"type": "basic", "count": 5, "spawn_interval": 1.0, "start_delay": 0}],
            }
        ],
    }


@pytest.fixture
def sample_tech_tree_yaml():
    return {
        "techs": [
            {
                "tech_id": "engineering",
                "name": "Engineering",
                "description": "Tower damage multiplier",
                "max_level": 3,
                "levels": [
                    {"cost": 100, "effect": {"type": "tower_damage_multiplier", "value": 1.10}},
                    {"cost": 150, "effect": {"type": "tower_damage_multiplier", "value": 1.20}},
                    {"cost": 200, "effect": {"type": "tower_damage_multiplier", "value": 1.30}},
                ],
            }
        ]
    }


@pytest.fixture
def write_yaml(data_dir):
    """Helper to write a YAML file in the temp data directory."""

    def _write(relative_path, content):
        full_path = data_dir / relative_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        with open(full_path, "w") as f:
            yaml.dump(content, f)
        return full_path

    return _write


@pytest.fixture
def mock_event_bus():
    """Return a mock EventBus-like object for isolated unit tests."""
    from unittest.mock import MagicMock

    bus = MagicMock()
    bus._handlers = {}
    return bus
