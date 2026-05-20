class TestButton:
    def test_button_click_detection(self):
        from ui.widgets import Button

        callback_called = []

        def callback():
            callback_called.append(True)

        btn = Button(10, 20, 100, 30, "Test", callback)

        # Click inside
        btn.handle_event({"type": "mouse_click", "pos": (50, 35)})
        assert len(callback_called) == 1

    def test_button_click_outside_ignored(self):
        from ui.widgets import Button

        callback_called = []

        btn = Button(10, 20, 100, 30, "Test", lambda: callback_called.append(True))
        btn.handle_event({"type": "mouse_click", "pos": (200, 200)})
        assert len(callback_called) == 0

    def test_button_hover_state(self):
        from ui.widgets import Button

        btn = Button(10, 20, 100, 30, "Test")

        assert btn.is_hovered is False
        btn.handle_event({"type": "mouse_move", "pos": (50, 35)})
        assert btn.is_hovered is True
        btn.handle_event({"type": "mouse_move", "pos": (200, 200)})
        assert btn.is_hovered is False

    def test_button_disabled_ignores_click(self):
        from ui.widgets import Button

        callback_called = []

        btn = Button(10, 20, 100, 30, "Test", lambda: callback_called.append(True))
        btn.disabled = True
        btn.handle_event({"type": "mouse_click", "pos": (50, 35)})
        assert len(callback_called) == 0

    def test_button_rect_property(self):
        from ui.widgets import Button

        btn = Button(10, 20, 100, 30, "Test")
        r = btn.rect
        assert r.x == 10
        assert r.y == 20
        assert r.width == 100
        assert r.height == 30


class TestPanel:
    def test_add_child_widget(self):
        from ui.widgets import Panel, Button

        panel = Panel(0, 0, 200, 300)
        btn = Button(10, 10, 80, 30, "OK")

        panel.add_child(btn)
        assert len(panel.children) == 1
        assert panel.children[0] is btn

    def test_child_coordinates_relative_to_panel(self):
        from ui.widgets import Panel, Button

        panel = Panel(50, 50, 200, 300)
        btn = Button(10, 10, 80, 30, "OK")
        panel.add_child(btn)

        # Button's absolute rect should be offset by panel position
        abs_rect = btn.absolute_rect
        assert abs_rect.x == 60  # 50 + 10
        assert abs_rect.y == 60  # 50 + 10


class TestLabel:
    def test_label_creation(self):
        from ui.widgets import Label

        lbl = Label(0, 0, "Hello World")
        assert lbl.text == "Hello World"
        assert lbl.x == 0
        assert lbl.y == 0

    def test_label_color(self):
        from ui.widgets import Label

        lbl = Label(10, 20, "Test", color=(255, 0, 0))
        assert lbl.color == (255, 0, 0)


class TestTooltip:
    def test_tooltip_show_on_hover(self):
        from ui.widgets import Tooltip

        tip = Tooltip("Hint text")
        assert tip.visible is False

        tip.show(100, 200)
        assert tip.visible is True
        assert tip.x == 100
        assert tip.y == 200

    def test_tooltip_hide(self):
        from ui.widgets import Tooltip

        tip = Tooltip("Hint text")
        tip.show(50, 60)
        tip.hide()
        assert tip.visible is False
