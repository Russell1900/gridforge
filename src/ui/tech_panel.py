from ui.widgets import Button, Panel, Label


class TechPanel(Panel):
    def __init__(self, x, y, width, height, tech_tree, economy):
        super().__init__(x, y, width, height)
        self._tech_tree = tech_tree
        self._economy = economy
        self.visible = False
        self.rows = []

        y_offset = 10
        for tech_id in tech_tree._nodes:
            node = tech_tree._nodes[tech_id]
            level = tech_tree.get_level(tech_id)

            label = Label(x + 10, y + y_offset, f"{node.name} Lv{level}/{node.max_level}")

            btn = Button(x + width - 110, y + y_offset, 100, 28, f"Up ({node.levels[0].cost})")
            if level >= node.max_level:
                btn.disabled = True

            # Capture tech_id in closure
            def make_callback(tid=tech_id, b=btn, n=node):
                def cb():
                    if self._tech_tree.upgrade(tid, self._economy):
                        new_level = self._tech_tree.get_level(tid)
                        b.text = (
                            f"Up ({n.levels[new_level - 1].cost if new_level < n.max_level else 0})"
                        )
                        if new_level >= n.max_level:
                            b.disabled = True

                return cb

            btn.callback = make_callback()

            self.rows.append(
                {
                    "tech_id": tech_id,
                    "label": label,
                    "upgrade_btn": btn,
                }
            )
            y_offset += 40

    def toggle(self):
        self.visible = not self.visible
