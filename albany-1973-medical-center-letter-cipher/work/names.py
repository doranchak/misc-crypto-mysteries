"""Which real-name strings fit the 12 redacted symbols?  Uses the 1990 US Census name lists
(dist.female.first / dist.male.first / dist.all.last, frequencies in percent).

Position constraints (1..12), from derive_key.py:
  JARL  : C O N * I E * H E N L Y      (glyph 5 = I of THIS, as in Jarl's transcription)
  MINE  : C O N * * E * H E N L Y      (glyphs 4, 5, 7 all unique -> unconstrained)
  FAMILY: like MINE but glyphs 5 and 7 are circles; every circle in the known text is D/I/R/S/T, so allow those
          letters plus the ten letters that never occur in the known text (F J K P Q U V W X Z).
  LOOSE : Dave Oranchak's 2017 ambiguity sets (zodiackillerciphers.com/albany-letter): 2 {H,O} 3 {G,H,N,O}
          4 * 5 {D,I,R,S,T} 7 {D,R,S,T} 8 {G,H,N,O}, rest fixed.
Segmentations: FIRST+LAST, FIRST+INITIAL+LAST, and (for the user's 11-letter reading) FIRST+LAST with glyph 7 skipped.
Writes results/names_<scenario>.tsv and results/names_summary.txt."""
import os, sys, itertools
D = "/Users/doranchak/projects/github/zkc-server/data"
HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(HERE, "..", "results")

def load(fn):
    d = {}
    for line in open(os.path.join(D, fn)):
        w = line.split()
        if len(w) >= 2: d[w[0]] = max(float(w[1]), 0.0001)   # list rounds rare names to 0.000
    return d
FEM, MAL, LAST = load("dist.female.first.txt"), load("dist.male.first.txt"), load("dist.all.last.txt")
LASTRANK = {n: i + 1 for i, n in enumerate(LAST)}
AZ = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
CIRC = set("DIRST") | set("FJKPQUVWXZ")
FIX = {1: "C", 2: "O", 3: "N", 6: "E", 8: "H", 9: "E", 10: "N", 11: "L", 12: "Y"}
def scen(**over):
    s = {i: set(FIX.get(i, AZ)) if i in FIX else set(AZ) for i in range(1, 13)}
    for k, v in over.items(): s[int(k[1:])] = set(v)
    return s
SCEN = {
    "JARL": scen(p5="I"),
    "MINE": scen(),
    "FAMILY": scen(p5=CIRC, p7=CIRC),
    "LOOSE": scen(p2="HO", p3="GHNO", p5="DIRST", p7="DRST", p8="GHNO"),
}

def fits(word, start, cons):
    return all(ch in cons[start + i] for i, ch in enumerate(word))

def enumerate_scenario(cons, firsts):
    rows = []
    for k in range(2, 11):                         # FIRST (k letters) + LAST (12-k)
        F = [f for f in firsts if len(f) == k and fits(f, 1, cons)]
        if not F: continue
        L = [l for l in LAST if len(l) == 12 - k and fits(l, k + 1, cons)]
        for f in F:
            for l in L: rows.append((firsts[f] * LAST[l], f"{f} {l}", "first+last"))
    for k in range(2, 10):                         # FIRST (k) + INITIAL + LAST (11-k)
        F = [f for f in firsts if len(f) == k and fits(f, 1, cons)]
        if not F: continue
        inits = sorted(cons[k + 1])
        L = [l for l in LAST if len(l) == 11 - k and fits(l, k + 2, cons)]
        for f in F:
            for l in L:
                for m in inits: rows.append((firsts[f] * LAST[l] / 26, f"{f} {m}. {l}", "first+initial+last"))
    for k in range(2, 11):                         # LAST (k letters) + FIRST (12-k), "surname first" order
        L = [l for l in LAST if len(l) == k and fits(l, 1, cons)]
        if not L: continue
        F = [f for f in firsts if len(f) == 12 - k and fits(f, k + 1, cons)]
        for l in L:
            for f in F: rows.append((firsts[f] * LAST[l], f"{l}, {f}", "last+first"))
    rows.sort(reverse=True)
    return rows

out = []
for sname, cons in SCEN.items():
    for gname, firsts in (("female", FEM), ("male", MAL)):
        rows = enumerate_scenario(cons, firsts)
        fn = f"names_{sname}_{gname}.tsv"
        with open(os.path.join(RES, fn), "w") as fh:
            for w, s, kind in rows: fh.write(f"{w:.3e}\t{s}\t{kind}\n")
        firstset = sorted({r[1].split()[0] for r in rows})
        kinds = {k: sum(1 for r in rows if r[2] == k) for k in ("first+last", "first+initial+last", "last+first")}
        out.append(f"{sname:6} {gname:6}: {len(rows):6d} strings {kinds}, distinct first names {len(firstset)}: {', '.join(firstset[:12])}{' ...' if len(firstset) > 12 else ''}")
        tot = sum(r[0] for r in rows) or 1
        for w, s, kind in rows[:6]:
            out.append(f"         {100*w/tot:5.1f}%  {s:22} ({kind})")
# the user's 11-letter version: glyph 7 skipped
out.append("")
out.append("User's 11-letter form (glyph 7 skipped): FIRST(6) + LAST(5) against C O N * I E | H E N L Y")
f6 = [f for f in FEM if len(f) == 6 and f[:3] == "CON" and f[4:] == "IE"]
out.append(f"  female first names CON?IE: {f6}; male: {[f for f in MAL if len(f)==6 and f[:3]=='CON' and f[4:]=='IE']}")
f6b = [f for f in FEM if len(f) == 6 and f[:3] == "CON" and f[5] == "E"]
out.append(f"  female first names CON??E (glyph 5 free): {f6b}")
out.append(f"  surnames ?ENLY (5): {[l for l in LAST if len(l)==5 and l.endswith('ENLY')]}")
out.append(f"  surnames ??ENLY (6) with 2nd letter H: {[l for l in LAST if len(l)==6 and l[1:]=='HENLY']}")
for n in ("HENLY", "HENLEY", "HENSLEY", "SHENLY", "CHENLY", "THENLY", "CONNIE"):
    out.append(f"  {n}: surname rank {LASTRANK.get(n, '-')} freq {LAST.get(n, 0)}%; female-first freq {FEM.get(n, 0)}%")
open(os.path.join(RES, "names_summary.txt"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
