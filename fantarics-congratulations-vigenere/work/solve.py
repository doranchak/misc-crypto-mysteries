#!/usr/bin/env python3
"""Solve u/Fantarics' "Need help decoding" (r/Cipher 15lv6nf, r/Decoders 15lv8ty).

Standard library only.  Run from anywhere:  python3 -I work/solve.py
Reads  ../src/posts.json  (Arctic Shift export of both posts)
Writes ../results/solution.json, ../results/plaintext_<id>.txt
Prints keys and scores only (the plaintext is printed once, after it reads as English).
"""
import json, math, os, random, re, string

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "src", "posts.json")
RES = os.path.join(ROOT, "results")
os.makedirs(RES, exist_ok=True)

A = string.ascii_lowercase
FILLER_RE = re.compile(r"[a-z]{3}94578221[a-z]-122\.130735")

# English letter frequencies (percent), standard table
EN = dict(zip(A, [8.167, 1.492, 2.782, 4.253, 12.702, 2.228, 2.015, 6.094, 6.966, 0.153,
                  0.772, 4.025, 2.406, 6.749, 7.507, 1.929, 0.095, 5.987, 6.327, 9.056,
                  2.758, 0.978, 2.360, 0.150, 1.974, 0.074]))
LOGP = {c: math.log(v / 100) for c, v in EN.items()}

posts = {p["id"]: p for p in json.load(open(SRC))["data"]}
full = posts["15lv8ty"]["selftext"]      # r/Decoders: the complete message
short = posts["15lv6nf"]["selftext"]     # r/Cipher: first half only


def letter_stream(text):
    """(index in stream, char, is_filler) for every letter, counting letters only."""
    filler_spans = [m.span() for m in FILLER_RE.finditer(text)]
    in_filler = lambda i: any(a <= i < b for a, b in filler_spans)
    out, k = [], 0
    for i, ch in enumerate(text):
        if ch.isalpha():
            out.append((k, ch.lower(), in_filler(i)))
            k += 1
    return out


S = letter_stream(full)
print(f"r/Decoders post: {len(full)} chars, {len(S)} letters, "
      f"{sum(1 for _, _, f in S if f)} of them inside the coordinate-like filler")
norm = lambda t: re.sub(r"\s+", " ", t).strip()
print(f"r/Cipher post:   {len(short)} chars; is it a prefix of the r/Decoders text "
      f"(ignoring whitespace)? {norm(full).startswith(norm(short))}")

# ---- 1. Kasiski on the filler -------------------------------------------------
print("\n1. Filler blocks  <3 letters>94578221<letter>-122.130735")
filler_quads = []
for m in FILLER_RE.finditer(full):
    before = sum(1 for ch in full[:m.start()] if ch.isalpha())
    quad = "".join(ch for ch in m.group() if ch.isalpha())
    filler_quads.append((before, quad))
print(f"   {len(filler_quads)} filler blocks; distinct ciphertext letter-quads: "
      f"{sorted(set(q for _, q in filler_quads))}")
by_mod = {}
consistent = True
for p, q in filler_quads:
    if by_mod.setdefault(p % 12, q) != q:
        consistent = False
print(f"   quad is a function of (letter index mod 12): {consistent}  -> {by_mod}")
for per in (4, 6, 8, 24):
    d = {}
    ok = all(d.setdefault(p % per, q) == q for p, q in filler_quads)
    print(f"   same test with mod {per}: {ok}")

# ---- 2. Index of coincidence by period (prose letters only) -------------------
def ic(letters):
    n = len(letters)
    if n < 2:
        return 0.0
    c = [letters.count(x) for x in set(letters)]
    return sum(v * (v - 1) for v in c) / (n * (n - 1))


def ic_profile(stream, maxp=30):
    prose = [(k, ch) for k, ch, f in stream if not f]
    prof = {}
    for per in range(1, maxp + 1):
        cols = [[ch for k, ch in prose if k % per == j] for j in range(per)]
        prof[per] = sum(ic(c) for c in cols) / per
    return prof


