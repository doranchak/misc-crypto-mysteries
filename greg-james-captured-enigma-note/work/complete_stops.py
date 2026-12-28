"""Independent check that the 15-letter torn strip "NOTE CAPTURE IDEA" alone is enough:
take every bombe stop from the 15-letter crib (hits_crib15.txt), try every stepping
timing consistent with the stop, complete the plugboard by quadgram hill-climbing
over the free letters (crib must still hold), and rank by English score of all 77 letters.
Run: python3 -I complete_stops.py hits_crib15.txt quad_en.npy
"""
import sys, re, random
import numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from enigma import ROTORS, REFLECTORS, A

C = "PYAPQIEPOFTECYKAZBFQMWIGYZXWCXIVRLHVXYIGQXXCMKDMLRLVGGGAGPWKWYWBVPDKQMOHGJDEV"
CRIB = "NOTECAPTUREIDEA"
RN = {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI", 7: "VII", 8: "VIII"}
Q = np.load(sys.argv[2]).reshape(26, 26, 26, 26)
c = [A.index(x) for x in C]


def perms(rotors, ref, rings, start):
    w = [ROTORS[r][0] for r in rotors]; notch = [ROTORS[r][1] for r in rotors]
    pos = [A.index(x) for x in start]; rg = [A.index(x) for x in rings]
    out = []
    for _ in C:
        if A[pos[1]] in notch[1]:
            pos[0] = (pos[0] + 1) % 26; pos[1] = (pos[1] + 1) % 26
        elif A[pos[2]] in notch[2]:
            pos[1] = (pos[1] + 1) % 26
        pos[2] = (pos[2] + 1) % 26
        p = []
        for x in range(26):
            for k in (2, 1, 0):
                o = pos[k] - rg[k]; x = (A.index(w[k][(x + o) % 26]) - o) % 26
            x = A.index(REFLECTORS[ref][x])
            for k in (0, 1, 2):
                o = pos[k] - rg[k]; x = (w[k].index(A[(x + o) % 26]) - o) % 26
            p.append(x)
        out.append(p)
    return out


def offsets_seq(rotors, rings, start):
    notch = [ROTORS[r][1] for r in rotors]
    pos = [A.index(x) for x in start]; rg = [A.index(x) for x in rings]
    seq = []
    for _ in C:
        if A[pos[1]] in notch[1]:
            pos[0] = (pos[0] + 1) % 26; pos[1] = (pos[1] + 1) % 26
        elif A[pos[2]] in notch[2]:
            pos[1] = (pos[1] + 1) % 26
        pos[2] = (pos[2] + 1) % 26
        seq.append(tuple((pos[k] - rg[k]) % 26 for k in range(3)))
    return seq


def score(pb, S):
    d = [pb[S[i][pb[c[i]]]] for i in range(len(c))]
    pen = sum(1 for i in range(len(CRIB)) if d[i] != A.index(CRIB[i]))
    a = np.array(d)
    return float(Q[a[:-3], a[1:-2], a[2:-1], a[3:]].sum()) - 50 * pen, d


def climb(fixed, free, S, rng):
    pb = list(range(26))
    for a, b in fixed: pb[a], pb[b] = b, a
    best, _ = score(pb, S)
    improved = True
    while improved:
        improved = False
        cand = [(a, b) for i, a in enumerate(free) for b in free[i + 1:]]
        rng.shuffle(cand)
        for a, b in cand:
            q = pb[:]
            # toggle pair a-b (break existing partners among free letters)
            if q[a] == b:
                q[a], q[b] = a, b
            else:
                for x in (a, b):
                    if q[x] != x: y = q[x]; q[x], q[y] = x, y
                q[a], q[b] = b, a
            s, _ = score(q, S)
            if s > best + 1e-9:
                best, pb, improved = s, q, True
    return best, pb


rng = random.Random(1)
results = []
for line in open(sys.argv[1]):
    m = re.match(r"HIT rotors (\d) (\d) (\d) ref (\w) start (\w{3}) rings (\w{3}) plug (.*?) \(", line)
    if not m: continue
    rot = tuple(RN[int(m.group(i))] for i in (1, 2, 3)); ref = m.group(4)
    start, rings = m.group(5), m.group(6)
    fixed = [(A.index(p[0]), A.index(p[1])) for p in m.group(7).split()]
    setl = {x for p in fixed for x in p}
    unset = re.search(r"unset:(\w*)\)", line).group(1)
    free = sorted(set(A.index(x) for x in unset))
    base = offsets_seq(rot, rings, start)
    # alternative timings: same offsets for first 15 letters, any (pM,rM,pR,rR)
    seen = {}
    oM0 = (A.index(start[1]) - A.index(rings[1])) % 26; oR0 = (A.index(start[2]) - A.index(rings[2])) % 26
    for pM in range(26):
        for pR in range(26):
            st = start[0] + A[pM] + A[pR]
            rg = rings[0] + A[(pM - oM0) % 26] + A[(pR - oR0) % 26]
            sq = offsets_seq(rot, rg, st)
            if sq[:15] == base[:15]:
                seen.setdefault(tuple(sq), (rg, st))
    for sq, (rg, st) in seen.items():
        S = perms(rot, ref, rg, st)
        best = None
        for _ in range(3):
            s, pb = climb(fixed, free, S, rng)
            if best is None or s > best[0]: best = (s, pb)
        s, pb = best
        _, d = score(pb, S)
        plugs = " ".join(A[x] + A[pb[x]] for x in range(26) if pb[x] > x)
        results.append((s / (len(C) - 3), "-".join(rot), ref, rg, st, plugs, "".join(A[x] for x in d)))
results.sort(reverse=True)
print(f"{len(results)} completed (stop x timing) candidates")
for r in results[:8]:
    print(f"{r[0]:7.3f}  {r[1]:>10} UKW-{r[2]} rings {r[3]} start {r[4]}  plugs {r[5]:<40}", r[6] if r is results[0] else "")
others = [r for r in results if (r[1], r[2]) != ("V-II-I", "B") or r[5] != results[0][5]]
print("best candidate with a different machine/plugboard:")
for r in others[:3]:
    print(f"{r[0]:7.3f}  {r[1]:>10} UKW-{r[2]} rings {r[3]} start {r[4]}  plugs {r[5]}")
print("distinct rotor-order/reflector stops:", len({(r[1], r[2]) for r in results}))
wrong = [r for r in results if (r[1], r[2]) != ("V-II-I", "B")]
print("best candidate from any other rotor order / reflector:")
for r in wrong[:3]:
    print(f"{r[0]:7.3f}  {r[1]:>10} UKW-{r[2]} rings {r[3]} start {r[4]}  plugs {r[5]}")
