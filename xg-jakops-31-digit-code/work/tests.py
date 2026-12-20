"""Systematic decoding tests for JAKOPS's 31-digit Instagram comment.

Run:  /opt/homebrew/bin/python3.11 -I work/tests.py <report_dir>
Writes results/tests.txt (summary) and results/*.txt detail files.
Prints only summaries/scores, never long lists of raw candidate strings.
"""
import sys, os, math, string, itertools, json
from collections import Counter

R = sys.argv[1]
S = "3010283477292919182827789190318"
OUT = open(os.path.join(R, "results", "tests.txt"), "w", encoding="utf-8")


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    OUT.write(s + "\n")


# ---------------------------------------------------------------- word list
words = {}
for line in open(os.path.join(R, "work", "data", "count_1w_top50k.txt")):
    w, c = line.split()
    words[w.upper()] = int(c)
TOT = sum(words.values())
WLP = {w: math.log10(c / TOT) for w, c in words.items() if len(w) > 1 or w in ("A", "I")}
MAXW = max(len(w) for w in WLP)


def best_seg(text):
    """Best word segmentation of a letter string; unknown letters cost -10 each.
    Returns (score per letter, fraction of letters covered by real words of length>=3)."""
    n = len(text)
    best = [(-1e9, 0, None)] * (n + 1)
    best[0] = (0.0, 0, None)
    for i in range(n):
        if best[i][0] <= -1e9:
            continue
        sc, cov, _ = best[i]
        # unknown single letter
        if sc - 10 > best[i + 1][0]:
            best[i + 1] = (sc - 10, cov, (i, None))
        for j in range(i + 1, min(n, i + MAXW) + 1):
            w = text[i:j]
            if w in WLP:
                ns = sc + WLP[w]
                nc = cov + (len(w) if len(w) >= 3 else 0)
                if ns > best[j][0]:
                    best[j] = (ns, nc, (i, w))
    sc, cov, _ = best[n]
    return sc / max(n, 1), cov / max(n, 1)


# ---------------------------------------------------------------- 0. statistics
c = Counter(S)
log("=== 0. Statistics")
log("length", len(S), "digit counts", dict(sorted(c.items())), "missing", [d for d in "0123456789" if d not in c])
# probability that some two digits are both absent from 31 uniform random digits (inclusion-exclusion)
p_two = sum((-1) ** (k) * math.comb(10, k) * math.comb(k, 2) * ((10 - k) / 10) ** 31 for k in range(2, 11))
log("P(at least two digits absent | 31 uniform random digits) = %.4f" % p_two)
log("digit sum", sum(map(int, S)), "| reversed", S[::-1], "| palindrome?", S == S[::-1])
import sympy
log("factorisation", sympy.factorint(int(S)))

# ---------------------------------------------------------------- 1. A1Z26 segmentations
log("\n=== 1. A1Z26 (1-26) — every segmentation, 0 only inside 10/20 or as a word space")
# enumerate all segmentations into tokens 1..26 or '0' (space) and score with the word model
memo = {}


def segs(i):
    if i == len(S):
        return [[]]
    if i in memo:
        return memo[i]
    res = []
    d = S[i]
    if d == "0":
        res += [[" "] + r for r in segs(i + 1)]
    else:
        res += [[chr(64 + int(d))] + r for r in segs(i + 1)]
        if i + 1 < len(S):
            v = int(S[i:i + 2])
            if 10 <= v <= 26:
                res += [[chr(64 + v)] + r for r in segs(i + 2)]
    memo[i] = res
    return res


allsegs = segs(0)
scored = []
for sg in allsegs:
    t = "".join(sg)
    parts = [p for p in t.split(" ") if p]
    tot = 0
    cov = 0
    L = 0
    for p in parts:
        s_, c_ = best_seg(p)
        tot += s_ * len(p)
        cov += c_ * len(p)
        L += len(p)
    scored.append((tot / L, cov / L, t))
scored.sort(reverse=True)
log("segmentations:", len(allsegs), "| best per-letter word score %.2f, word coverage %.2f" % scored[0][:2])
with open(os.path.join(R, "results", "a1z26_top.txt"), "w") as f:
    for s_, c_, t in scored[:40]:
        f.write("%.3f %.2f %s\n" % (s_, c_, t))

# ---------------------------------------------------------------- 2. T9 / multi-tap
log("\n=== 2. Phone keypad")
T9 = {"2": "ABC", "3": "DEF", "4": "GHI", "5": "JKL", "6": "MNO", "7": "PQRS", "8": "TUV", "9": "WXYZ"}
inv = {ch: k for k, v in T9.items() for ch in v}
t9words = {}
for w in WLP:
    if all(ch in inv for ch in w):
        t9words.setdefault("".join(inv[ch] for ch in w), []).append(w)
