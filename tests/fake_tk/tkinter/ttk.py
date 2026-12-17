from . import _W, TclError, _COUNTER


class Style:
    def __init__(self, master=None): self.seen = []
    def theme_use(self, name=None): return "clam"
    def configure(self, style, **kw): self.seen.append((style, kw))
    def map(self, style, **kw): self.seen.append((style, kw))
    def lookup(self, *a, **k): return ""


class Combobox(_W):
    def current(self, i=None): return 0
    def set(self, v): pass


class Treeview(_W):
    def __init__(self, master=None, **kw):
        super().__init__(master, **kw)
        self.rows = []
        self._focus = ""
    def heading(self, col, **kw): pass
    def column(self, col, **kw): pass
    def insert(self, parent, index, **kw):
        _COUNTER[0] += 1
        iid = "I%03d" % _COUNTER[0]
        self.rows.append((iid, kw))
        return iid
    def delete(self, *items):
        self.rows = [r for r in self.rows if r[0] not in items]
    def get_children(self, item=""):
        return tuple(r[0] for r in self.rows)
    def focus(self, item=None):
        if item is not None:
            self._focus = item
        return self._focus
    def tag_configure(self, *a, **k): pass
    def item(self, iid, **kw):
        return dict(next((r[1] for r in self.rows if r[0] == iid), {}))


Frame = Label = Button = Entry = Checkbutton = Radiobutton = Scrollbar = \
    Notebook = Separator = Progressbar = _W
