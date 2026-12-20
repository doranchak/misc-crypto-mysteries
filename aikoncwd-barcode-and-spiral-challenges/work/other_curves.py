"""Null check: trace smooth curves from every pair of neighbouring tokens; how long do chains get by chance?"""
import sys, json, math
toks = json.load(open(sys.argv[1]))
P = [(t["cx"], t["cy"]) for t in toks]
n = len(toks)
def trace(chain, tol=15, maxn=60):
    chain = list(chain)
    while len(chain) < maxn:
        (x0, y0), (x1, y1), (x2, y2) = P[chain[-3]], P[chain[-2]], P[chain[-1]]
        a1 = math.atan2(y1 - y0, x1 - x0); a2 = math.atan2(y2 - y1, x2 - x1)
        turn = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
        step = math.hypot(x2 - x1, y2 - y1)
        px, py = x2 + step * math.cos(a2 + turn), y2 + step * math.sin(a2 + turn)
        best = min(((math.hypot(P[i][0] - px, P[i][1] - py), i) for i in range(n) if i not in chain), default=None)
        if best is None or best[0] > tol: break
        chain.append(best[1])
    return chain
lens = []
for i in range(n):
    nb = sorted(range(n), key=lambda j: math.hypot(P[i][0] - P[j][0], P[i][1] - P[j][1]))[1:5]
    for j in nb:
        nb2 = sorted(range(n), key=lambda k: math.hypot(P[j][0] - P[k][0], P[j][1] - P[k][1]))[1:5]
        for k in nb2:
            if k == i: continue
            c = trace([i, j, k])
            lens.append((len(c), c))
lens.sort(key=lambda x: -x[0])
seen = set(); top = []
for L, c in lens:
    key = frozenset(c)
    if any(len(key & s) > L * 0.5 for s in seen): continue
    seen.add(key); top.append((L, c))
    if len(top) >= 8: break
for L, c in top:
    txt = "".join(toks[i]["text"] if "?" not in toks[i]["text"] else "??" for i in c)
    pr = sum(1 for i in c if "?" not in toks[i]["text"] and len(toks[i]["text"]) == 2 and 0x20 <= int(toks[i]["text"], 16) < 0x7f)
    print("len", L, "printable", pr, "start", [round(v) for v in P[c[0]]], " ".join(toks[i]["text"] for i in c))
