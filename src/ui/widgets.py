class Rect:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height

    def contains(self, pos):
        px, py = pos
        return self.x <= px <= self.x + self.width and self.y <= py <= self.y + self.height


class Button:
    def __init__(self, x, y, width, height, text, callback=None):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.text = text
        self.callback = callback
        self.disabled = False
        self.is_hovered = False
        self._parent = None

    @property
    def rect(self):
        return Rect(self.x, self.y, self.width, self.height)

    @property
    def absolute_rect(self):
        if self._parent:
            return Rect(
                self._parent.x + self.x,
                self._parent.y + self.y,
                self.width,
                self.height,
            )
        return self.rect

    def handle_event(self, event):
        if self.disabled:
            return False

        etype = event.get("type", "")
        pos = event.get("pos", (0, 0))
        hit_rect = self.absolute_rect

        if etype == "mouse_move":
            self.is_hovered = hit_rect.contains(pos)
            return self.is_hovered

        if etype == "mouse_click":
            if hit_rect.contains(pos) and self.callback:
                self.callback()
                return True

        return False


class Panel:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.children = []

    def add_child(self, widget):
        widget._parent = self
        self.children.append(widget)


class Label:
    def __init__(self, x, y, text, color=(255, 255, 255)):
        self.x = x
        self.y = y
        self.text = text
        self.color = color


class Tooltip:
    def __init__(self, text):
        self.text = text
        self.visible = False
        self.x = 0
        self.y = 0

    def show(self, x, y):
        self.x = x
        self.y = y
        self.visible = True

    def hide(self):
        self.visible = False
