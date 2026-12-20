"""Look for spatial chains of tokens spelling a crib (default 'imgur.com/'), consecutive tokens within D px."""
import sys, json, math
toks = json.load(open(sys.argv[1]))
for t in toks:
    if t["text"] == "A" and abs(t["cx"] - 452) < 15: t["text"] = "AA"
crib = sys.argv[2] if len(sys.argv) > 2 else "imgur.com/"
D = float(sys.argv[3]) if len(sys.argv) > 3 else 80
want = ["%02X" % ord(ch) for ch in crib]
by = {}
for i, t in enumerate(toks): by.setdefault(t["text"], []).append(i)
dist = lambda i, j: math.hypot(toks[i]["cx"] - toks[j]["cx"], toks[i]["cy"] - toks[j]["cy"])
chains = []
def ext(ch):
    if len(ch) == len(want): chains.append(ch); return
    for j in by.get(want[len(ch)], []):
        if j not in ch and dist(ch[-1], j) <= D: ext(ch + [j])
for i in by.get(want[0], []): ext([i])
print("crib", crib, want, "D", D, "chains", len(chains))
for ch in chains[:20]:
    print("  ", [(toks[i]["text"], round(toks[i]["cx"]), round(toks[i]["cy"])) for i in ch], "len", round(sum(dist(ch[k], ch[k+1]) for k in range(len(ch)-1))))
