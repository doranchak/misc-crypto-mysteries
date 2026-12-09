"""Print the full ranking for every chunk whose decoded letter disagrees with
the known plaintext (methods 1-5 only)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import decode as D
from fronts import checklist_name

def expected():
    exp, pos = {}, 0
    for r in sorted(D.TWEETS, key=lambda r: r["minute"]):
        k = len(r["perm"]); out = D.KNOWN[pos:pos + k]; pos += k
        for i, p in enumerate(r["perm"]):
            exp[(r["n"], i + 1)] = out[p - 1]
    return exp

if __name__ == "__main__":
    stub = lambda names, chunk, high, rank: (set(), [None]*10, list(range(10)))
    msg, detail = D.decode(m6=stub)
    exp = expected()
    for d in detail:
        e = exp[(d["tweet"], d["chunk"])]
        if d["letter"] == e or d["method"] == 6:
            continue
        print(f'\n== tweet {d["tweet"]} chunk {d["chunk"]} card #{d["card"]} M{d["method"]} {"high" if d["high"] else "low"} rank {d["b"] or 1}  want {e}')
        vals = d["vals"]
        if d["method"] == 3:
            order = sorted(range(10), key=lambda i: vals[i], reverse=not d["high"])
        else:
            order = sorted(range(10), key=lambda i: vals[i], reverse=d["high"])
        for k, i in enumerate(order, 1):
            v = vals[i]
            vs = f"{v:.3f}" if isinstance(v, float) else str(v)
            mark = "<-- chosen" if i in d["chosen"] else ""
            want = "*" if d["chunk_text"][i] == e else " "
            print(f'  {k:2d}. {2006+i} {d["chunk_text"][i]}{want} {vs:>14}  {d["names"][i]:<22} [{checklist_name(2006+i, d["card"])}] {mark}')
