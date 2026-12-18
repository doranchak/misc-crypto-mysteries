"""Summarise the GSK crib suite: per solver family and crib, best real vs best null
(recomputed log10 quadgram q, colossus blended score) and whether the crib word appears in the text."""
import csv, sys, re, collections
rows = list(csv.DictReader(open(sys.argv[1]), delimiter="\t"))
CW = {"G": ["GOLDENSTATE"], "GD": ["GOLDENSTATE", "DNA"], "Z": ["ZODIAC"]}
agg = collections.defaultdict(lambda: {"real": [], "null": []})
for r in rows:
    m = re.match(r"g(GD|G|Z)([a-z0-9]+?)_(ct286rev|ct286col|ct286|null286_\d)", r["id"])
    if not m: continue
    tag, fam, inp = m.groups()
    kind = "null" if inp.startswith("null") else "real"
    pt = r["plaintext"]; q = float(r["qscore"]) if r["qscore"] else None; sc = float(r["score"]) if r["score"] else None
    hit = all(w in pt for w in CW[tag])
    agg[(fam, tag)][kind].append((q, sc, hit, r["id"]))
print(f"{'family':8s} {'crib':4s} {'best real q':>11s} {'best null q':>11s} {'real-null':>9s} {'best real sc':>12s} {'best null sc':>12s}  crib-in-text real/null")
for (fam, tag), d in sorted(agg.items()):
    if not d["real"] or not d["null"]: continue
    br = max(x[0] for x in d["real"] if x[0] is not None); bn = max(x[0] for x in d["null"] if x[0] is not None)
    sr = max(x[1] for x in d["real"] if x[1] is not None); sn = max(x[1] for x in d["null"] if x[1] is not None)
    hr = sum(x[2] for x in d["real"]); hn = sum(x[2] for x in d["null"])
    print(f"{fam:8s} {tag:4s} {br:11.3f} {bn:11.3f} {br-bn:+9.3f} {sr:12.3f} {sn:12.3f}  {hr}/{len(d['real'])} vs {hn}/{len(d['null'])}")
