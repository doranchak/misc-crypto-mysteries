"""Part 2: apply the recovered key and print the plaintext + letter->homophone table.
Usage: python3.11 -I check_part2.py  (run from work/)"""
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
ct = (HERE / "../src/ct2.txt").read_text().split()
import sys
sys.path.insert(0, str(HERE))
from keys_parts12 import GROUPS2 as GROUPS
key = {h: l for l, hs in GROUPS.items() for h in hs.split()}
assert len(key) == sum(len(v.split()) for v in GROUPS.values())
print("unmapped:", sorted(set(ct) - set(key)), " unused key entries:", sorted(set(key) - set(ct)))
pt = "".join(key[c] for c in ct)
print(pt)
cnt = Counter(ct)
for l, hs in GROUPS.items():
    print(l, " ".join(f"{h}x{cnt[h]}" for h in hs.split()))
