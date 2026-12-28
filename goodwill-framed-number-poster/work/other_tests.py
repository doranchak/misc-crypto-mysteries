"""Remaining readings of the Goodwill poster digits, each with a control where one makes sense.

  A  A1Z26 run together (1-26, no separators): 5-gram beam search over every split; English controls.
  B  Phone keypad: multi-tap and T9 (predictive) with 1/0 as word breaks; null = shuffled digits.
  C  The whole poster as one big integer: primality; base-26/27 letters; bytes as ASCII.
  D  Famous constants: longest substring shared with the first 200,000 digits of pi, e, sqrt2, sqrt3, phi, ln2,
     against a shuffled-body baseline.
Run: /opt/homebrew/bin/python3.11 -I work/other_tests.py NGRAMS5 ENGLISH.txt WORDS(count_1w)
Writes results/other_tests.json (scores only; no candidate plaintexts).
"""
import sys, os, re, json, random, math, collections, string
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import ROWS, BODY, BODY_LINES

NGR, ENG, WORDS = sys.argv[1:4]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "other_tests.json")
G = np.fromfile(NGR, dtype=np.uint8)
assert G.size == 26 ** 5
ALPH = string.ascii_uppercase
random.seed(3)
res = {}

# ---------------- A: A1Z26 beam ----------------
P = [26 ** 4, 26 ** 3, 26 ** 2, 26, 1]


def a1z26_beam(s, B=3000):
    n = len(s)
    beams = [dict() for _ in range(n + 1)]
    beams[0][()] = (0.0, 0, None)   # last4 -> (score, nletters, backptr(pos,last4,letter))
    for i in range(n):
        if not beams[i]:
            continue
        items = sorted(beams[i].items(), key=lambda kv: -kv[1][0] / max(1, kv[1][1]))[:B]
        for last4, (sc, nl, _) in items:
            for L in (1, 2):
                if i + L > n:
                    continue
                tok = s[i:i + L]
                if tok[0] == "0":
                    continue
                v = int(tok)
                if not 1 <= v <= 26 or (L == 1 and False):
                    continue
                c = v - 1
                new = last4 + (c,)
                add = 0.0
                if len(new) == 5:
                    add = float(G[sum(a * b for a, b in zip(new, P))])
                nsc = sc + add
                key = new[-4:]
                cur = beams[i + L].get(key)
                if cur is None or nsc > cur[0]:
                    beams[i + L][key] = (nsc, nl + 1, (i, last4, c))
    # best at end
    best = max(beams[n].items(), key=lambda kv: kv[1][0] / max(1, kv[1][1] - 4))
    # backtrack
    letters = []
    pos, key = n, best[0]
    while pos > 0:
        sc, nl, bp = beams[pos][key]
        i, last4, c = bp
        letters.append(ALPH[c]); pos, key = i, last4[-4:] if len(last4) >= 4 else last4
    letters.reverse()
    sc, nl, _ = best[1]
    return sc / max(1, nl - 4), "".join(letters)


