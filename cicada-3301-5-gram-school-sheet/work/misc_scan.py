"""Decimation (skip), Redefence (rail fence with permuted rail order), AMSCO, and
columnar with alternating column direction. Scores + keys only."""
import sys, os, itertools, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CT, score
res = []
def add(t, tag, desc):
    for lang in ("en", "es"):
        res.append((score(t, lang), lang, tag, desc))
for text, tag in ((CT, "70"), (CT[:-2], "68")):
    n = len(text)
    # decimation
    for a in range(1, n):
        if math.gcd(a, n) != 1: continue
        for b in range(n):
            add("".join(text[(a*i+b) % n] for i in range(n)), tag, f"decim a={a} b={b}")
    # redefence: rails r, rail read order perm, offset
    for r in range(3, 8):
        cyc = 2*(r-1)
        for off in range(cyc):
            rail = [((i+off) % cyc) for i in range(n)]
            rail = [p if p < r else cyc-p for p in rail]
            for perm in itertools.permutations(range(r)):
                pos = {rr: k for k, rr in enumerate(perm)}
                order = sorted(range(n), key=lambda i: (pos[rail[i]], i))
                out = [None]*n
                for k, i in enumerate(order): out[i] = text[k]
                add("".join(out), tag, f"redefence r={r} off={off} order={perm}")
    # AMSCO: plaintext cut alternately into 1,2 (or 2,1) chunks, row-wise into w columns, read columns by key
    for w in range(3, 9):
        for start in (1, 2):
            cells = []; i = 0; k = 0; sz = start
            while i < n:
                cells.append((k // w, k % w, min(sz, n-i))); i += sz; k += 1; sz = 3 - sz
            # column read order
            for key in itertools.permutations(range(w)):
                # lengths of each cell known; assign ciphertext column by column
                p = 0; fill = {}
                for col in key:
                    for (rr, cc, L) in cells:
                        if cc == col:
                            fill[(rr, cc)] = text[p:p+L]; p += L
                t = "".join(fill[(rr, cc)] for (rr, cc, L) in cells)
                add(t, tag, f"amsco w={w} start={start} key={key}")
    # columnar, columns read alternately down/up
    for w in range(2, 9):
        rows = -(-n // w); full = n % w or w
        lens = [rows if j < full else rows-1 for j in range(w)]
        for key in itertools.permutations(range(w)):
            for alt in (0, 1):
                cols = [None]*w; p = 0
                for idx, j in enumerate(key):
                    s = text[p:p+lens[j]]; p += lens[j]
                    cols[j] = s[::-1] if (idx % 2) == alt else s
                t = "".join(cols[j][i] for i in range(rows) for j in range(w) if i < len(cols[j]))
                add(t, tag, f"colalt w={w} alt={alt} key={key}")
res.sort(reverse=True)
for x in res[:30]: print(f"{x[0]:.3f} {x[1]} {x[2]} {x[3]}")
print("total", len(res))
