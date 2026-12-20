"""Follow the smooth token curve: extrapolate step length and turning angle from the last 3 tokens."""
import sys, json, math
toks = json.load(open(sys.argv[1]))
for t in toks:
    if t["text"] == "A" and abs(t["cx"] - 452) < 15: t["text"] = "AA"
P = lambda i: (toks[i]["cx"], toks[i]["cy"])
def find(txt, x, y):
    return min((i for i, t in enumerate(toks) if t["text"] == txt), key=lambda i: math.hypot(P(i)[0] - x, P(i)[1] - y))
seed = [find(a, x, y) for a, x, y in [("69", 338, 108), ("6D", 383, 88), ("67", 434, 70)]]
def trace(chain, tol=22, maxn=400):
    chain = list(chain)
    while len(chain) < maxn:
        (x0, y0), (x1, y1), (x2, y2) = P(chain[-3]), P(chain[-2]), P(chain[-1])
        a1 = math.atan2(y1 - y0, x1 - x0); a2 = math.atan2(y2 - y1, x2 - x1)
        turn = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
        step = math.hypot(x2 - x1, y2 - y1)
        a3 = a2 + turn
        px, py = x2 + step * math.cos(a3), y2 + step * math.sin(a3)
        cand = sorted((math.hypot(P(i)[0] - px, P(i)[1] - py), i) for i in range(len(toks)) if i not in chain)
        if not cand or cand[0][0] > tol: break
        chain.append(cand[0][1])
    return chain
fwd = trace(seed)
bwd = trace(seed[::-1])
full = bwd[::-1][:-3] + fwd
print("tokens on curve:", len(full))
print(" ".join(toks[i]["text"] for i in full))
s = "".join(chr(int(toks[i]["text"], 16)) if "?" not in toks[i]["text"] and len(toks[i]["text"]) == 2 else "?" for i in full)
print(repr(s))
json.dump([{"text": toks[i]["text"], "cx": toks[i]["cx"], "cy": toks[i]["cy"]} for i in full], open(sys.argv[2], "w"), indent=0)
