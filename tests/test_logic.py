import os
import sys

# Run from anywhere: the program under test is the repository root, one level up.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import sys, re
from lewy_vector_designer import (build, genbank, fasta, default_config, clean_seq, SILENCING,
                                 rev_comp, GENES, STRATEGIES, SILENCING)

def cfg(**kw):
    c = default_config(); c.update(kw); c["ov"] = dict(c.get("ov") or {}); return c

fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (("  -> " + str(extra)) if not cond and extra else ""))
    if not cond: fails.append(name)

# 1. coordinates contiguous and sequence consistent
d = build(cfg())
check("default builds", d["total"] > 0)
check("seq length == total", len(d["seq"]) == d["total"])
check("coords contiguous", all(d["F"][i]["e"] + 1 == d["F"][i+1]["s"] for i in range(len(d["F"])-1)))
check("sum of lens == total", sum(f["len"] for f in d["F"]) == d["total"])
check("no empty element", all(f["len"] > 0 or f["name"] for f in d["F"]))
check("knock default has U6 + guide + terminator",
      [f["id"] for f in d["F"]][1:4] == ["p3", "guide", "term"], [f["id"] for f in d["F"]])

# 2. shRNA hairpin = sense + loop + antisense
t = "GCAAGTGACAAATGTTGGAGG"
d = build(cfg(gseq=t))
hp = next(f for f in d["F"] if f["id"] == "guide")["seq"]
check("shRNA hairpin correct", hp == t + "TTCAAGAGA" + rev_comp(t), hp)
check("shRNA label", "shRNA" in next(f for f in d["F"] if f["id"] == "guide")["name"])

# 3. miR-E scaffold
d = build(cfg(gseq=t, gmode="shRNAmir (miR-E)"))
hp = next(f for f in d["F"] if f["id"] == "guide")["seq"]
check("miR-E has guide then sense", hp.count(t) == 1 and rev_comp(t) in hp, hp)
check("miR-E longer than simple hairpin", len(hp) > 2*len(t)+9)

# 4. sgRNA + scaffold, CRISPRi region warning
d = build(cfg(gmode="sgRNA (CRISPRi)", gseq="GCTAGCTAGCTAGCTAGCTA"))
msgs = " ".join(m[1] for m in d["msgs"])
check("CRISPRi region mismatch warns", "Switch the region to promoter / TSS" in msgs)
# Permanent knockout was removed from the catalogue: it cannot be dosed back to the
# 40-60% target, and with no research-model path there is no design that wants it.
check("knockout is not offered", "sgRNA (knockout)" not in SILENCING, SILENCING)

# 5. AAV capacity: oversize insert must block
big = "ATG" + "GCT"*2600
d = build(cfg(strat="lyso", lib="Custom", goi=big))
check("oversize AAV cassette blocks", any(m[0]=="b" and "above the about 4.7 kb" in m[1] for m in d["msgs"]),
      [m for m in d["msgs"] if m[0]=="b"])
# scAAV halves it
d = build(cfg(strat="intra", lib="NbSyn87", sc=True))
check("scAAV small payload fits", any("limit about 2.3 kb (scAAV)" in m[1] for m in d["msgs"]),
      [m[1] for m in d["msgs"] if "scAAV" in m[1]])
d = build(cfg(strat="lyso", lib="GBA1", sc=True))
check("scAAV GBA1 over limit", any(m[0]=="b" for m in d["msgs"]))
# plasmid => no capacity message, no ITRs
d = build(cfg(vt="plasmid", strat="lyso", lib="GBA1"))
check("plasmid has no ITR/LTR", not any(f["type"] in ("itr","ltr") for f in d["F"]))

# 6. ORF QC
d = build(cfg(strat="lyso", lib="Custom", goi="ATGGCTTAAGCTGCT"))
check("in-frame stop detected", any(m[0]=="b" and "in-frame stop" in m[1] for m in d["msgs"]))
d = build(cfg(strat="lyso", lib="Custom", goi="ATGGCTGC"))
check("non-multiple-of-3 warns", any("not a multiple of 3" in m[1] for m in d["msgs"]))
d = build(cfg(strat="lyso", lib="Custom", goi="GCTGCTGCT"))
check("missing ATG warns", any("does not start with ATG" in m[1] for m in d["msgs"]))
d = build(cfg(strat="lyso", lib="Custom", goi=">hdr\nATG GCT\n123\nGCTXX"))
check("FASTA header + junk cleaned", any("non-nucleotide character" in m[1] for m in d["msgs"]))
d = build(cfg(vt="lenti", strat="lyso", lib="Custom", goi="ATG"+"GCT"*5+"AATAAA"+"GCT"*5))
check("lenti polyA signal warns", any("polyadenylation signal" in m[1] for m in d["msgs"]))

