import os
import sys

# Run from anywhere: the program under test is the repository root, one level up.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
"""The program designs human therapeutic vectors only.

Every check here guards a removal rather than a feature, so each one answers the
question "can a user still reach the animal-model path by some route?"  A removal
is only real if there is no way back to it: through the catalogue, through a saved
configuration, or through a gate that used to switch itself off.
"""



from lewy_vector_designer import (GENES, INDICATIONS, REFERENCES, SEROTYPES, SILENCING, UNTRACED,
                                  STRATEGIES, build, default_config)

fails = []


def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (("  -> " + str(extra)) if not cond and extra else ""))
    if not cond:
        fails.append(name)


def cfg(**kw):
    c = default_config()
    c.update(kw)
    c["ov"] = dict(c.get("ov") or {})
    return c


def msgs_of(d):
    return " ".join(m[1] for m in d["msgs"])


def blocking(d):
    return [m[1] for m in d["msgs"] if m[0] == "b"]


# ---------------------------------------------------------------- catalogue
check("no modeling strategy", "model" not in STRATEGIES, list(STRATEGIES))
check("no strategy mentions modeling",
      not any("model" in name.lower() for name, *_ in STRATEGIES.values()),
      [n for n, *_ in STRATEGIES.values()])
check("no research-model indication",
      not any("research" in i.lower() or "model" in i.lower() for i in INDICATIONS),
      list(INDICATIONS))
check("every indication is a human disease or unspecified",
      set(INDICATIONS) == {"unspecified", "Parkinson's disease",
                           "dementia with Lewy bodies", "multiple system atrophy"},
      list(INDICATIONS))
check("knockout not offered", "sgRNA (knockout)" not in SILENCING, SILENCING)
check("CRISPRi still offered", "sgRNA (CRISPRi)" in SILENCING, SILENCING)
check("PHP.eB not in the capsid catalogue", "AAV-PHP.eB" not in SEROTYPES, list(SEROTYPES))
check("no capsid is described as a mouse tool",
      not any("mouse" in note.lower() for note in SEROTYPES.values()),
      [k for k, v in SEROTYPES.items() if "mouse" in v.lower()])
check("SNCB dropped with the arm that used it", "SNCB" not in GENES)

# ------------------------------------------------- every design is therapeutic
# The gates used to stand down for a research model.  With no such path, an
# unknown answer must block from every strategy and every indication.
for strat, (name, targets, prom, mark, tip) in STRATEGIES.items():
    d = build(cfg(strat=strat, lib=targets[0], prom=prom, mark=mark, vt="aav"))
    warned = [m[1] for m in d["msgs"] if m[0] == "w" and "titre is unknown" in m[1]]
    if not warned or any("titre is unknown" in m for m in blocking(d)):
        check("unknown titre warns, not blocks, on the %s arm" % strat, False, msgs_of(d)[:120])
        break
else:
    check("unknown titre warns rather than blocks on every arm", True)

for ind in INDICATIONS:
    d = build(cfg(ind=ind, vt="aav"))
    if not any("titre is unknown" in m[1] for m in d["msgs"] if m[0] == "w"):
        check("unknown titre warns under indication %r" % ind, False, msgs_of(d)[:120])
        break
else:
    check("the titre warning survives every indication", True)

d = build(cfg(vt="aav", titre="below the assay cut-off"))
check("answering the titre clears the warning",
      not any("titre is unknown" in m[1] for m in d["msgs"]), msgs_of(d)[:120])

d = build(cfg(strat="lyso", lib="GBA1", vt="aav", titre="below the assay cut-off"))
check("GBA1 arm still needs its genotype",
      any("GBA1 genotype is unknown" in m for m in blocking(d)), blocking(d))

# ------------------------------------------------- the mouse capsid is gone outright
# Not merely delisted: no code path, no reference entry, no prose mentions it.
source = open(os.path.join(ROOT, "lewy_vector_designer.py"), encoding="utf-8").read()
readme = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
for token in ("PHP.eB", "PHP.B", "Ly6a", "LY6A", "ly6a", "marmoset", "C57BL"):
    if token in source or token in readme:
        check("no trace of the mouse capsid: %r" % token, False,
              "source" if token in source else "README")
        break
else:
    check("no trace of the mouse capsid in source or README", True)

d = build(cfg(vt="aav", sero="AAV-PHP.eB", titre="below the assay cut-off"))
check("an unlisted capsid is still guarded, generically",
      any("not in this program's capsid catalogue" in m for m in blocking(d)), blocking(d))
