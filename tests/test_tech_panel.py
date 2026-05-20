import pytest
from unittest.mock import MagicMock


class TestTechPanel:
    @pytest.fixture
    def tech_tree(self):
        from systems.tech_tree import TechTree
        from core.config_loader import TechNode, TechLevel, EffectConfig

        nodes = [
            TechNode(
                tech_id="engineering",
                name="Eng",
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
        ]
        return TechTree(nodes)

    @pytest.fixture
    def economy(self):
        e = MagicMock()
        e.get = MagicMock(return_value=500)
        return e

    def test_tech_rows_created(self, tech_tree, economy):
        from ui.tech_panel import TechPanel

        panel = TechPanel(100, 100, 400, 300, tech_tree, economy)
        assert len(panel.rows) == 1
        assert panel.rows[0]["tech_id"] == "engineering"

    def test_upgrade_button_calls_tech_tree(self, tech_tree, economy):
        from ui.tech_panel import TechPanel

        panel = TechPanel(100, 100, 400, 300, tech_tree, economy)
        row = panel.rows[0]

        row["upgrade_btn"].callback()
        assert tech_tree.get_level("engineering") == 1

    def test_upgrade_button_disabled_when_maxed(self, tech_tree, economy):
        from ui.tech_panel import TechPanel

        tech_tree._levels["engineering"] = 3  # max

        panel = TechPanel(100, 100, 400, 300, tech_tree, economy)
        row = panel.rows[0]
        assert row["upgrade_btn"].disabled is True

    def test_panel_visible_toggle(self, tech_tree, economy):
        from ui.tech_panel import TechPanel

        panel = TechPanel(100, 100, 400, 300, tech_tree, economy)
        assert panel.visible is False

        panel.toggle()
        assert panel.visible is True

        panel.toggle()
        assert panel.visible is False