# 7. intrabody contradictions + element order
d = build(cfg(strat="intra", lib="NbSyn87", loc="secreted (IgK leader)", deg="PEST (ODC)"))
ids = [f["id"] for f in d["F"]]
check("secreted adds signal peptide before ORF", ids.index("sp") < ids.index("goi"), ids)
check("degron after linker after ORF", ids.index("goi") < ids.index("gslink") < ids.index("deg"), ids)
check("secreted+degron contradiction warns", any("contradictory" in m[1] for m in d["msgs"]))
d = build(cfg(strat="intra", lib="NbSyn87", loc="ER-retained (KDEL)"))
check("KDEL element present", "kdel" in [f["id"] for f in d["F"]])

# 8. promoter advice
d = build(cfg(strat="lyso", lib="GBA1", prom="GfaABC1D"))
check("astrocyte promoter warns", any("astrocyte promoter" in m[1] for m in d["msgs"]))
d = build(cfg(strat="lyso", lib="GBA1", prom="CMV"))
check("ubiquitous promoter warns", any("is ubiquitous" in m[1] for m in d["msgs"]))

# 9. P2A / marker wiring: stop codon must follow marker, not ORF
d = build(cfg(strat="lyso", lib="GBA1", mark="EGFP", link="P2A"))
ids = [f["id"] for f in d["F"]]
check("P2A: single stop after marker", ids.count("stop") == 1 and ids.index("mark") < ids.index("stop"), ids)
d = build(cfg(strat="lyso", lib="GBA1", mark="EGFP", link="separate PGK promoter"))
ids = [f["id"] for f in d["F"]]
check("separate promoter adds pgk+mark2", "pgk" in ids and "mark2" in ids and ids.index("stop") < ids.index("pgk"), ids)

# 10. overrides change length and are honoured
ovr = "ACGT"*30
d = build(cfg(ov={"itr5": ovr}))
f = next(f for f in d["F"] if f["id"] == "itr5")
check("override applied", f["seq"] == ovr and f["len"] == 120 and f["custom"])
check("override shifts coords", d["F"][1]["s"] == 121, d["F"][1]["s"])

# 11. names
d = build(cfg())
check("auto name for knock", d["name"].startswith("pAAV-U6>shSNCA"), d["name"])
d = build(cfg(sc=True, strat="intra", lib="NbSyn87", deg="PEST (ODC)", mark="EGFP", link="P2A"))
check("auto name scAAV/intrabody", d["name"] == "pscAAV-hSyn1>NbSyn87-PEST-P2A-EGFP", d["name"])
d = build(cfg(vname="  my vector  "))
check("manual name wins", d["name"] == "my vector", d["name"])
d = build(cfg(strat="model", lib="SNCA", mut="A53T"))
check("variant label in name", "SNCA_A53T" in d["name"], d["name"])

# 12. GenBank / FASTA integrity
d = build(cfg(strat="lyso", lib="GBA1", mark="EGFP"))
gb = genbank(d)
check("GenBank header", gb.startswith("LOCUS") and "circular SYN" in gb.splitlines()[0])
check("GenBank bp matches", f"{d['total']:>7} bp" in gb.splitlines()[0], gb.splitlines()[0])
check("GenBank ends //", gb.rstrip().endswith("//"))
check("GenBank feature count", gb.count("/label=") == len(d["F"]))
origin = gb.split("ORIGIN\n")[1].split("//")[0].splitlines()
seq_from_gb = "".join("".join(l.split()[1:]) for l in origin)
check("GenBank ORIGIN round-trips", seq_from_gb.upper() == d["seq"], len(seq_from_gb))
check("GenBank ascii only", all(ord(c) < 128 for c in gb))
fa = fasta(d)
check("FASTA round-trips", "".join(fa.splitlines()[1:]) == d["seq"])
check("FASTA header", fa.startswith(">") and f"{d['total']} bp circular" in fa.splitlines()[0])
check("FASTA ascii only", all(ord(c) < 128 for c in fa))

# 13. every strategy x vector x serotype builds without error
import itertools
n = 0
for s, (nm, targets, prom, mark, tip) in STRATEGIES.items():
    for vtype in ("aav", "lenti", "plasmid"):
        for lib in targets:
            for mode in (SILENCING if s == "knock" else [SILENCING[0]]):
                c = cfg(strat=s, vt=vtype, lib=lib, gmode=mode, prom=prom, mark=mark)
                r = build(c)
                assert len(r["seq"]) == r["total"] and r["msgs"], (s, vtype, lib)
                assert all(ord(ch) < 128 for ch in genbank(r))
                n += 1
check(f"all {n} strategy/vector/target/mode combinations build", True)

# 14. SNCA safety warning always present for knockdown
for mode in SILENCING:
    d = build(cfg(lib="SNCA", gmode=mode))
    if not any("required for normal synaptic function" in m[1] for m in d["msgs"]):
        check("SNCA safety warning for " + mode, False); break
else:
    check("SNCA safety warning in all silencing modes", True)

# 15. message ordering: blocking first, info last
d = build(cfg(strat="lyso", lib="Custom", goi="ATG"+"GCT"*2600, prom="CMV"))
levels = [m[0] for m in d["msgs"]]
check("messages sorted b,w,i", levels == sorted(levels, key="bwi".index), levels)

print()
print("FAILURES:", fails if fails else "none")
sys.exit(1 if fails else 0)
