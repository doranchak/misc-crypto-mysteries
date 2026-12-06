#!/usr/bin/env python3
"""
Build the English letter n-gram models used by the hill-climbers.

Corpus (all local, no downloads):
  * Python's pydoc topics text (technical English prose, ~380k letters)
  * a pseudo-text sampled from the Dinosaur Comics word-frequency list in
    ../../dinosaur-comics/qwantzcorpus.txt (~1.3M letters)

Outputs:
  quad.bin          float32 log10 quadgram probabilities (26^4 entries) for hc.c
  lm_trigram.json   uint8-quantised trigram log10 probabilities, base64 (for index.html)
"""
import array, base64, json, math, os, random, re
import pydoc_data.topics as topics

HERE = os.path.dirname(os.path.abspath(__file__))
CORP = os.path.join(HERE, "..", "..", "dinosaur-comics", "qwantzcorpus.txt")
random.seed(1)

text = " ".join(topics.topics.values())
corp1 = "".join(w.lower() for w in re.findall(r"[A-Za-z]+", text))
wf = []
for line in open(CORP):
    m = re.match(r"(\d+)\s+(.*)", line.strip())
    if m:
        w = re.sub(r"[^a-z]", "", m.group(2).lower())
        if w:
            wf.append((w, int(m.group(1))))
pseudo = random.choices([w for w, c in wf], weights=[c for w, c in wf], k=300000)
corp2 = "".join(pseudo)


def ids(s):
    return [ord(c) - 97 for c in s if "a" <= c <= "z"]


def build(order):
    N = 26 ** order
    cnt = [0.0] * N
    for corp in (corp1, corp2):
        a = ids(corp)
        wt = 1e6 / len(a)
        for i in range(len(a) - order + 1):
            k = 0
            for t in range(order):
                k = k * 26 + a[i + t]
            cnt[k] += wt
    tot = sum(cnt)
    floor = math.log10(0.01 / tot)
    return [(math.log10(c / tot) if c > 0 else floor) for c in cnt]


quad = build(4)
open(os.path.join(HERE, "quad.bin"), "wb").write(array.array("f", quad).tobytes())

tri = build(3)
lo, hi = min(tri), max(tri)
q = bytes(round((v - lo) / (hi - lo) * 255) for v in tri)
json.dump({"lo": lo, "hi": hi, "b64": base64.b64encode(q).decode()},
          open(os.path.join(HERE, "lm_trigram.json"), "w"))
print("trigram range", lo, hi, "bytes", len(q))
