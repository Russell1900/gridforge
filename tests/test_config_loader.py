import pytest
import yaml


class TestConfigLoader:
    @pytest.fixture
    def settings_path(self, data_dir, sample_settings_yaml):
        p = data_dir / "settings.yaml"
        with open(p, "w") as f:
            yaml.dump(sample_settings_yaml, f)
        return p

    @pytest.fixture
    def tower_path(self, data_dir, sample_tower_yaml):
        d = data_dir / "towers"
        d.mkdir(parents=True, exist_ok=True)
        p = d / "arrow_tower.yaml"
        with open(p, "w") as f:
            yaml.dump(sample_tower_yaml, f)
        return p

    @pytest.fixture
    def enemy_path(self, data_dir, sample_enemy_yaml):
        d = data_dir / "enemies"
        d.mkdir(parents=True, exist_ok=True)
        p = d / "basic.yaml"
        with open(p, "w") as f:
            yaml.dump(sample_enemy_yaml, f)
        return p

    @pytest.fixture
    def stage_path(self, data_dir, sample_stage_yaml):
        d = data_dir / "stages"
        d.mkdir(parents=True, exist_ok=True)
        p = d / "stage_1.yaml"
        with open(p, "w") as f:
            yaml.dump(sample_stage_yaml, f)
        return p

    @pytest.fixture
    def tech_tree_path(self, data_dir, sample_tech_tree_yaml):
        p = data_dir / "tech_tree.yaml"
        with open(p, "w") as f:
            yaml.dump(sample_tech_tree_yaml, f)
        return p

    def test_load_settings(self, data_dir, settings_path):
        from core.config_loader import ConfigLoader

        loader = ConfigLoader(str(data_dir))
        settings = loader.load_settings()

        assert settings.window.design_width == 1024
        assert settings.window.design_height == 768
        assert settings.window.title == "GridForge"
        assert settings.gameplay.starting_lives == 20
        assert settings.gameplay.default_fps == 60
        assert settings.currencies == {"gold": {"initial": 200}}
        assert settings.layout.panel_width == 240
        assert settings.layout.hud_height == 40
        assert settings.stages == ["stage_1"]

    def test_load_tower_config(self, data_dir, tower_path):
        from core.config_loader import ConfigLoader

        loader = ConfigLoader(str(data_dir))
        config = loader.load_tower_config("arrow_tower")

        assert config.tower_id == "arrow_tower"
        assert config.base_cost == 50
        assert config.sell_ratio == 0.7
        assert config.behavior_class == "basic_attack"
        assert config.base_stats.damage == 10
        assert config.base_stats.attack_speed == 1.5
        assert config.base_stats.range == 3.0
        assert config.base_stats.projectile_behavior == "basic_projectile"
        assert config.base_stats.targeting == "first"
        assert len(config.upgrades) == 1
        assert config.upgrades[0].cost == 30
        assert config.upgrades[0].stats.damage == 15
        assert config.visual.shape == "triangle"
        assert config.visual.projectile.shape == "circle"

    def test_load_enemy_config(self, data_dir, enemy_path):
        from core.config_loader import ConfigLoader

        loader = ConfigLoader(str(data_dir))
        config = loader.load_enemy_config("basic")

        assert config.enemy_id == "basic"
        assert config.max_hp == 40
        assert config.speed == 2.0
        assert config.gold_reward == 10
        assert config.behavior_class == "basic_walker"
        assert config.visual.shape == "circle"
        assert config.visual.pulse_animation is False

    def test_load_stage_config(self, data_dir, stage_path):
        from core.config_loader import ConfigLoader

        loader = ConfigLoader(str(data_dir))
        config = loader.load_stage_config("stage_1")

        assert config.stage_id == "stage_1"
        assert config.grid.width == 10
        assert config.grid.entry == [0, 4]
        assert config.grid.exit == [9, 5]
        assert len(config.waves) == 1
        assert config.waves[0].wave == 1
        assert config.waves[0].enemies[0].type == "basic"
        assert config.waves[0].enemies[0].count == 5

    def test_load_tech_tree(self, data_dir, tech_tree_path):
        from core.config_loader import ConfigLoader

        loader = ConfigLoader(str(data_dir))
        techs = loader.load_tech_tree()

        assert len(techs) == 1
        assert techs[0].tech_id == "engineering"
        assert techs[0].max_level == 3
        assert len(techs[0].levels) == 3
        assert techs[0].levels[0].cost == 100

    def test_file_not_found(self, data_dir):
        from core.config_loader import ConfigLoader

        loader = ConfigLoader(str(data_dir))
        with pytest.raises(FileNotFoundError):
            loader.load_tower_config("nonexistent")

    def test_missing_required_field(self, data_dir):
        from core.config_loader import ConfigLoader

        d = data_dir / "towers"
        d.mkdir(parents=True, exist_ok=True)
        bad_path = d / "bad_tower.yaml"
        with open(bad_path, "w") as f:
            yaml.dump({"name": "Bad Tower"}, f)

        loader = ConfigLoader(str(data_dir))
        with pytest.raises(ValueError) as exc:
            loader.load_tower_config("bad_tower")
        assert "bad_tower.yaml" in str(exc.value) or "tower_id" in str(exc.value)

    def test_cache(self, data_dir, settings_path):
        from core.config_loader import ConfigLoader

        loader = ConfigLoader(str(data_dir))
        s1 = loader.load_settings()
        s2 = loader.load_settings()
        assert s1 is s2