prof = ic_profile(S)
print("\n2. Mean column IC of the prose letters (filler excluded), by period")
print("   " + "  ".join(f"{p}:{v:.3f}" for p, v in prof.items()))
best_p = max(prof, key=prof.get)
print(f"   highest: period {best_p} ({prof[best_p]:.3f}); English ~0.066, random ~0.038")
random.seed(1)
ctrl12, ctrlmax = [], []
for _ in range(50):
    letters = [ch for _, ch, f in S if not f]      # shuffle prose letters among prose positions
    random.shuffle(letters)
    it = iter(letters)
    sh = [(k, ch if f else next(it), f) for k, ch, f in S]
    pr = ic_profile(sh, 15)
    ctrl12.append(pr[12])
    ctrlmax.append(max(pr.values()))
q = lambda v: f"min {min(v):.3f} / median {sorted(v)[len(v)//2]:.3f} / max {max(v):.3f}"
print(f"   null control, prose letters shuffled (50 runs): IC at period 12 {q(ctrl12)}")
print(f"   null control, best IC over periods 1-15: {q(ctrlmax)}  (real text: {max(prof[p] for p in range(1, 16)):.3f} at 12)")
print("   (columns hold only ~18 prose letters, so IC alone is weak evidence; the filler repeats in step 1 are decisive)")

# ---- 3. Key recovery: per column, maximise English unigram log-likelihood ------
PER = 12
prose = [(k, ch) for k, ch, f in S if not f]
key_shifts = []
print("\n3. Per-column shift (prose letters only), best vs runner-up log-likelihood")
for j in range(PER):
    col = [ch for k, ch in prose if k % PER == j]
    scores = sorted(((sum(LOGP[A[(A.index(c) - s) % 26]] for c in col), s) for s in range(26)), reverse=True)
    key_shifts.append(scores[0][1])
    print(f"   col {j:2d}: n={len(col):3d}  shift {scores[0][1]:2d} ({A[scores[0][1]]})  "
          f"LL {scores[0][0]:8.1f}   runner-up {A[scores[1][1]]} {scores[1][0]:8.1f}")
uni_key = "".join(A[s] for s in key_shifts)
print(f"   unigram-only key: {uni_key.upper()}  (some columns hold only 17-19 letters, so expect a few wrong)")

# 3b. refine with word scores: coordinate ascent over the 12 shifts, scoring every
# decrypted prose word by log P(word) from Norvig's count_1w (unknown words penalised)
WF = {}
for line in open(os.path.join(HERE, "count_1w_top50k.txt")):
    w, c = line.split()
    WF[w] = int(c)
TOT = sum(WF.values())
UNK = math.log(1 / TOT) - 6


def word_score(shifts):
    sc, words = 0.0, []
    cur = []
    k = 0
    for ch in full:
        if ch.isalpha():
            cur.append((k, ch))
            k += 1
        else:
            if cur:
                words.append(cur)
            cur = []
    if cur:
        words.append(cur)
    for w in words:
        if any(kk in FILLER_K for kk, _ in w):
            continue
        txt = "".join(A[(A.index(c) - shifts[kk % PER]) % 26] for kk, c in w)
        sc += math.log(WF[txt] / TOT) if txt in WF else UNK * len(txt) / 4
    return sc


FILLER_K = {k for k, _, f in S if f}
cur_key = list(key_shifts)
best = word_score(cur_key)
print(f"   word score of the unigram key: {best:.1f}")
for sweep in range(4):
    changed = False
    for j in range(PER):
        for s_ in range(26):
            trial = cur_key[:j] + [s_] + cur_key[j + 1:]
            sc = word_score(trial)
            if sc > best + 1e-9:
                best, cur_key, changed = sc, trial, True
    print(f"   sweep {sweep + 1}: word score {best:.1f}  key {''.join(A[x] for x in cur_key).upper()}")
    if not changed:
        break
key_shifts = cur_key
# null control for the word score: best word score reachable on 5 random keys after the same ascent
random.seed(2)
nulls = []
for _ in range(5):
    kk = [random.randrange(26) for _ in range(PER)]
    b = word_score(kk)
    for sweep in range(3):
        for j in range(PER):
            for s_ in range(26):
                t = kk[:j] + [s_] + kk[j + 1:]
                sc = word_score(t)
                if sc > b:
                    b, kk = sc, t
    nulls.append(b)
print(f"   restarts from 5 random keys end at word scores {', '.join(f'{v:.1f}' for v in nulls)}")
key_std = "".join(A[s] for s in key_shifts)
key_a1 = "".join(A[(s - 1) % 26] for s in key_shifts)
print(f"   standard Vigenere key (A=0): {key_std.upper()}")
print(f"   same shifts read with A=1:  {key_a1.upper()}")