chunks = [x for x in S.replace("1", "0").split("0") if x]
log("T9 chunks (0 and 1 as separators):", chunks)
for ch in chunks:
    n = len(ch)
    # best cover of chunk by T9 words
    best = [None] * (n + 1)
    best[0] = (0, [])
    for i in range(n):
        if best[i] is None:
            continue
        for j in range(i + 1, n + 1):
            k = ch[i:j]
            if k in t9words:
                cand = (best[i][0] + (len(k) if len(k) >= 3 else 0), best[i][1] + [k])
                if best[j] is None or cand[0] > best[j][0]:
                    best[j] = cand
    log("  chunk %-22s exact T9-word cover: %s" % (ch, "yes" if best[n] else "no"))
log("Multi-tap: keys 5 (JKL) and 6 (MNO) never pressed -> no J,K,L,M,N,O anywhere; English impossible")

# ---------------------------------------------------------------- 3. Pokebell
log("\n=== 3. Japanese pokebell 2-digit table (row = consonant line, column = vowel/Latin)")
kana = ["わをん゛゜", "あいうえお", "かきくけこ", "さしすせそ", "たちつてと", "なにぬねの", "はひふへほ", "まみむめも", "や(ゆ)よ", "らりるれろ"]
# columns 6-0; ▣ = pager pictogram (clock / phone / cup etc., varies by model)
latin = {1: "ABCDE", 2: "FGHIJ", 3: "KLMNO", 4: "PQRST", 5: "UVWXY", 6: "Z?!-/", 7: "¥&▣▣▣", 8: "*#␣♥▣", 9: "12345", 0: "67890"}


def pokebell(a, b):
    a, b = int(a), int(b)
    if b in (1, 2, 3, 4, 5):
        return kana[a][b - 1]
    return latin[a][[6, 7, 8, 9, 0].index(b)]


for off in (0, 1):
    s = S[off:]
    pairs = [s[i:i + 2] for i in range(0, len(s) - 1, 2)]
    out = "".join(pokebell(p[0], p[1]) for p in pairs)
    log("  offset %d: %s  (left over: %r)" % (off, out, (S[:off], s[2 * len(pairs):])))

# ---------------------------------------------------------------- 4. CJK code tables
log("\n=== 4. CJK code tables (4-digit groups)")
tele = {"kMainlandTelegraph": {}, "kTaiwanTelegraph": {}}
for line in open(os.path.join(R, "work", "data", "unihan_telegraph.txt"), encoding="utf-8"):
    cp, field, val = line.rstrip("\n").split("\t")
    tele[field].setdefault(val, chr(int(cp[2:], 16)))
variants = {"start 0 (3010 2834 ...)": S, "leading 0 restored (0301 0283 ...)": "0" + S}
for name, s in variants.items():
    groups = [s[i:i + 4] for i in range(0, len(s), 4)]
    log("  groups", name, groups)
    for field in tele:
        log("    %-19s %s" % (field, " ".join(tele[field].get(g, "·") for g in groups if len(g) == 4)))
    # quwei / kuten: row = first 2 digits, cell = last 2 digits
    for enc in ("gb2312", "euc_jp", "euc_kr"):
        outc = []
        for g in groups:
            if len(g) < 4:
                continue
            r_, c_ = int(g[:2]), int(g[2:])
            if 1 <= r_ <= 94 and 1 <= c_ <= 94:
                try:
                    outc.append(bytes([r_ + 0xA0, c_ + 0xA0]).decode(enc))
                except Exception:
                    outc.append("·")
            else:
                outc.append("×")
        log("    %-19s %s" % (enc + " row/cell", " ".join(outc)))

# ---------------------------------------------------------------- 5. base conversions
log("\n=== 5. The whole number in other bases / as bytes")
N = int(S)
alph = string.digits + string.ascii_uppercase + string.ascii_lowercase
best = []
for b in range(2, 63):
    x, dig = N, []
    while x:
        dig.append(x % b)
        x //= b
    dig = dig[::-1]
    for name, mp in (("0-9A-Za-z", lambda d: alph[d]),
                     ("A=0", lambda d: chr(65 + d) if d < 26 else "?"),
                     ("A=1,0=space", lambda d: " " if d == 0 else (chr(64 + d) if d <= 26 else "?"))):
        t = "".join(mp(d) for d in dig)
        letters = "".join(ch for ch in t.upper() if ch.isalpha())
        if b >= 26 and len(letters) >= 6 and "?" not in t:
            sc, cov = best_seg(letters)
            best.append((sc, cov, b, name))
