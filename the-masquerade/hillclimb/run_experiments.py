#!/usr/bin/env python3
"""
Monoalphabetic-English significance tests.

For each way of defining "the symbol" (exact glyph is too fine to test), hill-climb the
best symbol->letter assignment under the quadgram model, then repeat on shuffled copies of
the same symbol sequence.  A genuine English plaintext should beat the shuffled controls by
a clear margin; scores inside the control range mean no usable signal.

Requires:  python3 buildlm.py   (creates quad.bin);   cc -O2 -o hc hc.c -lm
Writes:    results.json
"""
import json, os, subprocess, sys
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import analysis as A

subprocess.run(["cc", "-O2", "-o", os.path.join(HERE, "hc"), os.path.join(HERE, "hc.c"), "-lm"], check=True)
data = json.load(open(os.path.join(HERE, "..", "data.json")))
glyphs = [A.unkey(k) for k in data["glyphs"]]


def label(keys):
    m = {}
    return [m.setdefault(k, len(m)) for k in keys]


def sizes(m):
    return tuple(sorted(len(c) for c in A.components(m)))


parts = {
    "D4 shape classes (26)": data["d4"],
    "line part only (16)": data["line"],
    "graph isomorphism (16)": data["iso"],
    "component sizes only (15)": label([sizes(m) for m in glyphs]),
    "(nodes, edges) counts (13)": label([(sum(m[j][i] for j, i in A.NODES),
                                          sum(m[j][i] for j in range(5) for i in range(5) if (j % 2) != (i % 2)))
                                         for m in glyphs]),
}


def run(seq, restarts, shuffle=0):
    args = [os.path.join(HERE, "hc"), ",".join(map(str, seq)), str(restarts)]
    if shuffle:
        args.append(str(shuffle))
    out = subprocess.run(args, capture_output=True, text=True, cwd=HERE).stdout.split()
    return float(out[0]), out[1]


results = {}
for name, seq in parts.items():
    real, text = run(seq, 3000)
    ctrl = [run(seq, 3000, s)[0] for s in range(1, 21)]
    mean = sum(ctrl) / len(ctrl)
    sd = (sum((x - mean) ** 2 for x in ctrl) / (len(ctrl) - 1)) ** 0.5
    results[name] = {"symbols": len(set(seq)), "real": real, "text": text,
                     "ctrl_mean": mean, "ctrl_sd": sd, "ctrl_min": min(ctrl), "ctrl_max": max(ctrl),
                     "z": (real - mean) / sd}
    print(name, results[name])
json.dump(results, open(os.path.join(HERE, "results.json"), "w"), indent=1)
