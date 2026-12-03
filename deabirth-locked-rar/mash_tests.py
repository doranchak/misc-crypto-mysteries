"""Is the look-alike-letter block (lines 3-5) a cipher or keyboard mashing?

1. Monoalphabetic-substitution solver (simulated annealing, English quadgrams)
   on the folded text, against a planted control (an English passage of the
   same length, mono-enciphered) and a shuffled null.
2. QWERTY geometry: mean distance between consecutive keys, versus English
   passages of the same length and versus shuffles of the same keys.

Run: /opt/homebrew/bin/python3.11 -I mash_tests.py   (needs analysis.json)
"""
import json, math, os, random, re
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
A = json.load(open(os.path.join(HERE, "analysis.json")))
CORPUS = os.path.join(ROOT, "tibia-469-language", "work", "en_corpus.txt")

text = re.sub(r"[^A-Z]", "", open(CORPUS).read().upper())
idx = (np.frombuffer(text.encode(), dtype=np.uint8) - 65).astype(np.int64)
q = np.zeros(26 ** 4)
np.add.at(q, ((idx[:-3] * 26 + idx[1:-2]) * 26 + idx[2:-1]) * 26 + idx[3:], 1)
Q = np.log((q + 0.5) / (q.sum() + 0.5 * 26 ** 4))


def score(arr):
    if len(arr) < 4:
        return 0.0
    return float(Q[((arr[:-3] * 26 + arr[1:-2]) * 26 + arr[2:-1]) * 26 + arr[3:]].sum())


def solve(cipher, iters=60000, restarts=30, seed=0):
    """cipher: list of symbols (any hashable). Returns best per-quadgram score."""
    rng = random.Random(seed)
    syms = sorted(set(cipher), key=str)
    pos = {s: i for i, s in enumerate(syms)}
    c = np.array([pos[s] for s in cipher])
    best_all, best_txt = -1e9, ""
    for r in range(restarts):
        key = list(range(26)); rng.shuffle(key)
        key = np.array(key[:len(syms)] if len(syms) <= 26 else key)
        cur = score(key[c]); best = cur; bk = key.copy()
        T0 = 2.0
        for it in range(iters):
            T = T0 * (1 - it / iters) + 0.01
            k2 = key.copy()
            i = rng.randrange(len(syms))
            if rng.random() < 0.5:
                j = rng.randrange(len(syms)); k2[i], k2[j] = k2[j], k2[i]
            else:   # map symbol to an unused letter
                used = set(k2.tolist()); free = [x for x in range(26) if x not in used]
                if not free:
                    continue
                k2[i] = rng.choice(free)
            s2 = score(k2[c])
            if s2 > cur or rng.random() < math.exp((s2 - cur) / T):
                key, cur = k2, s2
                if cur > best:
                    best, bk = cur, key.copy()
        if best > best_all:
            best_all = best
            best_txt = "".join(chr(65 + x) for x in bk[c])
    n = max(1, len(cipher) - 3)
    return best_all / n, best_txt


mash = "".join(A["mash_plain"])
symbols = [ch for ch in mash if ch != " "]
print("mash symbols", len(symbols), "distinct", len(set(symbols)))

res = {}
s, t = solve(symbols, seed=1)
res["mash"] = {"per_quad": s, "best_text": t}
print("mash      %.3f  %s" % (s, t))

rng = random.Random(7)
nulls = []
for k in range(5):
    sh = symbols[:]; rng.shuffle(sh)
    s2, _ = solve(sh, seed=10 + k)
    nulls.append(s2)
res["shuffled_nulls"] = nulls
print("nulls    ", ["%.3f" % x for x in nulls])


# planted controls: English passages of equal length, mono-enciphered
controls = []
for k in range(3):
    start = rng.randrange(0, len(text) - 1000)
    plain = text[start:start + len(symbols)]
    perm = list(range(26)); rng.shuffle(perm)
    ciph = [perm[ord(ch) - 65] for ch in plain]
    s3, t3 = solve(ciph, seed=20 + k)
    hits = sum(a == b for a, b in zip(plain, t3)) / len(plain)
    controls.append({"per_quad": s3, "plain": plain, "recovered": t3, "char_acc": hits})
    print("control  %.3f  acc %.2f  %s" % (s3, hits, t3[:60]))
res["controls"] = controls
res["english_true_per_quad"] = [score((np.frombuffer(c["plain"].encode(), np.uint8) - 65).astype(np.int64)) / (len(symbols) - 3) for c in controls]

# ---------------------------------------------------------------- keyboard geometry
ROWS = ["1234567890-=", "qwertyuiop[]", "asdfghjkl;'", "zxcvbnm,./"]
OFF = [0.0, 0.5, 0.75, 1.25]
KEYPOS = {}
for r, (row, off) in enumerate(zip(ROWS, OFF)):
    for c, ch in enumerate(row):
        KEYPOS[ch] = (c + off, float(r))


def mean_step(seq):
    d = []
    for a, b in zip(seq, seq[1:]):
        if a in KEYPOS and b in KEYPOS:
            (x1, y1), (x2, y2) = KEYPOS[a], KEYPOS[b]
            d.append(math.hypot(x1 - x2, y1 - y2))
    return sum(d) / len(d)


def hand(ch):
    x, _ = KEYPOS[ch]
    return "L" if x < 5.0 else "R"


def alternation(seq):
    s = [ch for ch in seq if ch in KEYPOS]
    return sum(hand(a) != hand(b) for a, b in zip(s, s[1:])) / (len(s) - 1)


mash_keys = [ch for ch in mash.lower() if ch in KEYPOS]
geo = {"mash_step": mean_step(mash_keys), "mash_alt": alternation(mash_keys)}
sh_steps, en_steps, en_alt, en_home = [], [], [], []
for k in range(2000):
    sh = mash_keys[:]; rng.shuffle(sh); sh_steps.append(mean_step(sh))
for k in range(2000):
    start = rng.randrange(0, len(text) - 1000)
    seg = [ch for ch in text[start:start + len(mash_keys)].lower()]
    en_steps.append(mean_step(seg)); en_alt.append(alternation(seg))
    en_home.append(sum(ch in "asdfghjkl;" for ch in seg) / len(seg))
sh_steps.sort(); en_steps.sort(); en_alt.sort(); en_home.sort()
geo.update({
    "shuffle_step_mean": sum(sh_steps) / len(sh_steps),
    "shuffle_step_p_le": sum(x <= geo["mash_step"] for x in sh_steps) / len(sh_steps),
    "english_step_mean": sum(en_steps) / len(en_steps),
    "english_step_p_le": sum(x <= geo["mash_step"] for x in en_steps) / len(en_steps),
    "english_alt_mean": sum(en_alt) / len(en_alt),
    "mash_home": sum(ch in "asdfghjkl;" for ch in mash_keys) / len(mash_keys),
    "english_home_p99": en_home[int(0.99 * len(en_home))],
    "english_home_mean": sum(en_home) / len(en_home),
})
res["geometry"] = geo
print(json.dumps(geo, indent=1))
json.dump(res, open(os.path.join(HERE, "mash_tests.json"), "w"), indent=1)
