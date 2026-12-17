"""Round 2 (2026-12-16): why round 1 missed the Caesar(+3) + 3-row column transposition
with 18 filler letters.  Prints numbers only (no candidate texts).

1. Index of coincidence of the message part, the filler part and the whole, with
   Monte-Carlo references (30-letter English, 30 English + 18 random letters).
2. Full-text 5-gram score of the true reading with the filler still in it, vs the
   noise floor that round 1 compared against.
3. Generalised search Caesar x "rows of W, read down" (W = 2..47, both directions,
   forward/reversed): rank of the true setting under the round-1 metric (whole-text
   mean) and under a null-tolerant metric (best 30-letter window), with null controls
   (random strings and shuffles of the ciphertext through the same search).
4. Round-1 layered pipeline re-run on the missing width (19): periodic p1..p8.
5. Keyboard geometry of the message part vs the filler part.
usage: python3.11 round2_why_missed.py -> results/round2_why_missed.txt
"""
import random, re, statistics, os
from collections import Counter
import numpy as np
import lm, periodic

A = lm.A
CT = lm.CT
N = len(CT)
OUT = []


def p(s=""):
    OUT.append(s); print(s, flush=True)


def shift(s, k):
    return "".join(A[(A.index(c) + k) % 26] for c in s)


def ic(s):
    c = Counter(s); n = len(s)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


# role of each ciphertext position (from round2_solution.py)
MSG_IDX = [i for i in range(N) if i % 19 < 10]
FIL_IDX = [i for i in range(N) if i % 19 >= 10]
msg_ct = "".join(CT[i] for i in MSG_IDX)
fil_ct = "".join(CT[i] for i in FIL_IDX)
s3 = shift(CT, -3)
truth = "".join(s3[r * 19 + c] for c in range(19) for r in range(3) if r * 19 + c < N)
message, filler = truth[:30], truth[30:]

# ---------------------------------------------------------------- 1. IC
p("== 1. index of coincidence ==")
p("whole ciphertext (48)      IC %.4f" % ic(CT))
p("message letters only (30)  IC %.4f" % ic(message))
p("filler letters only (18)   IC %.4f" % ic(filler))
cm, cf = Counter(message), Counter(filler)
shared = sorted(set(cm) & set(cf))
p("letters shared by message and filler: %s; cross pairs sum(a*b) = %d" %
  ("".join(shared), sum(cm[c] * cf[c] for c in shared)))
p("filler letters absent from the message: %s (%d of 18 filler letters)" %
  ("".join(sorted(set(cf) - set(cm))), sum(cf[c] for c in set(cf) - set(cm))))
src = open("../src/en_corpus_tibia469.txt").read()
rng = random.Random(1219)


def chunk(L):
    while True:
        i = rng.randrange(len(src) - 400)
        s = re.sub("[^A-Z]", "", src[i:i + 4 * L])[:L]
        if len(s) == L:
            return s


E30 = [chunk(30) for _ in range(20000)]
E48 = [chunk(48) for _ in range(20000)]
ic30 = np.array([ic(s) for s in E30])
ic48 = np.array([ic(s) for s in E48])
mix = np.array([ic(s + "".join(rng.choice(A) for _ in range(18))) for s in E30])
mixF = np.array([ic(s + filler) for s in E30])
p("English 48-letter chunks: mean IC %.4f; P(IC <= %.4f) = %.4f  (round-1 gate)" %
  (ic48.mean(), ic(CT), (ic48 <= ic(CT) + 1e-12).mean()))
p("English 30-letter chunks: mean IC %.4f; P(IC <= %.4f, the message's own IC) = %.4f" %
  (ic30.mean(), ic(message), (ic30 <= ic(message) + 1e-12).mean()))
p("30 English + 18 uniform random letters: mean IC %.4f; P(IC <= %.4f) = %.4f" %
  (mix.mean(), ic(CT), (mix <= ic(CT) + 1e-12).mean()))
p("30 English + this filler: mean IC %.4f; P(IC <= %.4f) = %.4f" %
  (mixF.mean(), ic(CT), (mixF <= ic(CT) + 1e-12).mean()))
p("this message + 18 uniform random letters: mean IC %.4f; P(IC <= %.4f) = %.4f" %
  (np.mean([ic(message + "".join(rng.choice(A) for _ in range(18))) for _ in range(20000)]), ic(CT),
   np.mean([ic(message + "".join(rng.choice(A) for _ in range(18))) <= ic(CT) + 1e-12 for _ in range(20000)])))

# ---------------------------------------------------------------- 2. 5-gram scores
p("")
p("== 2. 5-gram scores (round-1 scale: English 130-155, random ~26) ==")
p("true reading incl. filler (48)    %.1f" % lm.score(truth))
p("message only (30)                 %.1f" % lm.score(message))
p("Caesar -3 of the raw ciphertext   %.1f" % lm.score(s3))
ctl = [l.strip() for l in open("controls.txt") if l.strip()]
p("English controls (48), mean       %.1f" % np.mean([lm.score(s) for s in ctl]))


