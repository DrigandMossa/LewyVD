"""Minimal tkinter stand-in: enough to construct and drive a Tk app headlessly."""
from unittest.mock import MagicMock

TclError = type("TclError", (Exception,), {})
LAST_APP = None
_COUNTER = [0]


class _W:
    def __init__(self, master=None, **kw):
        self._kw = dict(kw)

    def configure(self, cnf=None, **kw):
        self._kw.update(kw)
    config = configure

    def cget(self, key):
        return self._kw.get(key, "")

    def grid(self, **kw): pass
    def grid_remove(self): pass
    def pack(self, **kw): pass
    def bind(self, *a, **k): pass
    def bind_all(self, *a, **k): pass
    def winfo_width(self): return 330
    def winfo_height(self): return 330
    def after(self, ms, fn=None, *a):
        return "timer"
    def update(self): pass
    def option_add(self, *a, **k): pass

    def __getattr__(self, name):
        return MagicMock(name=name)


class Tk(_W):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        global LAST_APP
        LAST_APP = self

    def mainloop(self, *a): pass


class Variable:
    def __init__(self, master=None, value=None, name=None):
        self._v = value
    def get(self): return self._v
    def set(self, v): self._v = v
    def trace_add(self, mode, cb): pass


class StringVar(Variable):
    def __init__(self, master=None, value="", name=None):
        super().__init__(master, "" if value is None else str(value))


class BooleanVar(Variable):
    def __init__(self, master=None, value=False, name=None):
        super().__init__(master, bool(value))


class IntVar(Variable):
    def __init__(self, master=None, value=0, name=None):
        super().__init__(master, int(value))


class Text(_W):
    def __init__(self, master=None, **kw):
        super().__init__(master, **kw)
        self.buf = ""
    def get(self, *a): return self.buf
    def insert(self, index, text, *tags): self.buf += text
    def delete(self, *a): self.buf = ""
    def tag_configure(self, *a, **k): pass
    def see(self, *a): pass


class Canvas(_W):
    def create_oval(self, *a, **k): return 1
    def create_arc(self, *a, **k): return 1
    def create_line(self, *a, **k): return 1
    def create_text(self, *a, **k): return 1
    def create_window(self, *a, **k): return 1
    def delete(self, *a): pass
    def bbox(self, *a): return (0, 0, 100, 100)
    def itemconfigure(self, *a, **k): pass
    def yview(self, *a): pass
    def yview_scroll(self, *a): pass


Frame = Label = Button = Entry = Checkbutton = Radiobutton = Menu = Toplevel = _W
