"""Show that the five gallery images carry one 28-digit stream.

For every pair of images (A, B) we look for a stride s (coprime to 28), an
offset o and a digit bijection f such that   B[(s*j + o) % 28] == f(A[j])
for all 28 slots j.  Slots are numbered clockwise from East as in
work/extract.py.

Run: /opt/homebrew/bin/python3.11 -I work/align.py
Writes results/alignment.json and results/alignment.txt
"""
import itertools
import json
import os
import sys
from math import gcd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modl import ROOT, transcription  # noqa: E402

t = transcription()
names = ["gallery1_triangle", "gallery2_star", "gallery3_ring", "gallery4_blob", "gallery5_spiral"]
S = {k: t[k]["levels"] for k in names}
N = 28
UNITS = [s for s in range(1, N) if gcd(s, N) == 1]


def find_maps(A, B):
    found = []
    for s in UNITS:
        for o in range(N):
            f = {}
            ok = True
            for j in range(N):
                a, b = A[j], B[(s * j + o) % N]
                if f.setdefault(a, b) != b:
                    ok = False
                    break
            if ok and len(set(f.values())) == len(f):
                found.append({"stride": s, "offset": o, "digit_map": [f[d] for d in range(4)]})
    return found


lines = ["Pairwise alignment of the gallery streams (B[(s*j+o)%28] = f(A[j]))", ""]
pairs = {}
for a, b in itertools.combinations(names, 2):
    m = find_maps(S[a], S[b])
    pairs[f"{a}->{b}"] = m
    lines.append(f"{a:18s} -> {b:18s}: {len(m)} exact map(s) " + "; ".join(
        f"s={x['stride']} o={x['offset']} f={x['digit_map']}" for x in m))

ref = "gallery2_star"
rel = {}
lines += ["", f"Relative to {ref} (stride 1, offset 0, identity digits):"]
for k in names:
    m = find_maps(S[ref], S[k])
    assert len(m) == 1, (k, m)
    rel[k] = m[0]
    x = m[0]
    shift = [(x["digit_map"][d] - d) % 4 for d in range(4)]
    kind = f"d+{shift[0]} mod 4" if len(set(shift)) == 1 else "not a cyclic shift"
    lines.append(f"  {k:18s} slot = {x['stride']:2d}*j + {x['offset']:2d} (mod 28)   digit map {x['digit_map']}  ({kind})")

from collections import Counter  # noqa: E402
lines += ["", "Digit counts per image (same multiset {1, 8, 9, 10} every time):"]
for k in names:
    lines.append(f"  {k:18s} {dict(sorted(Counter(S[k]).items()))}")

lines += ["", f"Reference stream ({ref}, clockwise from East):", "  " + "".join(map(str, S[ref]))]
txt = "\n".join(lines)
print(txt)
with open(os.path.join(ROOT, "results", "alignment.txt"), "w") as f:
    f.write(txt + "\n")
with open(os.path.join(ROOT, "results", "alignment.json"), "w") as f:
    json.dump({"pairs": pairs, "relative_to_" + ref: rel}, f, indent=1)