eng = re.sub(r"[^A-Z]", "", open(ENG, encoding="utf-8", errors="ignore").read().upper())
eng = eng[len(eng) // 10:]
ctrl = []
for k in range(8):
    st = random.randrange(0, len(eng) - 400)
    pt = ""; d = ""
    for ch in eng[st:]:
        t = str(ALPH.index(ch) + 1)
        if len(d) + len(t) > len(BODY):
            break
        d += t; pt += ch
    sc, rec = a1z26_beam(d)
    acc = sum(a == b for a, b in zip(rec, pt)) / len(pt) if len(rec) == len(pt) else None
    ctrl.append({"score_per_5gram": round(sc, 2), "letters": len(pt), "exact_split": len(rec) == len(pt), "acc": acc})
# Strict A1Z26 cannot parse the body at all: its only 0 follows a 6 ("...65560"), and 60 > 26.
BODY_NO0 = BODY.replace("0", "")          # so the rest can still be tested
sc_p, rec_p = a1z26_beam(BODY_NO0)
shuf = []
for _ in range(8):
    l = list(BODY_NO0); random.shuffle(l)
    shuf.append(round(a1z26_beam("".join(l))[0], 2))
res["A_a1z26"] = {"strict_parse_possible": False, "why": "the only 0 follows a 6 (60 > 26)", "controls": ctrl, "poster_score_per_5gram": round(sc_p, 2), "shuffled_poster": shuf,
                  "note": "score = mean AZdecrypt 5-gram byte per window along the best split (English text ~ high, gibberish ~ low)"}
print("A1Z26", json.dumps(res["A_a1z26"]), flush=True)

# ---------------- B: phone keypad ----------------
MT = {"2": "ABC", "3": "DEF", "4": "GHI", "5": "JKL", "6": "MNO", "7": "PQRS", "8": "TUV", "9": "WXYZ"}
# multi-tap: runs of one key = letter by run length (no pauses marked) -> letter frequencies
runs = re.findall(r"(\d)\1*", BODY)
runs = [m.group(0) for m in re.finditer(r"(\d)\1*", BODY)]
mt = collections.Counter()
for r in runs:
    if r[0] in MT:
        mt[MT[r[0]][(len(r) - 1) % len(MT[r[0]])]] += 1
    else:
        mt["(" + r[0] + ")"] += 1
res["B_multitap_letter_counts"] = dict(mt.most_common())
# T9: segments between 1/0 coverable by dictionary words
inv = {ch: k for k, v in MT.items() for ch in v}
words = {}
for line in open(WORDS):
    w, c = line.split()[:2]; w = w.upper()
    if (len(w) > 1 or w in ("A", "I")) and all(ch in inv for ch in w):
        words[w] = int(c)
codes = {}
for w, c in words.items():
    kk = "".join(inv[ch] for ch in w)
    if kk not in codes or c > words[codes[kk]]:
        codes[kk] = w


def coverable(seg):
    n = len(seg); ok = [False] * (n + 1); ok[0] = True
    for i in range(n):
        if ok[i]:
            for j in range(i + 1, min(n, i + 12) + 1):
                if seg[i:j] in codes:
                    ok[j] = True
    return ok[n]


def t9_stats(s):
    segs = [x for x in re.split(r"[01]", s) if x]
    whole = sum(x in codes for x in segs)
    cov = sum(coverable(x) for x in segs)
    return len(segs), whole, cov


o = t9_stats(BODY)
nulls = []
for _ in range(500):
    l = list(BODY); random.shuffle(l); nulls.append(t9_stats("".join(l)))
res["B_t9"] = {"segments": o[0], "segments_that_are_one_word": o[1], "segments_coverable_by_words": o[2],
               "shuffle_mean_one_word": round(sum(x[1] for x in nulls) / len(nulls), 2),
               "shuffle_mean_coverable": round(sum(x[2] for x in nulls) / len(nulls), 2),
               "p_one_word_ge": sum(x[1] >= o[1] for x in nulls) / len(nulls),
               "p_coverable_ge": sum(x[2] >= o[2] for x in nulls) / len(nulls),
               "segment_lengths": [len(x) for x in re.split(r"[01]", BODY) if x]}
print("T9", json.dumps({k: v for k, v in res["B_t9"].items() if k != "segment_lengths"}), flush=True)

# ---------------- C: big integer ----------------
import sympy
big_all = int("".join(ROWS))
big_body = int(BODY)
big_noNines = int("".join(ROWS[3:]))


def printable_share(n):
    b = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return round(sum(32 <= x < 127 for x in b) / len(b), 3), len(b)


def base_letters_score(n, base):
    digs = []
    while n:
        n, r = divmod(n, base); digs.append(r)
    digs.reverse()
    s = "".join(ALPH[d] if d < 26 else " " for d in digs)
    t = s.replace(" ", "")
    if len(t) < 5:
        return None, len(s)
    v = [G[sum(ALPH.index(t[i + k]) * P[k] for k in range(5))] for i in range(len(t) - 4)]
    return round(float(np.mean(v)), 2), len(s)


C = {}
for name, n in (("all 11 rows", big_all), ("8 non-nine rows", big_noNines), ("body (countdown column removed)", big_body)):
    C[name] = {"digits": len(str(n)), "probable_prime": bool(sympy.isprime(n)),
               "small_factors": [int(p) for p in sympy.primerange(2, 2000) if n % p == 0][:12],
               "bytes_printable_share": printable_share(n)[0],
               "base26_5gram_mean": base_letters_score(n, 26)[0], "base27_5gram_mean": base_letters_score(n, 27)[0]}
# English reference for the 5-gram mean
st = random.randrange(0, len(eng) - 300)
t = eng[st:st + 200]
C["english_5gram_mean_reference"] = round(float(np.mean([G[sum(ALPH.index(t[i + k]) * P[k] for k in range(5))] for i in range(len(t) - 4)])), 2)
rs = "".join(random.choice(ALPH) for _ in range(200))
C["random_letters_5gram_mean_reference"] = round(float(np.mean([G[sum(ALPH.index(rs[i + k]) * P[k] for k in range(5))] for i in range(len(rs) - 4)])), 2)
res["C_big_integer"] = C
print("BIG", json.dumps(C), flush=True)

# ---------------- D: constants ----------------
import mpmath
D = 200_000
mpmath.mp.dps = D + 10
consts = {"pi": lambda: mpmath.pi, "e": lambda: mpmath.e, "sqrt2": lambda: mpmath.sqrt(2), "sqrt3": lambda: mpmath.sqrt(3),
          "phi": lambda: mpmath.phi, "ln2": lambda: mpmath.log(2)}


def longest_shared(s, digits, maxL=14):
    best = 0
    for L in range(5, maxL + 1):
        subs = {digits[i:i + L] for i in range(len(digits) - L + 1)}
        if any(s[i:i + L] in subs for i in range(len(s) - L + 1)):
            best = L
        else:
            break
    return best


Dres = {}
for name, f in consts.items():
    ds = mpmath.nstr(+f(), D, strip_zeros=False).replace(".", "")
    lp = longest_shared(BODY, ds)
    l = list(BODY); random.shuffle(l)
    ls = longest_shared("".join(l), ds)
    Dres[name] = {"longest_shared_with_body": lp, "longest_shared_with_shuffled_body": ls,
                  "first_line_found": ds.find(BODY_LINES[0])}
    print("CONST", name, Dres[name], flush=True)
res["D_constants_first_200k_digits"] = Dres
json.dump(res, open(OUT, "w"), indent=1)
