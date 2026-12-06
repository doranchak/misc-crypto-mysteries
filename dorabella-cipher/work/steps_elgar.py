"""Orientation-step profile (0,45,90,135,180 degrees between neighbours) for
English plaintext under Elgar's notebook key and under random keys."""
import sys, os, json, random, statistics as st
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from runner import english_controls
G = {}
for gi, g in enumerate(ELGAR_GROUPS):
    for k, l in enumerate(g): G[l] = gi
G['J'] = G['I']; G['V'] = G['U']
ctl = english_controls(2000, seed=5)
def hist(o):
    c = Counter(min((o[i+1]-o[i]) % 8, (o[i]-o[i+1]) % 8) for i in range(len(o)-1)); return [c[k] for k in range(5)]
el = [hist([G[c] for c in p]) for p in ctl]
rnd = random.Random(1); rk = []
for p in ctl[:1000]:
    letters = "ABCDEFGHIKLMNOPQRSTUWXYZ"; sy = list(range(24)); rnd.shuffle(sy)
    k = {l: sy[i] for i, l in enumerate(letters)}; k['J'] = k['I']; k['V'] = k['U']
    rk.append(hist([k[c] // 3 for c in p]))
sh = []
D = [ORI.index(c[0]) for c in USER_CODES]
for _ in range(20000):
    l = D[:]; rnd.shuffle(l); sh.append(hist(l))
out = {"dora": hist(D)}
for name, arr in (("elgar_english", el), ("random_key_english", rk), ("shuffles", sh)):
    out[name] = {"mean": [st.mean(a[k] for a in arr) for k in range(5)], "sd": [st.stdev(a[k] for a in arr) for k in range(5)]}
out["p_random_key_ge26"] = sum(a[4] >= 26 for a in rk) / len(rk)
out["p_elgar_ge26"] = sum(a[4] >= 26 for a in el) / len(el)
out["p_shuffle_ge26"] = sum(a[4] >= 26 for a in sh) / len(sh)
json.dump(out, open(os.path.join(ROOT, "data", "steps_elgar.json"), "w"))
print(json.dumps(out, indent=0)[:900])