guard = next(m for m in blocking(d) if "capsid catalogue" in m)
check("the guard names no species and no receptor",
      not any(w in guard for w in ("mouse", "Ly6a", "primate")), guard)
check("an unlisted-capsid design still builds rather than crashing",
      d["total"] > 0 and len(d["seq"]) == d["total"])
for sero in SEROTYPES:
    d = build(cfg(vt="aav", sero=sero, titre="below the assay cut-off"))
    if any("capsid catalogue" in m for m in blocking(d)):
        check("listed capsid %s is not blocked" % sero, False, blocking(d))
        break
else:
    check("every listed capsid is usable", True)

# ------------------------------------------------------------------ citations
check("the alpha-synuclein claim is no longer UNCITED",
      REFERENCES["snca_loss"][0] != "UNCITED", REFERENCES["snca_loss"][0])
check("it names the papers behind it",
      "Benskey" in REFERENCES["snca_loss"][1] and "Collier" in REFERENCES["snca_loss"][1])
check("it records that the finding is contested",
      "CONTESTED" in REFERENCES["snca_loss"][1].upper())
check("it gives the design-relevant threshold",
      "35" in REFERENCES["snca_loss"][1] and "55" in REFERENCES["snca_loss"][1])
check("no orphaned LY6A references remain",
      not any(k.startswith("ly6a") for k in REFERENCES), list(REFERENCES))

d = build(cfg(lib="SNCA", gseq="GCAAGTGACAAATGTTGGAGG", titre="below the assay cut-off"))
text = msgs_of(d)
check("the SNCA warning states the titration target", "35 to 55" in text)
check("the SNCA warning admits the contest", "contested" in text.lower())
check("the SNCA warning no longer says the source is untraced",
      "has not traced" not in text)

# ------------------------------------------------------------ citation wiring
import re

src = open(os.path.join(ROOT, "lewy_vector_designer.py"), encoding="utf-8").read()
cited = set(re.findall(r"citation\('([a-z0-9_]+)'\)", src))
marked = set(re.findall(r'used_refs\.(?:append|extend)\(+"?\(?"([a-z0-9_]+)"', src))
check("no citation() call names a missing reference", not (cited - set(REFERENCES)),
      sorted(cited - set(REFERENCES)))
check("no reference is defined but never used",
      not (set(REFERENCES) - (cited | marked)), sorted(set(REFERENCES) - (cited | marked)))
check("the untraced claims are listed, not hidden", len(UNTRACED) >= 5, len(UNTRACED))

# the four claims that gate or block a design must each carry a source
gating = {
    "aav_capacity": cfg(strat="lyso", lib="GBA1", gba1="variant carrier", vt="aav",
                        titre="below the assay cut-off", sc=True),
    "gba1": cfg(strat="lyso", lib="GBA1", vt="aav", titre="below the assay cut-off"),
}
for key, c in gating.items():
    d = build(c)
    label = REFERENCES[key][0]
    if label not in msgs_of(d):
        check("the %s gate cites its source" % key, False, msgs_of(d)[:160])
    else:
        check("the %s gate cites its source" % key, True)
    if key not in d["refs"]:
        check("the %s gate records the source it used" % key, False, d["refs"])

d = build(cfg(vt="aav", titre="unknown"))
check("the titre warning cites its source", REFERENCES["aav_nab"][0] in msgs_of(d))
check("the titre warning records the source it used", "aav_nab" in d["refs"], d["refs"])

d = build(cfg(ind="dementia with Lewy bodies", prom="TH (2.5 kb)", strat="lyso", lib="SCARB2",
              vt="aav", titre="below the assay cut-off"))
check("the promoter/indication warning cites its source",
      REFERENCES["lewy_distribution"][0] in msgs_of(d), msgs_of(d)[:200])

# ------------------------------------------------- the README quotes the program
# It reproduces the SNCA warning as a block quote. That quote drifted once already,
# still claiming "complete nigral loss" after the message had been rewritten around
# the 35-55% window, so it is worth asserting rather than trusting.
live = next(t for lvl, t in build(cfg(lib="SNCA"))["msgs"] if "synaptic function" in t)
readme_text = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
block = readme_text.split("> \u03b1-synuclein is required")[1].split("\n\n")[0]
quoted = "\u03b1-synuclein is required " + " ".join(
    line.lstrip("> ").strip() for line in block.splitlines())
squash = lambda s: re.sub(r"\s+", " ", s).strip()
check("the README quotes the SNCA warning verbatim", squash(quoted) == squash(live),
      squash(quoted)[:120])

print()
print("FAILURES:", fails if fails else "none")
sys.exit(1 if fails else 0)
