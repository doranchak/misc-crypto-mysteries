"""Cribless homophonic solve of the 51-symbol Albany cipher with azsolve (AZdecrypt-style SA, 5-grams), plus
planted controls of the same length and symbol count.

usage: run_solver.py real   TRANSCRIPTION(JARL|MINE) RESTARTS ITERS TEMP
       run_solver.py control N RESTARTS ITERS TEMP [S=24] [seed]
       run_solver.py crib   TRANSCRIPTION RESTARTS ITERS TEMP      (39 known letters fixed; solver fills the name)
Accuracy is measured on the 39 FBI-decrypted positions (13..51) only.
Setup: cc -O3 -o work/azsolve work/azsolve.c -lm -lpthread
       gunzip -c ~/projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams/5-grams_english_jarlve_reddit_v1912.gz > en5.bin
       (26^5 bytes) and point ALBANY_LM at it.
Raw solver outputs go to results/solver/; summaries are printed (scores and accuracies, not plaintext dumps)."""
import os, sys, subprocess, random, re
HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(HERE, "..", "results", "solver")
os.makedirs(RES, exist_ok=True)
sys.path.insert(0, HERE)
from transcription import JARL, MINE, FBI
AZ = os.path.join(HERE, "azsolve")
LM = os.environ.get("ALBANY_LM", "/private/tmp/claude-501/s/698599058578/scratchpad/albany/lm/en5.bin")  # jarlve_reddit 5-grams
CORPUS = "/Users/doranchak/projects/github/misc-crypto-mysteries/random-email-i-received/work/en_corpus.txt"
KNOWN = FBI[12:]  # 39 letters

def to_ints(t):
    m = {}
    return [m.setdefault(c, len(m) + 1) for c in t]

def run(ints, tag, restarts, iters, temp, truth=None, extra=()):
    cf = os.path.join(RES, tag + ".cip"); open(cf, "w").write(" ".join(map(str, ints)) + "\n")
    of = os.path.join(RES, tag + ".out")
    cmd = [AZ, cf, LM, "-A", "26", "-n", "5", "-factor", "55.92", "-ew", "0.75", "-temp", str(temp),
           "-iters", str(iters), "-r", str(restarts), "-t", "12", "-q", "-out", of]
    if truth:
        tf = os.path.join(RES, tag + ".truth"); open(tf, "w").write(truth + "\n"); cmd += ["-truth", tf]
    cmd += list(extra)
    r = subprocess.run(cmd, capture_output=True, text=True)
    m = re.search(r"TRUTH score ([\d.]+)", r.stdout)
    tscore = float(m.group(1)) if m else None
    sols = []
    txt = open(of).read().split("RANK ")[1:]
    for blk in txt:
        sc = float(re.search(r"score ([\d.]+)", blk).group(1))
        pl = re.search(r"PLAIN (\S+)", blk).group(1).upper()
        sols.append((sc, pl))
    return tscore, sols

def acc(pl, ref, lo=0):
    return sum(a == b for a, b in zip(pl[lo:], ref[lo:])) / len(ref[lo:])

mode = sys.argv[1]
if mode in ("real", "crib"):
    T = {"JARL": JARL, "MINE": MINE}[sys.argv[2]]; R, I, TP = int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
    ints = to_ints(T)
    truth = "CONNIESHENLY" + KNOWN  # stand-in letter for glyph 7 only affects the TRUTH score slightly
    extra = []
    if mode == "crib":
        extra = sum((["-fix", f"{12+i}={c.lower()}"] for i, c in enumerate(KNOWN)), [])
    ts, sols = run(ints, f"{mode}_{sys.argv[2]}_t{int(TP)}", R, I, TP, truth, extra)
    accs = [acc(pl[12:], KNOWN) for _, pl in sols]
    print(f"{mode} {sys.argv[2]}: S={len(set(T))} L={len(T)} restarts={R} iters={I} temp={TP}")
    print(f"  truth-key score {ts}; best found {sols[0][0]:.2f}; best-score accuracy on known 39 = {accs[0]:.3f}")
    print(f"  restarts scoring >= truth: {sum(s >= ts for s, _ in sols)}/{R}; restarts with known-part accuracy >= 0.9: {sum(a >= 0.9 for a in accs)}/{R}")
    print(f"  accuracy distribution (sorted by score): {' '.join(f'{a:.2f}' for a in accs[:16])} ...")
    if mode == "crib":
        from collections import Counter
        c = Counter(pl[:12] for _, pl in sols)
        print("  name fills (top 5 by count):", c.most_common(5))
elif mode == "control":
    N, R, I, TP = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
    S = int(sys.argv[6]) if len(sys.argv) > 6 else 24
    rng = random.Random(int(sys.argv[7]) if len(sys.argv) > 7 else 7)
    txt = re.sub("[^A-Z]", "", open(CORPUS).read().upper())
    ok = 0; rows = []
    for k in range(N):
        off = rng.randrange(len(txt) - 60); pt = txt[off:off + 51]
        # homophonic key with exactly S distinct symbols: 1 per letter type, then split the most frequent letters
        types = sorted(set(pt), key=lambda c: -pt.count(c))
        homs = {c: 1 for c in types}; extra = S - len(types)
        i = 0
        while extra > 0 and i < 200:
            c = types[i % len(types)]
            if homs[c] < pt.count(c): homs[c] += 1; extra -= 1
            i += 1
        sym = {}; nxt = 1
        for c in types:
            sym[c] = list(range(nxt, nxt + homs[c])); nxt += homs[c]
        # every homophone used at least once, rest random
        pos = {c: [j for j, x in enumerate(pt) if x == c] for c in types}
        ints = [0] * 51
        for c in types:
            ps = pos[c][:]; rng.shuffle(ps)
            for j, p in enumerate(ps):
                ints[p] = sym[c][j] if j < len(sym[c]) else rng.choice(sym[c])
        ts, sols = run(ints, f"ctl_{k:02d}", R, I, TP, pt)
        a = acc(sols[0][1], pt)
        ok += a >= 0.9
        rows.append((a, ts, sols[0][0], len(set(ints))))
        print(f"  control {k:2d}: S={len(set(ints))} truth {ts:.1f} best {sols[0][0]:.1f} acc {a:.2f}", flush=True)
    print(f"controls solved (acc>=0.9): {ok}/{N}; mean acc {sum(r[0] for r in rows)/N:.3f}; "
          f"best-score >= truth-score in {sum(r[2] >= r[1] for r in rows)}/{N}")
