"""Descriptive structure of the notes -> results/structure.json"""
import re, json, collections, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from transcription import all_text, letters, lines
T = all_text(); L = letters(T); n = len(L)
c = collections.Counter(L)
res = {"letters": n, "distinct": len(c),
       "ioc": round(sum(v*(v-1) for v in c.values())/(n*(n-1)), 4),
       "freq": c.most_common(),
       "vowel_AIOU_share": round(sum(c[x] for x in "AIOU")/n, 3), "E_share": round(c["E"]/n, 3)}
# E behaviour
fin = 0; tot = 0; prev = collections.Counter()
for p, l, t in lines():
    for m in re.finditer("E", t):
        tot += 1
        nxt = t[m.end():m.end()+1]
        if not nxt or not nxt.isalpha() or True:
            pass
# unit segmentation: E ends a unit
units = []
for p, l, t in lines():
    for chunk in re.split(r"[^A-Z]+", t):
        units += [u for u in re.findall(r"[^E]*E|[^E]+$", chunk) if u]
uc = collections.Counter(units)
res["units_E_terminated"] = {"count": len(units), "types": len(uc),
    "ending_in_E": sum(u.endswith("E") for u in units),
    "ending_in_SE": sum(u.endswith("SE") for u in units),
    "repeated": [(u, k) for u, k in uc.most_common() if k > 1]}
# NCBE contexts
ctx = []
flat = re.sub(r"\s+", " ", T)
for m in re.finditer("NCBE", flat):
    ctx.append(flat[max(0, m.start()-10):m.end()+4])
res["NCBE_contexts"] = ctx
pre = collections.Counter()
for m in re.finditer(r"([A-Z0-9']+)\s*NCBE", flat):
    pre[m.group(1)[-4:]] += 1
res["NCBE_preceded_by"] = pre.most_common()
# numbers and the token after them
nums = [(m.group(1), m.group(2)) for m in re.finditer(r"(\d+(?:[./]\d+)*)\s*([A-Z']+)?", flat)]
res["numbers"] = nums
# repeated n-grams
rep = {}
for k in range(3, 9):
    g = collections.Counter(L[i:i+k] for i in range(n-k+1))
    rep[k] = [(s, v) for s, v in g.most_common() if v >= (3 if k < 6 else 2)][:20]
res["repeated_ngrams"] = rep
os.makedirs("results", exist_ok=True)
json.dump(res, open("results/structure.json", "w"), indent=1)
print(json.dumps({k: res[k] for k in ("letters","ioc","vowel_AIOU_share","E_share")}))
print(res["units_E_terminated"]["count"], res["units_E_terminated"]["types"], res["units_E_terminated"]["ending_in_E"], res["units_E_terminated"]["ending_in_SE"])
print(res["units_E_terminated"]["repeated"])
print(res["NCBE_preceded_by"]); print(res["numbers"])