def crypt(text, shifts, sign, count="letters"):
    out, k = [], 0
    for ch in text:
        if ch.isalpha():
            s = shifts[k % len(shifts)]
            base = 97 if ch.islower() else 65
            out.append(chr((ord(ch) - base + sign * s) % 26 + base))
            k += 1
        else:
            out.append(ch)
            if count == "all":
                k += 1
    return "".join(out)


pt_full = crypt(full, key_shifts, -1)
pt_short = crypt(short, key_shifts, -1)

# ---- 4. Checks -------------------------------------------------------------
print("\n4. Checks")
print(f"   round trip r/Decoders: {crypt(pt_full, key_shifts, +1) == full}")
print(f"   round trip r/Cipher:   {crypt(pt_short, key_shifts, +1) == short}")
fill_pt = sorted(set(m.group() for m in FILLER_RE.finditer(pt_full)))
print(f"   distinct decrypted filler blocks: {fill_pt}")
counts = [len(FILLER_RE.findall(line)) for line in full.split("\n") if FILLER_RE.search(line)]
print(f"   filler blocks per line (r/Decoders): {counts}")
# key period 12 vs filler period 4: lcm = 12 -> ciphertext filler repeats every 3 blocks
print(f"   lcm(4 letters per filler, key 12) = {12} letters = 3 filler blocks (matches the posted triples)")
# counting every character instead of letters only
def prose_word_hits(text):
    ws = [w for l in text.split("\n") if l.strip() and not FILLER_RE.search(l) for w in re.findall(r"[a-z]+", l)]
    return sum(w in WF for w in ws), len(ws)
alt = crypt(full, key_shifts, -1, count="all")
h1, n1 = prose_word_hits(pt_full)
h2, n2 = prose_word_hits(alt)
print(f"   prose words found in the word list: letters-only counting {h1}/{n1}; "
      f"if every character advanced the key {h2}/{n2}")
crib = "congratulations"
ks = [(A.index(c) - A.index(p)) % 26 for c, p in zip(full[:15], crib)]
print(f"   crib 'congratulations' on the first 15 letters gives shifts {''.join(A[s] for s in ks).upper()} "
      f"(positions 13-15 repeat 1-3 -> period 12)")

# ---- 5. Output -------------------------------------------------------------
open(os.path.join(RES, "plaintext_15lv8ty.txt"), "w").write(pt_full + "\n")
open(os.path.join(RES, "plaintext_15lv6nf.txt"), "w").write(pt_short + "\n")
prose_lines = [l.strip() for l in pt_full.split("\n") if l.strip() and not FILLER_RE.search(l)]
print("\n5. Plaintext (prose lines; filler lines decrypt to the block shown above):")
for l in prose_lines:
    print("   " + l)
json.dump({
    "posts": {"15lv6nf": "https://www.reddit.com/r/Cipher/comments/15lv6nf/need_help_decoding/",
              "15lv8ty": "https://www.reddit.com/r/Decoders/comments/15lv8ty/need_help_decoding/"},
    "cipher": "Vigenere, period 12, letters only advance the key, case/punctuation/digits pass through",
    "key_unigram_only": uni_key.upper(),
    "key_standard_A0": key_std.upper(),
    "word_score_final": round(best, 1),
    "word_score_random_restarts": [round(v, 1) for v in nulls],
    "key_as_word_A1": key_a1.upper(),
    "shifts": key_shifts,
    "ic_by_period": {str(p): round(v, 4) for p, v in prof.items()},
    "ic_null_control_period12": [round(v, 4) for v in ctrl12],
    "ic_null_control_best_1_15": [round(v, 4) for v in ctrlmax],
    "filler_plaintext": fill_pt,
    "filler_blocks_per_line": counts,
    "plaintext_prose_lines": prose_lines,
    "round_trip_ok": crypt(pt_full, key_shifts, +1) == full and crypt(pt_short, key_shifts, +1) == short,
}, open(os.path.join(RES, "solution.json"), "w"), indent=1)
print("\nwrote results/solution.json, results/plaintext_15lv8ty.txt, results/plaintext_15lv6nf.txt")
