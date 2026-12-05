#!/usr/bin/env python3
"""Extra checks for the report: deduction trace, per-hypothesis outcome, null control.
Writes analysis.json (read by build_report.py)."""
import json, os, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solve import A, ROTORS, CIPHERTEXT, CRIB, SETTINGS, scrambler_sequence, solve_plugboard, pairs_of

ct = [A.index(x) for x in CIPHERTEXT if x in A]
pt = [A.index(x) for x in CRIB if x in A]
seq = scrambler_sequence(len(ct), **SETTINGS)
S = [s for _, s in seq]

edges = [[] for _ in range(26)]
for i, (p, c) in enumerate(zip(pt, ct)):
    edges[p].append((c, i)); edges[c].append((p, i))
degree = {A[x]: len(edges[x]) for x in range(26)}
first = max(range(26), key=lambda x: len(edges[x]))


def trace_from(a, v):
    """Breadth-first propagation from the hypothesis P(a)=v.  Returns (ok, steps)."""
    P = [None] * 26
    steps = [{"plug": A[a] + A[v], "why": "hypothesis"}]
    P[a], P[v] = v, a
    queue = [a] if a == v else [a, v]
    while queue:
        x = queue.pop(0)
        for b, i in edges[x]:
            want = S[i][P[x]]
            for y, z in ((b, want), (want, b)):
                if P[y] is None:
                    if P[z] is not None and P[z] != y:
                        steps.append({"plug": A[y] + A[z], "why": f"pos {i+1}", "i": i, "from": A[x],
                                      "conflict": f"{A[z]} already plugged to {A[P[z]]}"})
                        return False, steps
                    P[y] = z; P[z] = y
                    steps.append({"plug": A[min(y, z)] + A[max(y, z)], "why": f"pos {i+1}", "i": i,
                                  "from": A[x], "pt": A[pt[i]], "ct": A[ct[i]]})
                    queue.append(y)
                    if z != y:
                        queue.append(z)
                elif P[y] != z:
                    steps.append({"plug": A[y] + A[z], "why": f"pos {i+1}", "i": i, "from": A[x],
                                  "conflict": f"{A[y]} already plugged to {A[P[y]]}"})
                    return False, steps
    return True, steps


hyp = []
for v in range(26):
    ok, steps = trace_from(first, v)
    hyp.append({"guess": A[first] + "=" + A[v], "ok": ok, "n": len(steps),
                "last": steps[-1]})
ok, good_trace = trace_from(first, A.index("A"))

# null control: the same crib against wrong settings (random rotor order, rings, positions)
rng = random.Random(1663)
names = list(ROTORS)
trials, hits = 3000, 0
t0 = time.time()
for _ in range(trials):
    rot = tuple(rng.sample(names, 3))
    rings = "".join(rng.choice(A) for _ in range(3))
    pos = "".join(rng.choice(A) for _ in range(3))
    if solve_plugboard(CIPHERTEXT, CRIB, rot, rings, pos, "B"):
        hits += 1
print(f"null: {hits}/{trials} random settings admit any plugboard ({time.time()-t0:.1f}s)")

# all 17,576 start positions with the stated rotors and rings
pos_hits = []
for p in range(26 ** 3):
    pos = A[p // 676] + A[(p // 26) % 26] + A[p % 26]
    sols = solve_plugboard(CIPHERTEXT, CRIB, ("III", "II", "V"), "JIW", pos, "B")
    if sols:
        pos_hits.append([pos, [pairs_of(s) for s in sols]])
print("start positions admitting a plugboard (rotors III II V, rings JIW):", pos_hits)

out = {
    "windows": [w for w, _ in seq],
    "scramblers": ["".join(A[x] for x in s) for s in S],
    "degree": degree,
    "first": A[first],
    "hypotheses": hyp,
    "trace": good_trace,
    "null": {"trials": trials, "hits": hits},
    "positions": pos_hits,
}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "analysis.json"), "w"), indent=1)
for h in hyp:
    print(h["guess"], "OK" if h["ok"] else "dead", h["n"], h["last"].get("conflict", ""))
print("trace:", [s["plug"] + "@" + s["why"] for s in good_trace])
