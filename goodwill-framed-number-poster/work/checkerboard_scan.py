"""Monome-dinome / straddling-checkerboard scan with an n-gram homophonic solver.

For every set R of 2 or 3 "row" digits and both orders (prefix: row digit first; suffix: row digit
second, parsed right to left), split the 303-digit body into code units and solve the unit sequence
as a substitution with AZdecrypt 5-grams (azsolve.c, a C port of AZdecrypt's solver core).
Controls: English of the same digit length enciphered with random keys, solved under their true R
and order, must come back readable.

Run: /opt/homebrew/bin/python3.11 -I work/checkerboard_scan.py SOLVER NGRAMS ENGLISH.txt OUTDIR
Writes OUTDIR/scan.json (scores only; plaintext guesses stay in OUTDIR/raw/).
"""
import sys, os, re, json, random, itertools, subprocess, string
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import BODY

SOLVER, NGR, ENG, OUT = sys.argv[1:5]
os.makedirs(os.path.join(OUT, "raw"), exist_ok=True)
ALPH = string.ascii_uppercase
random.seed(42)
ARGS = ["-n", "5", "-A", "26", "-factor", "55.91997216058192", "-ew", "0.75", "-temp", "550",
        "-iters", os.environ.get("ITERS", "1500000"), "-r", os.environ.get("RESTARTS", "6"), "-t", "6", "-q"]


def parse(s, R, suffix):
    if suffix:
        s = s[::-1]
    units, i = [], 0
    while i < len(s):
        if s[i] in R:
            if i + 1 >= len(s):
                break
            u = s[i] + s[i + 1]; i += 2
        else:
            u = s[i]; i += 1
        units.append(u[::-1] if suffix else u)
    if suffix:
        units.reverse()
    return units


def solve(units, tag, truth=None):
    ids = {u: (100 + int(u) if len(u) == 2 else int(u)) for u in set(units)}
    cf = os.path.join(OUT, "raw", tag + ".cip")
    with open(cf, "w") as f:
        f.write(" ".join(str(ids[u]) for u in units))
    cmd = [SOLVER, cf, NGR] + ARGS + ["-out", os.path.join(OUT, "raw", tag + ".out")]
    if truth:
        tf = os.path.join(OUT, "raw", tag + ".truth")
        open(tf, "w").write(truth)
        cmd += ["-truth", tf]
    p = subprocess.run(cmd, capture_output=True, text=True)
    best = None; accs = []; scores = []
    for line in p.stdout.splitlines():
        m = re.match(r"RANK (\d+) restart \d+ score ([\d.]+) acc (-?[\d.]+)", line)
        if m:
            scores.append(float(m.group(2))); accs.append(float(m.group(3)))
    return {"units": len(units), "symbols": len(ids), "best": max(scores), "scores": scores,
            "acc_best": accs[scores.index(max(scores))] if truth else None}


def encipher(pt, R, suffix):
    letters = list(ALPH); random.shuffle(letters)
    table = {}
    for d in "0123456789":
        if d not in R:
            table[letters.pop()] = d
    slots = [r + c for r in R for c in "0123456789"]; random.shuffle(slots)
    for L in letters:
        sl = slots.pop(); table[L] = sl[::-1] if suffix else sl
    return table


eng = open(ENG, encoding="utf-8", errors="ignore").read()
eng = re.sub(r"[^A-Z]", "", eng.upper()); eng = eng[len(eng) // 10:]
res = {"controls": [], "poster": []}

# ---- controls: 6 random configs, true parse ----
for k in range(int(os.environ.get("NCTRL", "6"))):
    nr = 2 if k % 2 == 0 else 3
    R = "".join(sorted(random.sample("0123456789", nr))); suffix = k % 4 >= 2
    st = random.randrange(0, len(eng) - 600)
    table = encipher(eng[st:st + 600], R, suffix)
    digits, pt = "", ""
    for c in eng[st:st + 600]:
        if len(digits) + len(table[c]) > len(BODY):
            break
        digits += table[c]; pt += c
    units = parse(digits, R, suffix)
    assert len(units) == len(pt), (len(units), len(pt))
    r = solve(units, f"ctrl{k}", truth=pt.lower())
    r.update({"R": R, "suffix": suffix})
    res["controls"].append(r)
    print("CTRL", k, R, "suffix" if suffix else "prefix", r["units"], r["symbols"], round(r["best"]), r["acc_best"], flush=True)

# ---- poster: all configs ----
for nr in (2, 3):
    for R in itertools.combinations("0123456789", nr):
        R = "".join(R)
        for suffix in (False, True):
            units = parse(BODY, R, suffix)
            r = solve(units, f"poster_{R}_{'suf' if suffix else 'pre'}")
            r.update({"R": R, "suffix": suffix})
            res["poster"].append(r)
            print("POSTER", R, "suffix" if suffix else "prefix", r["units"], r["symbols"], round(r["best"]), flush=True)
json.dump(res, open(os.path.join(OUT, "scan.json"), "w"), indent=1)