# ---------------------------------------------------------------- 3. generalised search
def perm_read_cols(n, w):
    """indices: text written in rows of w, read down the columns (short last row)."""
    return [r * w + c for c in range(w) for r in range((n + w - 1) // w) if r * w + c < n]


PERMS = []
for w in range(2, N):
    idx = perm_read_cols(N, w)
    inv = [0] * N
    for k, i in enumerate(idx):
        inv[i] = k
    PERMS.append((w, "rows-then-columns", np.array(idx)))
    PERMS.append((w, "columns-then-rows", np.array(inv)))


def win_scores(P):
    """P (M, L) -> (whole-text mean, best 30-letter-window mean) per row."""
    T = lm.table()
    idx = (((P[:, :-4] * 26 + P[:, 1:-3]) * 26 + P[:, 2:-2]) * 26 + P[:, 3:-1]) * 26 + P[:, 4:]
    g = T[idx].astype(np.float64)
    whole = g.mean(axis=1)
    k = 26                                   # 26 five-grams = 30 letters
    cs = np.cumsum(np.pad(g, ((0, 0), (1, 0))), axis=1)
    win = ((cs[:, k:] - cs[:, :-k]) / k).max(axis=1)
    return whole, win


def search(text):
    C = lm.toi(text)
    cands, labels = [], []
    for w, d, idx in PERMS:
        for rev in (False, True):
            t = C[idx][::-1] if rev else C[idx]
            for k in range(26):
                cands.append((t - k) % 26)
                labels.append((w, d, rev, k))
    whole, win = win_scores(np.array(cands))
    return whole, win, labels


whole, win, labels = search(CT)
true_lab = (19, "rows-then-columns", False, 3)
ti = labels.index(true_lab)
p("")
p("== 3. Caesar x column-read search, W=2..47, 2 directions, fwd/rev: %d candidates ==" % len(labels))
p("true setting (W=19, rows of 19 read down, shift -3): whole-text %.1f (rank %d), best-30-window %.1f (rank %d)" %
  (whole[ti], 1 + int((whole > whole[ti]).sum()), win[ti], 1 + int((win > win[ti]).sum())))
order = np.argsort(-whole)[:3]
p("top whole-text: " + "; ".join("W=%d %s rev=%s k=%d %.1f" % (labels[i] + (whole[i],)) for i in order))
order = np.argsort(-win)[:3]
p("top window:     " + "; ".join("W=%d %s rev=%s k=%d %.1f" % (labels[i] + (win[i],)) for i in order))
divisor_widths = {2, 3, 4, 6, 8, 12, 16, 24}
mask = np.array([l[0] in divisor_widths for l in labels])
p("restricted to round-1 widths (divisors of 48): best whole %.1f, best window %.1f" %
  (whole[mask].max(), win[mask].max()))
# null controls
nr = random.Random(7)
mx_rand_w, mx_rand_v, mx_sh_w, mx_sh_v = [], [], [], []
for t in range(150):
    s = "".join(nr.choice(A) for _ in range(N))
    a, b, _ = search(s); mx_rand_w.append(a.max()); mx_rand_v.append(b.max())
    L = list(CT); nr.shuffle(L)
    a, b, _ = search("".join(L)); mx_sh_w.append(a.max()); mx_sh_v.append(b.max())
p("null: max over the same search on 150 random strings: whole %.1f-%.1f (mean %.1f), window %.1f-%.1f (mean %.1f)" %
  (min(mx_rand_w), max(mx_rand_w), np.mean(mx_rand_w), min(mx_rand_v), max(mx_rand_v), np.mean(mx_rand_v)))
p("null: 150 shuffles of the ciphertext:                    whole %.1f-%.1f (mean %.1f), window %.1f-%.1f (mean %.1f)" %
  (min(mx_sh_w), max(mx_sh_w), np.mean(mx_sh_w), min(mx_sh_v), max(mx_sh_v), np.mean(mx_sh_v)))

# ---------------------------------------------------------------- 4. round-1 layered pipeline at W=19
p("")
p("== 4. round-1 layered pipeline (periodic solver, best over periods) on the missing W=19 read ==")
v19 = "".join(CT[i] for i in perm_read_cols(N, 19))
for fam in ["vig"]:
    for per in range(1, 9):
        sc, k, _ = periodic.solve(fam, v19, per, restarts=8, rng=random.Random(per))
        p("  vig p%d: best %.1f key %s" % (per, sc, k))
p("  (round-1 identity/divisor variants reached 95.7-112.3 at p7-8 on noise alone)")

# ---------------------------------------------------------------- 5. keyboard
rows = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]
off = [0.0, 0.25, 0.75]
pos = {c: (x + off[r], r) for r, row in enumerate(rows) for x, c in enumerate(row)}


def mkd(s):
    return np.mean([np.hypot(pos[a][0] - pos[b][0], pos[a][1] - pos[b][1]) for a, b in zip(s, s[1:])])


segs_ct = [CT[10:19], CT[29:38]]
segs_pt = [s3[10:19], s3[29:38]]
p("")
p("== 5. QWERTY mean distance between consecutive keys (random letters ~3.26) ==")
p("ciphertext message segments: %.2f   filler segments (as sent): %.2f   filler before the shift: %.2f" % (
  np.mean([mkd(CT[a:b]) for a, b in [(0, 10), (19, 29), (38, 48)]]),
  np.mean([mkd(s) for s in segs_ct]), np.mean([mkd(s) for s in segs_pt])))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "round2_why_missed.txt"), "w").write("\n".join(OUT) + "\n")
