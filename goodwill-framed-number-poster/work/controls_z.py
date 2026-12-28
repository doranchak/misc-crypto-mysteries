"""How unusual is the poster's keypad-neighbour excess for English sent through a digit cipher?

For each control (English through a random key), compare its count of edge-neighbour numpad steps
with shuffles of its own digits, giving a z-score. The poster's z is computed the same way.
This removes the effect of the digit frequencies (5 neighbours every key, so a frequent 5
alone inflates raw neighbour rates).
Run: /opt/homebrew/bin/python3.11 -I work/controls_z.py <english.txt> [<english2.txt> ...]
"""
import sys, os, json, random, re, string, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import BODY, step_kind

random.seed(7)
ALPH = string.ascii_uppercase
txt = ""
for f in sys.argv[1:]:
    t = open(f, encoding="utf-8", errors="ignore").read()
    t = re.sub(r"[^A-Z]", "", t.upper())
    txt += t[len(t) // 10: -len(t) // 10]

ORTH = {(a, b): step_kind(a, b) == "orth" for a in "0123456789" for b in "0123456789"}


def orth(s):
    return sum(ORTH[p] for p in zip(s, s[1:]))


ROWOF = {d: (2 - (int(d) - 1) // 3) for d in "123456789"}   # numpad row index: 7-8-9 top
COLOF = {d: (int(d) - 1) % 3 for d in "123456789"}


def sweeps(s):
    """3-key inward sweeps along one numpad row (654, 321, 987)."""
    n = 0
    for i in range(len(s) - 2):
        a, b, c = s[i], s[i + 1], s[i + 2]
        if "0" in (a, b, c):
            continue
        if ROWOF[a] == ROWOF[b] == ROWOF[c] and COLOF[a] == 2 and COLOF[b] == 1 and COLOF[c] == 0:
            n += 1
    return n


def z_of(s, nsh=300, f=None):
    f = f or orth
    o = f(s)
    l = list(s); v = []
    for _ in range(nsh):
        random.shuffle(l); v.append(f(l))
    m = sum(v) / nsh; sd = (sum((x - m) ** 2 for x in v) / nsh) ** 0.5
    return (o - m) / sd if sd else 0.0


def checkerboard(suffix):
    def enc(pt):
        rows = random.sample("0123456789", 2)
        letters = list(ALPH); random.shuffle(letters)
        table = {}
        for d in "0123456789":
            if d not in rows:
                table[letters.pop()] = d
        slots = [r + c for r in rows for c in "0123456789"]; random.shuffle(slots)
        for L in letters:
            s = slots.pop(); table[L] = s[::-1] if suffix else s
        return "".join(table[c] for c in pt)
    return enc


def a1z26(pt):
    return "".join(str(ALPH.index(c) + 1) for c in pt)


def homo2(pt):
    codes = [f"{i:02d}" for i in range(100)]; random.shuffle(codes)
    hom = collections.defaultdict(list)
    for i, cd in enumerate(codes[:78]):
        hom[ALPH[i % 26]].append(cd)
    return "".join(random.choice(hom[c]) for c in pt)


def keyed_checkerboard_numpad_order(pt):
    """Worst case for my argument: top row in frequency order laid out along the keypad
    (E T A O N I S R on 5 4 6 2 8 1 3 9, rows 7 and 0)."""
    top = dict(zip("ETAONISR", "54628139"))
    rest = [c for c in ALPH if c not in top]
    slots = [r + c for r in "70" for c in "0123456789"]
    table = dict(top)
    for L, s in zip(rest, slots):
        table[L] = s
    return "".join(table[c] for c in pt)


res = {"poster_z": round(z_of(BODY, 3000), 2), "poster_sweep_z": round(z_of(BODY, 3000, sweeps), 2)}
for name, f in (("straddling checkerboard, random key (prefix)", checkerboard(False)),
                ("straddling checkerboard, random key (suffix)", checkerboard(True)),
                ("A1Z26 run together", a1z26),
                ("2-digit homophonic, random codes", homo2),
                ("checkerboard with keypad-ordered top row", keyed_checkerboard_numpad_order)):
    zs = []; ws = []
    for _ in range(400):
        st = random.randrange(0, len(txt) - 400)
        ct = f(txt[st:st + 300])[:303]
        zs.append(z_of(ct)); ws.append(z_of(ct, 300, sweeps))
    both = sum(1 for a, b in zip(zs, ws) if a >= res["poster_z"] and b >= res["poster_sweep_z"])
    zs.sort(); ws.sort()
    res[name] = {"mean_z": round(sum(zs) / len(zs), 2), "max_z": round(zs[-1], 2),
                 "p99_z": round(zs[int(0.99 * len(zs))], 2),
                 "share_ge_poster": sum(z >= res["poster_z"] for z in zs) / len(zs),
                 "sweep_mean_z": round(sum(ws) / len(ws), 2), "sweep_max_z": round(ws[-1], 2),
                 "sweep_share_ge_poster": sum(z >= res["poster_sweep_z"] for z in ws) / len(ws),
                 "both_ge_poster": both / len(zs)}
    print(name, res[name], flush=True)
print("poster", res["poster_z"], res["poster_sweep_z"])
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "controls_z.json"), "w"), indent=1)
