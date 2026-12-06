"""Elgar-notebook-key families: Dorabella vs shuffles, with planted controls."""
import sys, os, json, random, subprocess, tempfile, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from runner import *
from common import *
GR = ELGAR_GROUPS
POS = {l: (o, a) for o, g in enumerate(GR) for a, l in enumerate(g)}
POS['J'] = POS['I']; POS['V'] = POS['U']
PERM = [(0,1,2),(0,2,1),(1,0,2),(1,2,0),(2,0,1),(2,1,0)]
def inv(p): q = [0]*3; [q.__setitem__(p[i], i) for i in range(3)]; return q
M = lambda m, x: (-x) % 8 if m else x % 8
def enc(plain, fam, rnd):
    P = [POS[c] for c in merge24(plain)]; n = len(P); m = rnd.randrange(2); pi = PERM[rnd.randrange(6)]; ip = inv(pi)
    out = []
    if fam == "F1":
        r = rnd.randrange(8); out = [(M(m, o - r), ip[a]) for o, a in P]
    elif fam.startswith("F2"):
        p = int(fam[3:]); k = [rnd.randrange(8) for _ in range(p)]
        out = [(M(m, o - k[i % p]), ip[a]) for i, (o, a) in enumerate(P)]
    elif fam.startswith("F3"):
        p = int(fam[3:]); k = [rnd.randrange(8) for _ in range(p)]; l = [rnd.randrange(3) for _ in range(p)]
        out = [(M(m, o - k[i % p]), (a - l[i % p]) % 3) for i, (o, a) in enumerate(P)]
    elif fam == "F4":
        c = rnd.randrange(1, 8); r = rnd.randrange(8); d = rnd.randrange(3)
        out = [(M(m, o - r - c * i), (ip[a] - d * i) % 3) for i, (o, a) in enumerate(P)]
    elif fam == "F5":
        s = rnd.choice([-1, 1]); r = rnd.randrange(8); ak = rnd.randrange(2)
        mo = [(P[0][0] - r) % 8]; aa = [ip[P[0][1]]]
        for i in range(1, n):
            mo.append((mo[-1] + s * (P[i][0] - r)) % 8)
            aa.append((aa[-1] + ip[P[i][1]]) % 3 if ak else ip[P[i][1]])
        out = [(M(m, x), y) for x, y in zip(mo, aa)]
    return "".join(chr(65 + o * 3 + a) for o, a in out)

rnd = random.Random(2024)
ctl = english_controls(100, seed=71)
FAMS = ["F1", "F2p5", "F3p3", "F4", "F5"]
cases = [(f"{fam}_{i}", enc(ctl[j], fam, rnd)) for j, (fam, i) in enumerate((f, i) for f in FAMS for i in range(20))]
D = codes_to_string(USER_CODES); H = codes_to_string(HAUER)
cases += [("dora", D), ("hauer", H)] + [(f"s{i}", s) for i, s in enumerate(shuffles(D, 200, seed=12))]
tmp = tempfile.mkdtemp(dir=SCRATCH); procs = []
for k in range(NCPU):
    sh = cases[k::NCPU]; fi = os.path.join(tmp, f"i{k}"); fo = os.path.join(tmp, f"o{k}")
    open(fi, "w").write("".join(f"{a}\t{b}\n" for a, b in sh))
    procs.append((subprocess.Popen([os.path.join(HERE, "elgarfam"), LM["en"], fi, fo]), fo))
res = {}
for p, fo in procs:
    p.wait()
    for line in open(fo):
        cid, fam, v, key = line.rstrip("\n").split("\t"); res[(cid, fam)] = (float(v), key)
fams = sorted({f for _, f in res})
out = {}
for fam in fams:
    null = sorted(res[(f"s{i}", fam)][0] for i in range(200)); q99 = null[197]
    d = res[("dora", fam)]; h = res[("hauer", fam)]
    det = {}
    for cf in FAMS:
        v = [res[(f"{cf}_{i}", fam)][0] for i in range(20)]
        det[cf] = sum(x > q99 for x in v)
    out[fam] = {"null": null, "dora": d, "hauer": h[0], "detect": det}
    print(f"{fam:6s} null {st.mean(null):6.1f}±{st.stdev(null):4.1f} (99%={q99:6.1f}) | dora {d[0]:6.1f} [{d[1]}] P={sum(x>=d[0] for x in null)/200:.3f} | hauer {h[0]:6.1f} | planted controls detected: " + " ".join(f"{k}:{v}/20" for k, v in det.items()))
json.dump(out, open(os.path.join(ROOT, "data", "elgar_families.json"), "w"))
