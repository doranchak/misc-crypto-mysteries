"""Quick structural checks: distinct counts, glyph pairs/triples, transposed key layout,
T9 (orientation-only) decoding, melodic interval profile."""
import sys, os, json, random, statistics as st
from collections import Counter
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from runner import *
from common import *
OUT = {}
T = np.fromfile(LM["en"], dtype=np.uint8).astype(np.int32)
def score(p):
    s = 0
    for i in range(len(p) - 4):
        a, b, c, d, e = p[i:i+5]; s += T[(((a*26+b)*26+c)*26+d)*26+e]
    return s / (len(p) - 4)
D = USER_CODES
ctl = english_controls(1000, seed=81)
# 1 distinct symbols
dist = [len(set(merge24(p))) for p in ctl]
OUT["distinct"] = {"dora": len(set(D)), "english_mean": st.mean(dist), "english_sd": st.stdev(dist)}
print(f"distinct symbols: Dorabella {len(set(D))}; English 87-letter texts {st.mean(dist):.1f}±{st.stdev(dist):.1f}")
# 2 pairs / triples as single letters
for k in (2, 3):
    for off in range(k):
        g = [tuple(D[i:i+k]) for i in range(off, 87 - k + 1, k)]
        c = Counter(g); print(f"  {k}-glyph units offset {off}: {len(g)} units, {len(c)} distinct, max repeat {max(c.values())}")
rr = random.Random(2)
for k in (2, 3):
    v = []
    for p in ctl[:300]:
        q = merge24(p)[:87 // k]; v.append(len(set(q)) / len(q))
    print(f"  English plaintext of {87//k} letters: distinct/len {st.mean(v):.2f}")
# 3 transposed key layout: letter = ALPH24[8*arc' + orientation']
A24 = "ABCDEFGHIKLMNOPQRSTUWXYZ"
PERMS = [(0,1,2),(0,2,1),(1,0,2),(1,2,0),(2,0,1),(2,1,0)]
def fam_b(codes):
    best = (-1, None)
    for m in (0, 1):
        for r in range(8):
            for pi in PERMS:
                p = [ord(A24[8 * pi[int(c[1]) - 1] + (((-ORI.index(c[0])) if m else ORI.index(c[0])) + r) % 8]) - 65 for c in codes]
                v = score(p)
                if v > best[0]: best = (v, (m, r, pi))
    return best
db = fam_b(D); nb = []
for i in range(200):
    l = D[:]; rr.shuffle(l); nb.append(fam_b(l)[0])
OUT["layout_b"] = {"dora": db[0], "null": nb}
print(f"transposed layout (arcs=block, orientation=letter): Dorabella {db[0]:.1f}, null {st.mean(nb):.1f}±{st.stdev(nb):.1f}, P={sum(x>=db[0] for x in nb)/200:.3f}")
# 4 T9 decoding: orientation selects Elgar group (rotated/mirrored); arcs ignored
GR = [list(g) for g in ELGAR_GROUPS]; GR[2].append("J"); GR[6].append("V")
def t9(oris):
    best = -1
    for m in (0, 1):
        for r in range(8):
            cand = [[ord(x) - 65 for x in GR[(((-o) if m else o) + r) % 8]] for o in oris]
            # Viterbi over 4-letter histories
            states = {}
            for a in cand[0]:
                for b in cand[1]:
                    for c in cand[2]:
                        for d in cand[3]: states[(a, b, c, d)] = 0
            for i in range(4, len(oris)):
                ns = {}
                for (a, b, c, d), v in states.items():
                    for e in cand[i]:
                        w = v + T[(((a*26+b)*26+c)*26+d)*26+e]; key = (b, c, d, e)
                        if w > ns.get(key, -1): ns[key] = w
                states = ns
            best = max(best, max(states.values()) / (len(oris) - 4))
    return best
G = {}
for o, g in enumerate(GR):
    for l in g: G[l] = o
do = t9([ORI.index(c[0]) for c in D])
nt = []
for i in range(100):
    l = D[:]; rr.shuffle(l); nt.append(t9([ORI.index(c[0]) for c in l]))
ct = []
for p in ctl[:40]:
    r = rr.randrange(8); m = rr.randrange(2)
    o = [G[x] for x in p]; o = [((-(x - r)) if m else (x - r)) % 8 for x in o]; ct.append(t9(o))
OUT["t9"] = {"dora": do, "null": nt, "controls": ct}
print(f"T9 orientation-only: Dorabella {do:.1f}, shuffles {st.mean(nt):.1f}±{st.stdev(nt):.1f} (P={sum(x>=do for x in nt)/100:.2f}), English controls {st.mean(ct):.1f} min {min(ct):.1f}")
# 5 melodic profile if orientation = scale degree (Atance)
o = [ORI.index(c[0]) for c in D]
iv = Counter(min((o[i+1]-o[i]) % 8, (o[i]-o[i+1]) % 8) for i in range(86))
OUT["intervals"] = dict(iv)
print("interval classes (0 repeat,1 step,2 third,3 fourth,4 fifth/opposite):", dict(sorted(iv.items())))
json.dump(OUT, open(os.path.join(ROOT, "data", "misc.json"), "w"))
