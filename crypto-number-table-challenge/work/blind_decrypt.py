"""Decrypt the challenge with the key the blind solver returned (results/blind_challenge_runs.txt),
compare the result with Narga's posted plaintext, and pack the solver trace for the report.
usage: python blind_decrypt.py [TRACE_FILE]
"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from data import decrypt, CIPHER, NARGA, LABELS

R = os.path.join(HERE, "..", "results")
runs = [l.split() for l in open(os.path.join(R, "blind_challenge_runs.txt")) if l.strip()]
best = max(runs, key=lambda x: float(x[0]))
score, rk, ck = float(best[0]), best[1], best[2]
same = sum(1 for r in runs if r[1:] == best[1:])
cells = decrypt(CIPHER, rk, ck)
blind = "".join(cells)
narga = NARGA.replace(" ", "").upper()
print("blind key:", rk, ck, "score", score, f"({same}/{len(runs)} restarts)")
print("blind text length", len(blind), "Narga length", len(narga))
diff = [(i, a, b) for i, (a, b) in enumerate(zip(blind, narga)) if a != b]
print("character differences vs Narga (i->I):", diff if diff else "none", "| equal:", blind == narga)
open(os.path.join(R, "plaintext_cells.txt"), "w").write(" ".join(cells) + "\n")
open(os.path.join(R, "plaintext.txt"), "w").write(blind + "\n")

out = {"rowkey": rk, "colkey": ck, "score": score, "restarts_same": same, "restarts": len(runs),
       "equals_narga": blind == narga}
if len(sys.argv) > 1:
    tr = {}
    for line in open(sys.argv[1]):
        rr, it, T, cur, bst, crk, cck = line.split()
        it = int(it)
        if it % 500:
            continue
        ok_r = sum(a == b for a, b in zip(crk, rk))
        ok_c = sum(a == b for a, b in zip(cck, ck))
        tr.setdefault(rr, []).append([it, round(float(cur), 2), ok_r, ok_c])
    out["trace"] = tr
json.dump(out, open(os.path.join(R, "blind_result.json"), "w"))
