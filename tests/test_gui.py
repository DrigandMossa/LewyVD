import os
import sys

# fake_tk/ must come first: it shadows tkinter with a stub that records calls
# instead of drawing, so the window can be built and driven with no display.
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "fake_tk"))
sys.path.insert(0, ROOT)
import tempfile
import tkinter as tkstub
from tkinter import filedialog, messagebox, simpledialog
import lewy_vector_designer as app_mod
from lewy_vector_designer import STRATEGIES, SILENCING, genbank, fasta

fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (("  -> " + str(extra)) if not cond and extra else ""))
    if not cond: fails.append(name)

# constructing the whole app must not raise
app_mod.main()
app = tkstub.LAST_APP
check("app constructed", app is not None)
check("render ran at startup", app.current is not None and app.current["total"] > 0)
check("tree populated", len(app.tree.rows) == len(app.current["F"]),
      (len(app.tree.rows), len(app.current["F"])))
check("messages rendered", len(app.msgs.buf) > 0)
check("genbank in output pane", app.out.buf.startswith("LOCUS"))
check("footer written", "bp" in app.foot._kw.get("text", ""))

# every strategy switch, in both themes, for every vector type and silencing mode
combos = 0
for theme_pass in range(2):
    for strat_key, meta in STRATEGIES.items():
        app.var["strat_name"].set(meta[0])
        app.on_strategy()
        for vt in ("aav", "lenti", "plasmid"):
            app.var["vt"].set(vt)
            app.on_vector()
            targets = meta[1]
            for lib in targets:
                app.var["lib"].set(lib)
                modes = SILENCING if strat_key == "knock" else [SILENCING[0]]
                for mode in modes:
                    app.var["gmode"].set(mode)
                    app.render()
                    assert app.current["total"] > 0
                    assert len(app.tree.rows) == len(app.current["F"])
                    combos += 1
    app.toggle_theme()
check(f"{combos} GUI state combinations render in light and dark", True)
check("theme returned to light", app.theme == "light")

# scAAV toggle, markers, links, tags, promoters, polyA, resistance, overrides
app.var["strat_name"].set(STRATEGIES["lyso"][0]); app.on_strategy()
app.var["vt"].set("aav"); app.on_vector()
app.var["lib"].set("GBA1")
for sc in (True, False):
    app.var["sc"].set(sc)
    for mark in ("none", "EGFP", "Puro"):
        app.var["mark"].set(mark)
        app.on_strategy(keep=True)
        for link in ("P2A", "IRES", "separate PGK promoter"):
            app.var["link"].set(link)
            for tag in ("none", "FLAG3", "His6"):
                app.var["tag"].set(tag)
                app.render()
check("marker/link/tag/scAAV matrix renders", app.current["total"] > 0)

for prom in app_mod.PROM:
    app.var["prom"].set(prom); app.render()
for pa in app_mod.POLYA:
    app.var["pa"].set(pa); app.render()
for res in app_mod.RESIST:
    app.var["res"].set(res); app.render()
for sero in app_mod.SEROTYPES:
    app.var["sero"].set(sero); app.render()
for route in app_mod.ROUTES:
    app.var["route"].set(route); app.render()
check("all library dropdown values render", True)

# intrabody: localization x degron
app.var["strat_name"].set(STRATEGIES["intra"][0]); app.on_strategy()
for loc in app_mod.LOCAL:
    for deg in app_mod.DEGRON:
        app.var["loc"].set(loc); app.var["deg"].set(deg); app.render()
check("intrabody localization x degron renders", True)

# pasted ORF flows through the Text widget
app.var["strat_name"].set(STRATEGIES["lyso"][0]); app.on_strategy()
app.var["lib"].set("Custom")
app.orf_text.buf = ">test\nATGGCTGCTGCTGCTGCTGCT\n"
app.render()
ids = [f["id"] for f in app.current["F"]]
goi = next(f for f in app.current["F"] if f["id"] == "goi")
check("pasted ORF used", goi["len"] == 21 and goi["seq"] == "ATGGCTGCTGCTGCTGCTGCT", goi["len"])
check("insert message shown", "Insert: 21 bp" in app.msgs.buf)

# double-click override on an editable element
app.render()
editable = next(iid for iid, fid in app.row_ids.items() if fid == "itr5")
app.tree.focus(editable)
simpledialog.ANSWER[0] = "acgt" * 10
app.edit_element()
check("override stored", app.cfg["ov"].get("itr5") == "ACGT" * 10, app.cfg["ov"])
check("override reflected in build",
      next(f for f in app.current["F"] if f["id"] == "itr5")["len"] == 40)
simpledialog.ANSWER[0] = ""          # clearing restores the placeholder
app.edit_element()
check("override cleared", "itr5" not in app.cfg["ov"])
# a built-in element explains itself instead of opening a dialog
messagebox.CALLS.clear()
built = next(iid for iid, fid in app.row_ids.items() if fid == "goi")
app.tree.focus(built)
app.edit_element()
check("built-in element refuses edit politely", messagebox.CALLS and messagebox.CALLS[0][0] == "info",
      messagebox.CALLS)

# clipboard + save
app.copy(genbank)
check("copy ran", True)
app.copy(fasta)
with tempfile.TemporaryDirectory() as d:
    path = os.path.join(d, "vec.gb")
    filedialog.SAVE_PATH[0] = path
    app.save(genbank, ".gb")
    check("file written", os.path.exists(path) and open(path).read().startswith("LOCUS"))
    check("saved file round-trips", open(path).read() == genbank(app.current))
    filedialog.SAVE_PATH[0] = ""     # cancelled dialog writes nothing
    app.save(fasta, ".fa")
    check("cancelled save is a no-op", len(os.listdir(d)) == 1, os.listdir(d))

# map redraw at odd canvas sizes
class _C(app.map.__class__):
    def winfo_width(self): return 1
    def winfo_height(self): return 1
app.map.__class__ = _C
app.render()
check("map survives pre-layout size", True)

print()
print("FAILURES:", fails if fails else "none")
sys.exit(1 if fails else 0)
