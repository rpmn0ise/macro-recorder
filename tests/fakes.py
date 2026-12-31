from macro_recorder.core.null_backend import NullBackend


class FakeBackend(NullBackend):
    def __init__(self):
        self.log, self.keys, self.buttons = [], set(), set()
        self.focused, self.rect, self.combo, self.fail = True, None, False, None

    def move_to(self, x, y): self.log.append(("to", x, y))
    def move_by(self, dx, dy): self.log.append(("by", dx, dy))
    def scroll(self, amount, horizontal): self.log.append(("scroll", amount))
    def target_focused(self): return self.focused
    def target_rect(self): return self.rect
    def combo_down(self, vk, mods): return self.combo

    def button(self, button, down):
        (self.buttons.add if down else self.buttons.discard)(button)
        self.log.append(("button", button, down))

    def key(self, vk, scan, ext, down):
        if self.fail == vk and down:
            raise OSError("refusé")
        (self.keys.add if down else self.keys.discard)(vk)
        self.log.append(("key", vk, down))

    screen: dict = {}

    def pixel(self, x, y): return self.screen.get((x, y))
    def cursor_pos(self): return (7, 8)
