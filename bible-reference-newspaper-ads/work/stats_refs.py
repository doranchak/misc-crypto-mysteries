"""Are the references real Bible references or numbers dressed up as references?
Observed (as printed, no emendation) vs. a null in which the same numbers are
shuffled among the same citation slots (book names and citation layout kept)."""
import json, os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bible import load, nverses, HERE
B = load()
D = json.load(open(os.path.join(HERE, "..", "data", "refs.json")))
# printed values for the emended refs: (ad, raw) -> printed chapter
PRINTED = {(1, "chap. xivii."): 16, (3, "Gen. lix., 10"): 59, (4, "ix., 22"): 9,
           (4, "Job xxxvi., 15-37"): 36, (4, "ii., 21-23"): 2, (4, "xi., 6-8, 28-31"): 11}
SKIP = {(5, "1st Cor., 27-29"), (2, "\"Let the Lord do what seemeth Him good.\"")}
slots = []   # each: dict(book, ch, verses=[...], ranges=[(a,b)...], chrange=(c1,c2) or None)
for r in D["refs"]:
    if r["book"] is None or (r["ad"], r["raw"]) in SKIP: continue
    ch = PRINTED.get((r["ad"], r["raw"]), r["ch"])
    vs, rg = [], []
    for x in (r["vs"] or []):
        if isinstance(x, list): rg.append(tuple(x))
        else: vs.append(x)
    if r.get("ch2") and r["raw"] in ("Rev.", "Cant."):
        continue   # whole book, no numbers printed
    slots.append(dict(ad=r["ad"], book=r["book"], ch=ch, ch2=r.get("ch2"), vs=vs, rg=rg))
def stats(sl):
    nch = okch = nv = okv = ends = nrg = 0
    for s in sl:
        nb = len(B[s["book"]])
        for c in [s["ch"]] + ([s["ch2"]] if s["ch2"] else []):
            nch += 1; okch += c <= nb
        if s["ch2"]:
            nrg += 1; ends += s["ch2"] == nb
        if s["ch"] > nb: 
            nv += len(s["vs"]) + 2 * len(s["rg"]); continue
        nvv = nverses(B, s["book"], s["ch"])
        for v in s["vs"]:
            nv += 1; okv += v <= nvv
        for a, b in s["rg"]:
            nv += 2; okv += (a <= nvv) + (b <= nvv); nrg += 1; ends += b == nvv
    return dict(ch_ok=okch, ch_n=nch, v_ok=okv, v_n=nv, end_hits=ends, ranges=nrg)
obs = stats(slots)
print("observed", obs)
# null: shuffle numbers within each ad among all slots of that ad
random.seed(1)
def numbers(sl):
    out = []
    for s in sl:
        out.append(s["ch"]); 
        if s["ch2"]: out.append(s["ch2"])
        out += s["vs"]; 
        for a, b in s["rg"]: out += [a, b]
    return out
def refill(sl, nums):
    it = iter(nums); new = []
    for s in sl:
        t = dict(s); t["ch"] = next(it)
        if s["ch2"]: t["ch2"] = next(it)
        t["vs"] = [next(it) for _ in s["vs"]]
        t["rg"] = [(next(it), next(it)) for _ in s["rg"]]
        new.append(t)
    return new
N = 20000; ge = {k: 0 for k in obs}; acc = {k: 0 for k in obs}
for _ in range(N):
    new = []
    for ad in range(1, 6):
        sl = [s for s in slots if s["ad"] == ad]
        nums = numbers(sl); random.shuffle(nums); new += refill(sl, nums)
    st = stats(new)
    for k in obs:
        acc[k] += st[k]; ge[k] += st[k] >= obs[k]
print("null mean", {k: round(acc[k] / N, 1) for k in obs})
print("P(null >= obs)", {k: ge[k] / N for k in obs})
json.dump(dict(observed=obs, null_mean={k: acc[k] / N for k in obs}, p={k: (ge[k] + 1) / (N + 1) for k in obs}, N=N),
          open(os.path.join(HERE, "..", "data", "stats_refs.json"), "w"), indent=1)
