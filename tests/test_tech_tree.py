import pytest
from unittest.mock import MagicMock


class TestTechTree:
    @pytest.fixture
    def tech_nodes(self):
        from core.config_loader import TechNode, TechLevel, EffectConfig

        return [
            TechNode(
                tech_id="engineering",
                name="Engineering",
                description="",
                max_level=3,
                levels=[
                    TechLevel(
                        cost=100, effect=EffectConfig(type="tower_damage_multiplier", value=1.10)
                    ),
                    TechLevel(
                        cost=150, effect=EffectConfig(type="tower_damage_multiplier", value=1.20)
                    ),
                    TechLevel(
                        cost=200, effect=EffectConfig(type="tower_damage_multiplier", value=1.30)
                    ),
                ],
            ),
            TechNode(
                tech_id="thrift",
                name="Thrift",
                description="",
                max_level=2,
                levels=[
                    TechLevel(cost=100, effect=EffectConfig(type="starting_gold_bonus", value=50)),
                    TechLevel(cost=200, effect=EffectConfig(type="starting_gold_bonus", value=100)),
                ],
            ),
        ]

    @pytest.fixture
    def mock_economy(self):
        e = MagicMock()
        e.get = MagicMock(return_value=500)
        e.spend = MagicMock(return_value=True)
        e.add = MagicMock()
        return e

    def test_load_techs(self, tech_nodes):
        from systems.tech_tree import TechTree

        tt = TechTree(tech_nodes)
        assert tt.get_level("engineering") == 0
        assert tt.get_level("thrift") == 0

    def test_can_upgrade_when_affordable_and_not_maxed(self, tech_nodes, mock_economy):
        from systems.tech_tree import TechTree

        tt = TechTree(tech_nodes)
        assert tt.can_upgrade("engineering", mock_economy) is True

    def test_cannot_upgrade_when_maxed(self, tech_nodes, mock_economy):
        from systems.tech_tree import TechTree

        tt = TechTree(tech_nodes)
        tt._levels["engineering"] = 3  # max_level=3
        assert tt.can_upgrade("engineering", mock_economy) is False

    def test_cannot_upgrade_when_not_affordable(self, tech_nodes, mock_economy):
        from systems.tech_tree import TechTree

        mock_economy.get.return_value = 50
        tt = TechTree(tech_nodes)
        assert tt.can_upgrade("engineering", mock_economy) is False

    def test_upgrade_levels_up(self, tech_nodes, mock_economy):
        from systems.tech_tree import TechTree

        tt = TechTree(tech_nodes)
        result = tt.upgrade("engineering", mock_economy)

        assert result is True
        assert tt.get_level("engineering") == 1
        mock_economy.spend.assert_called_with("gold", 100)

    def test_upgrade_fails_when_maxed(self, tech_nodes, mock_economy):
        from systems.tech_tree import TechTree

        tt = TechTree(tech_nodes)
        tt._levels["engineering"] = 3
        result = tt.upgrade("engineering", mock_economy)

        assert result is False

    def test_register_effect_handler(self):
        from systems.tech_tree import EFFECT_HANDLERS, register_effect

        calls = []

        @register_effect("test_effect")
        def handler(target, value):
            calls.append((target, value))

        assert "test_effect" in EFFECT_HANDLERS
        EFFECT_HANDLERS["test_effect"]("obj", 42)
        assert calls == [("obj", 42)]

    def test_tower_damage_multiplier_effect(self, tech_nodes, mock_economy):
        from systems.tech_tree import TechTree

        tt = TechTree(tech_nodes)
        tt.upgrade("engineering", mock_economy)

        multiplier = tt.get_effect_value("engineering")
        assert multiplier == 1.10

    def test_thrift_bonus_effect(self, tech_nodes, mock_economy):
        from systems.tech_tree import TechTree

        tt = TechTree(tech_nodes)
        tt.upgrade("thrift", mock_economy)

        bonus = tt.get_effect_value("thrift")
        assert bonus == 50

    def test_get_effect_value_unleveled_returns_default(self, tech_nodes):
        from systems.tech_tree import TechTree

        tt = TechTree(tech_nodes)
        assert tt.get_effect_value("engineering") == 1.0  # default multiplier
