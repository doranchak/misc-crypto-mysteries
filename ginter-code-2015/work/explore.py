"""Exploration: for every tweet/chunk, which method+direction reproduces the
known plaintext letter?  Prints a per-tweet summary (no candidate texts)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fronts import front, letters

HERE = Path(__file__).resolve().parent.parent
T = json.loads((HERE / "results" / "tweets.json").read_text())["tweets"]
PT = ("CONGRATULATIONSONCRACKINGTHELASTSTEPNOANAGRAMSHERETOWINYOUMUSTACCESSTHETWITTERACCOUNT"
      "GAMESETCRACKEDTHEPASSWORDISTHEFINNINELETTERSOFTHISMESSAGEMOVEDUPTHREEANDALTERNATINGCAPS"
      "ANDLOWERTWEETATTHECODEMASTERANDYOUROWNTWITTERACCOUNTANIMAGEOFTHEFIRSTANDLASTCARDSINTHE"
      "MASTERSETWITHTHEREMAINDEROFTHISMESSAGEASAHASHTAGMASTERSETCOMPLETETHEFINALGINTERCODEISCRACKED")
assert len(PT) == 350

# expected chunk-order letters per tweet
pos = 0
for r in sorted(T, key=lambda r: r["minute"]):
    k = len(r["perm"]); out = PT[pos:pos + k]; pos += k
    r["expect"] = [out[p - 1] for p in r["perm"]]
base = 1
for r in T:
    r["base"] = base; base += len(r["perm"])

def val(name, m):
    L = letters(name)
    v = [ord(c) - 64 for c in L]
    return {1: max(v), "1min": min(v), 2: sum(v) / len(v), 3: L, 4: sum(v), 5: len(L)}[m]

def pick(names, m, high, rank):
    """names: list of 10 front names (2006..2015). Return set of indices that
    could be at the given rank (ties -> several)."""
    vals = [val(n, m) for n in names]
    if m == 3:
        order = sorted(set(vals)) if high else sorted(set(vals), reverse=True)
    else:
        order = sorted(set(vals), reverse=high)
    # rank counting with ties: expand
    seq = sorted(vals, key=lambda x: order.index(x))
    target = seq[rank - 1]
    return {i for i, v in enumerate(vals) if v == target}, vals

def method_of_hour(h):
    return (h - 2) % 6 + 1

if __name__ == "__main__":
    for r in T:
        txt = r["letters"]
        m = method_of_hour(r["hour_et"])
        res = []
        for ci, (a, b) in enumerate(r["ab"]):
            chunk = txt[10 * ci:10 * ci + 10]
            num = r["base"] + a - 1
            names = [front(2006 + j, num) for j in range(10)]
            exp = r["expect"][ci]
            ok_years = [j for j in range(10) if chunk[j] == exp]
            row = []
            for mm in (1, "1min", 2, 3, 4, 5):
                for high in (True, False):
                    try:
                        idx, _ = pick(names, mm, high, b or 1)
                    except Exception:
                        idx = set()
                    good = any(chunk[i] == exp for i in idx)
                    row.append(("H" if high else "L") + str(mm) + ("" if good else "x") + ("~" if len(idx) > 1 else ""))
            res.append((num, b, exp, row))
        print(f'tweet {r["n"]:2d} h={r["hour_et"]:2d}:{r["minute"]:02d} M{m}')
        for num, b, exp, row in res:
            print(f'   card {num:3d} rank {b} want {exp}:', " ".join(x for x in row if "x" not in x))
