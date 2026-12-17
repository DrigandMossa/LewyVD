CALLS = []


def showinfo(title=None, message=None, **kw):
    CALLS.append(("info", title, message))


def showerror(title=None, message=None, **kw):
    CALLS.append(("error", title, message))


def showwarning(title=None, message=None, **kw):
    CALLS.append(("warning", title, message))