best.sort(reverse=True)
log("  best base/letter mappings by word score:", [("base %d %s" % (b, nm), round(sc, 2), round(cv, 2)) for sc, cv, b, nm in best[:5]])
for order in ("big", "little"):
    bs = N.to_bytes((N.bit_length() + 7) // 8, order)
    log("  bytes (%s-endian): %s  printable ASCII: %d/%d" % (order, bs.hex(), sum(32 <= x < 127 for x in bs), len(bs)))

# ---------------------------------------------------------------- 6. calculator (upside-down) spelling
log("\n=== 6. Upside-down calculator spelling (0=O 1=I 2=Z 3=E 4=h 7=L 8=B 9=G)")
calc = {"0": "O", "1": "I", "2": "Z", "3": "E", "4": "H", "5": "S", "6": "G", "7": "L", "8": "B", "9": "G"}
for name, s in (("as written", S), ("rotated 180° (reversed)", S[::-1])):
    t = "".join(calc[d] for d in s)
    sc, cov = best_seg(t)
    log("  %-24s word score %.2f, coverage %.2f" % (name, sc, cov))

# ---------------------------------------------------------------- 7. pairs as letters
log("\n=== 7. Two-digit numbers as letters")
for off in (0, 1):
    s = S[off:]
    pairs = [int(s[i:i + 2]) for i in range(0, len(s) - 1, 2)]
    log("  offset %d pairs: %s" % (off, pairs))
    for k in range(26):
        t = "".join(chr(65 + (p - k) % 26) for p in pairs)
        sc, cov = best_seg(t)
        best.append((sc, cov, off, k))
    rng = [p for p in pairs if not 1 <= p <= 26]
    log("    pairs outside 1..26 (plain two-digit A1Z26 impossible):", len(rng), "of", len(pairs))
mods = []
for off in (0, 1):
    s = S[off:]
    pairs = [int(s[i:i + 2]) for i in range(0, len(s) - 1, 2)]
    for k in range(26):
        t = "".join(chr(65 + (p - k) % 26) for p in pairs)
        mods.append((best_seg(t)[0], off, k))
mods.sort(reverse=True)
log("  best 'pair - k mod 26' word scores:", [(round(a, 2), "off", o, "k", k) for a, o, k in mods[:3]])

# ---------------------------------------------------------------- 8. durations / dates / coordinates
log("\n=== 8. Durations, dates, coordinates")


def parse_times(s):
    """all parses of s into m:ss (m 0-9, ss 00-59) tokens"""
    if not s:
        return [[]]
    res = []
    if len(s) >= 3 and int(s[1:3]) < 60:
        res += [[s[0] + ":" + s[1:3]] + r for r in parse_times(s[3:])]
    if len(s) >= 4 and s[0] != "0" and int(s[2:4]) < 60:
        res += [[s[:2] + ":" + s[2:4]] + r for r in parse_times(s[4:])]
    return res


pt = parse_times(S)
log("  parses into track times m:ss / mm:ss:", len(pt))


def parse_mmdd(s):
    if not s:
        return [[]]
    res = []
    for L in (3, 4):
        if len(s) >= L:
            tok = s[:L]
            mm, dd = (int(tok[0]), int(tok[1:])) if L == 3 else (int(tok[:2]), int(tok[2:]))
            if L == 4 and tok[0] == "0":
                mm = int(tok[1]) if False else int(tok[:2])
            if 1 <= mm <= 12 and 1 <= dd <= 31:
                res += [[tok] + r for r in parse_mmdd(s[L:])]
    return res


log("  parses into a list of M/DD or MM/DD dates:", len(parse_mmdd(S)))
log("  as lat/lon (2+rest split):", "%s.%s, %s.%s" % (S[:2], S[2:10], S[10:12], S[12:20]), "-> western desert of Egypt (no XG link)")

# ---------------------------------------------------------------- 9. Japanese flip-phone kana toggle input
log("\n=== 9. Japanese 'kana toggle' keypad (1=あ行 ... 0=わ行, repeated key = next vowel)")
rows = {"1": "あいうえお", "2": "かきくけこ", "3": "さしすせそ", "4": "たちつてと", "5": "なにぬねの", "6": "はひふへほ", "7": "まみむめも", "8": "やゆよ", "9": "らりるれろ", "0": "わをん"}
out, i = [], 0
while i < len(S):
    j = i
    while j + 1 < len(S) and S[j + 1] == S[i]:
        j += 1
    k = j - i
    out.append(rows[S[i]][k % len(rows[S[i]])])
    i = j + 1
log("  ", "".join(out), "(no な行/は行 at all; no Japanese reading)")

# ---------------------------------------------------------------- 10. Korean keypads
log("\n=== 10. Korean keypads")
log("  Cheonjiin (Samsung): starts 3=ㅡ with no initial consonant, then 0 1 0 2 8 = ㅇ ㅣ ㅇ ㆍ ㅅ -> 'ㆍ' followed by a consonant is not a valid vowel; parse fails at digit 5")
log("  Naratgeul (LG): starts 3=ㅏ, 0=ㅡ -> two vowels with no consonant; parse fails at digit 2")

OUT.close()
