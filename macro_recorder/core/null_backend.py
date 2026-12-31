"""Backend inerte : permet d'ouvrir l'interface hors Windows (développement, tests)."""


class NullBackend:
    def move_to(self, x, y): pass
    def move_by(self, dx, dy): pass
    def button(self, button, down): pass
    def key(self, vk, scan, ext, down): pass
    def scroll(self, amount, horizontal): pass
    def target_rect(self): return None
    def target_focused(self): return True
    def combo_down(self, vk, mods): return False
    def activate_target(self): pass
    def list_processes(self): return []
    def pixel(self, x, y): return None
    def cursor_pos(self): return (0, 0)
    def modifiers_down(self): return False
