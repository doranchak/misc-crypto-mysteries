"""Part 1: apply the recovered key, print plaintext and verify the 'sequential' cycle property.
Usage: python3.11 -I check_part1.py  (run from work/)"""
from collections import defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent
ct = (HERE / "../src/ct1.txt").read_text().split()
# letter -> homophones in the cyclic order in which they were used
import sys
sys.path.insert(0, str(HERE))
from keys_parts12 import CYCLES1 as CYCLES
key = {h: l for l, hs in CYCLES.items() for h in hs.split()}
missing = sorted(set(ct) - set(key))
print("unmapped homophones:", missing)
pt = "".join(key.get(c, "?") for c in ct)
print(pt)
# sequential check: the k-th occurrence of a letter must use cycle[k mod len]
seen = defaultdict(int); bad = []
for i, c in enumerate(ct):
    l = key[c]; cyc = CYCLES[l].split()
    exp = cyc[seen[l] % len(cyc)]
    if exp != c: bad.append((i, l, c, exp))
    seen[l] += 1
print("cycle violations:", bad)
print("letter counts:", dict(sorted(seen.items())))
