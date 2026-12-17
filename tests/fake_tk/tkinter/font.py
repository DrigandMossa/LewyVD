from . import _W


class Font(_W):
    def measure(self, text): return 8 * len(text)
    def metrics(self, *a): return 12


def nametofont(name):
    return Font()
