"""Do the printed verse ranges start (and end) at the KJV's own paragraph marks (pilcrows)?
The 1611 KJV marks paragraphs with a pilcrow up to Acts 20; tested only in chapters that have any."""
import json, os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bible import HERE, CODES, load
P = {}
for bk, chs in load("KJV").items():
    for ci, ch in enumerate(chs):
        P[(bk, ci + 1)] = [("\u00b6" in v) for v in ch]
D = json.load(open(os.path.join(HERE, "..", "data", "refs.json")))
starts = ends = n = 0; base_s = base_e = 0.0; rows = []
for r in D["refs"]:
    if r["book"] is None or not r["vs"] or r["ad"] == 2: continue
    pm = P.get((r["book"], r["ch"]))
    if not pm or not any(pm[1:]): continue
    nv = len(pm)
    for x in r["vs"]:
        if not isinstance(x, list): continue
        a, b = x
        if b > nv: continue
        n += 1
        st = a == 1 or pm[a - 1]
        en = b == nv or pm[b]          # next verse starts a paragraph
        starts += st; ends += en
        rows.append((r["ad"], r["book"], r["ch"], a, b, st, en, r["note"].startswith("EMEND")))
        # base rate: probability that a random start/end in this chapter hits
        base_s += (1 + sum(pm[1:])) / nv
        base_e += (1 + sum(pm[1:])) / nv
ne = [x for x in rows if not x[7]]
print("without emended refs:", len(ne), "ranges, starts", sum(x[5] for x in ne), "ends", sum(x[6] for x in ne))
print("ranges tested", n, "start at paragraph", starts, "expected", round(base_s, 1), " end at paragraph end", ends, "expected", round(base_e, 1))
for row in rows: print(row)
json.dump(dict(n=n, starts=starts, ends=ends, exp_starts=base_s, exp_ends=base_e, rows=rows),
          open(os.path.join(HERE, "..", "data", "stats_pilcrow.json"), "w"), indent=1)
