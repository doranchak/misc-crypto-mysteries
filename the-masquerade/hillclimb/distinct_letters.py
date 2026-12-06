#!/usr/bin/env python3
"""How many distinct letters does a 49-letter window of ordinary English contain?
(Compare with the 26 distinct shape classes in the cipher.)  Writes distinct_letters.json."""
import json, os, re
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
src = ""
for p in ("../../tbstewa-custom-cipher/NOTES.md", "../../zendian-problem/NOTES.md"):
    src += " " + open(os.path.join(HERE, p)).read()
L = re.sub(r"[^a-z]", "", src.lower())
d, top = Counter(), Counter()
for s in range(len(L) - 49):
    w = L[s:s + 49]
    d[len(set(w))] += 1
    top[max(Counter(w).values())] += 1
tot = sum(d.values())
out = {"windows": tot, "source_letters": len(L),
       "distinct_hist": sorted(d.items()), "max_count_hist": sorted(top.items()),
       "frac_ge_24": sum(v for k, v in d.items() if k >= 24) / tot,
       "max_distinct": max(d), "frac_top_ge_9": sum(v for k, v in top.items() if k >= 9) / tot}
json.dump(out, open(os.path.join(HERE, "distinct_letters.json"), "w"), indent=1)
print(out)
