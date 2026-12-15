"""Statistical tests + calibrated Vigenere-family attack on the End Game "P.S." cryptogram.
Run from the report folder:  /opt/homebrew/bin/python3.11 -I work/analyze.py
Writes results/analysis.txt (scores/keys only) and results/candidates.txt (best decryptions, for inspection)."""
import gzip, os, random, sys, math, re
from collections import Counter
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
NGRAM = os.path.expanduser('~/projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams/4-grams_english_jarlve_reddit_v1912.gz')
Q = np.frombuffer(gzip.open(NGRAM).read(), dtype=np.uint8).astype(np.float64)   # 26^4 log-score bytes

CT = ''.join(open(os.path.join(HERE, 'ct.txt')).read().split())
N = len(CT)
ALPHAS = {'A-Z0-9': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789',
          '0-9A-Z': '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'}
out = open(os.path.join(ROOT, 'results', 'analysis.txt'), 'w')
cand = open(os.path.join(ROOT, 'results', 'candidates.txt'), 'w')
def log(*a):
    s = ' '.join(str(x) for x in a); print(s); out.write(s + '\n')

# ---------- scoring: mean AZdecrypt 4-gram byte; any quadgram containing a digit scores 0 ----------
LET = {c: i for i, c in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ')}
def score(s):
    v = np.array([LET.get(c, -1) for c in s])
    a, b, c, d = v[:-3], v[1:-2], v[2:-1], v[3:]
    ok = (a >= 0) & (b >= 0) & (c >= 0) & (d >= 0)
    idx = ((a * 26 + b) * 26 + c) * 26 + d
    sc = np.where(ok, Q[np.where(ok, idx, 0)], 0.0)
    return sc.mean()

# ---------- 1. basic statistics ----------
log('== 1. Basic statistics')
log('length', N, 'letters', sum(c.isalpha() for c in CT), 'digits', sum(c.isdigit() for c in CT))
f = Counter(CT)
ic = sum(v * (v - 1) for v in f.values()) / (N * (N - 1))
log('IC (36 symbols) = %.4f   (uniform random expectation 1/36 = %.4f; English letters ~0.066)' % (ic, 1 / 36))
def rep_counts(s):
    r = {}
    for n in (3, 4):
        c = Counter(s[i:i + n] for i in range(len(s) - n + 1))
        r[n] = sum(1 for v in c.values() if v > 1)
    return r
obs = rep_counts(CT)
log('repeated trigrams', obs[3], ' repeated 4-grams', obs[4], '(N45E at 27/62, distance 35; XET at 79/107, distance 28)')

rng = random.Random(1)
A36 = ALPHAS['A-Z0-9']
ics, r3, r4 = [], [], []
for _ in range(20000):
    s = ''.join(rng.choice(A36) for _ in range(N))
    g = Counter(s); ics.append(sum(v * (v - 1) for v in g.values()) / (N * (N - 1)))
    rc = rep_counts(s); r3.append(rc[3]); r4.append(rc[4])
ics = np.array(ics); r3 = np.array(r3); r4 = np.array(r4)
log('uniform-random controls (20000 x 154 chars): IC mean %.4f sd %.4f; P(IC >= obs) = %.3f' % (ics.mean(), ics.std(), (ics >= ic).mean()))
log('  P(>= %d repeated trigrams) = %.3f;  P(>= 1 repeated 4-gram) = %.4f' % (obs[3], (r3 >= obs[3]).mean(), (r4 >= 1).mean()))

# ---------- 2. Playfair (6x6) exclusion ----------
log('\n== 2. Playfair-6x6 test (suggested by commenter Thomas)')
for off in (0, 1):
    bad = [(i, CT[i:i + 2]) for i in range(off, N - 1, 2) if CT[i] == CT[i + 1]]
    log('digraph alignment offset %d: same-symbol digraphs %s -> %s' % (off, bad, 'IMPOSSIBLE for Playfair' if bad else 'possible'))

# ---------- 3. periodic IC ----------
log('\n== 3. Average column IC by period (36-symbol alphabet)')
def col_ic(s, p):
    vals = []
    for k in range(p):
        col = s[k::p]; g = Counter(col); n = len(col)
        if n > 1: vals.append(sum(v * (v - 1) for v in g.values()) / (n * (n - 1)))
    return float(np.mean(vals))
null = {p: [] for p in range(1, 21)}
for _ in range(2000):
    s = ''.join(rng.choice(A36) for _ in range(N))
    for p in null: null[p].append(col_ic(s, p))
for p in range(1, 21):
    v = col_ic(CT, p); a = np.array(null[p])
    log('period %2d: IC %.4f   null mean %.4f sd %.4f  z=%+.2f' % (p, v, a.mean(), a.std(), (v - a.mean()) / a.std()))

# English control for ANY periodic polyalphabetic cipher (column IC is invariant under any per-column alphabet)
ENG = sys.argv[1] if len(sys.argv) > 1 else None
if ENG and os.path.exists(ENG):
    txt = re.sub('[^A-Z]', '', open(ENG, encoding='utf-8', errors='ignore').read().upper())
    er = random.Random(7)
    log('English control windows (154 letters from %s):' % os.path.basename(ENG))
    for p in (1, 5, 7, 14):
        vals = []
        for _ in range(3000):
            st = er.randrange(len(txt) - N); vals.append(col_ic(txt[st:st + N], p))
        a = np.array(vals); v = col_ic(CT, p)
        log('  period %2d: English column IC mean %.4f sd %.4f; P(English <= observed %.4f) = %.4f' % (p, a.mean(), a.std(), v, (a <= v).mean()))

# ---------- 4. Vigenere-family attack over 36-symbol alphabets ----------
def decrypt(s, key, alpha, variant):
    m = len(alpha); pos = {c: i for i, c in enumerate(alpha)}
    o = []
    for i, ch in enumerate(s):
        c = pos[ch]; k = key[i % len(key)]
        if variant == 'vig':   p = (c - k) % m
        elif variant == 'beau': p = (k - c) % m
        else:                  p = (c + k) % m   # variant Beaufort
        o.append(alpha[p])
    return ''.join(o)

def attack(s, p, alpha, variant, restarts=4, seed=0):
    m = len(alpha); r = random.Random(seed)
    best = (-1, None)
    for _ in range(restarts):
        key = [r.randrange(m) for _ in range(p)]
        cur = score(decrypt(s, key, alpha, variant))
        improved = True
        while improved:
            improved = False
            for col in range(p):
                orig = key[col]; bk, bs = orig, cur
                for k in range(m):
                    if k == orig: continue
                    key[col] = k
                    sc = score(decrypt(s, key, alpha, variant))
                    if sc > bs: bk, bs = k, sc
                key[col] = bk
                if bs > cur + 1e-12: cur = bs; improved = True
        if cur > best[0]: best = (cur, key[:])
    return best

def keystr(key, alpha): return ''.join(alpha[k] for k in key)

# planted controls: public-domain JFK Rice University speech (1962) excerpt, 154 chars
PT_LET = ('WECHOOSETOGOTOTHEMOONINTHISDECADEANDDOTHEOTHERTHINGSNOTBECAUSETHEYAREEASYBUTBECAUSETHEYAREHARD'
          'BECAUSETHATGOALWILLSERVETOORGANIZEANDMEASURETHEBESTOFOURENERGIESANDSKILLS')[:N]
PT_DIG = ('THEWRIGHTBROTHERSFLEWIN1903ANDMENWALKEDONTHEMOONIN1969WECHOOSETOGOTOTHEMOONINTHISDECADEANDDOTHE'
          'OTHERTHINGSNOTBECAUSETHEYAREEASYBUTBECAUSETHEYAREHARD1962KENNEDYRICEUNIV')[:N]
log('\nplanted plaintext scores: letters-only %.1f, with digits %.1f' % (score(PT_LET), score(PT_DIG)))

PERIODS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14]
log('\n== 4. Hill-climb Vigenere / Beaufort / variant over 36-symbol alphabets, periods %s' % PERIODS)
log('   (score = mean 4-gram byte; planted English ~%.0f)' % score(PT_LET))
# planted controls first (key ENDGAME, period 7, alphabet A-Z0-9)
encK = [A36.index(c) for c in 'ENDGAME']
def encrypt_vig(pt, key, alpha):
    pos = {c: i for i, c in enumerate(alpha)}
    return ''.join(alpha[(pos[c] + key[i % len(key)]) % len(alpha)] for i, c in enumerate(pt))
for name, pt in (('letters-only', PT_LET), ('with digits', PT_DIG)):
    ctl = encrypt_vig(pt, encK, A36)
    sc, key = attack(ctl, 7, A36, 'vig')
    rec = decrypt(ctl, key, A36, 'vig')
    acc = sum(a == b for a, b in zip(rec, pt)) / N
    log('CONTROL %-12s ENDGAME/36: recovered key %s score %.1f, %.0f%% of plaintext correct' % (name, keystr(key, A36), sc, 100 * acc))

# null: random strings attacked the same way (to show how high pure over-fitting gets)
nullbest = {}
for p in PERIODS:
    vals = []
    nr = random.Random(100 + p)
    for t in range(6):
        s = ''.join(nr.choice(A36) for _ in range(N))
        vals.append(attack(s, p, A36, 'vig', restarts=2, seed=t)[0])
    nullbest[p] = (np.mean(vals), np.max(vals))

for an, alpha in ALPHAS.items():
    for variant in ('vig', 'beau', 'var'):
        for p in PERIODS:
            sc, key = attack(CT, p, alpha, variant)
            dec = decrypt(CT, key, alpha, variant)
            cand.write('%s %s p=%d score=%.1f key=%s\n%s\n' % (an, variant, p, sc, keystr(key, alpha), dec))
            log('%s %-4s p=%2d best %.1f key %-14s | null(random strings) mean %.1f max %.1f' %
                (an, variant, p, sc, keystr(key, alpha), nullbest[p][0], nullbest[p][1]))

# ---------- 5. fixed keys suggested in the post / comments ----------
log('\n== 5. Fixed keys (Schmeh: PS, ENDGAME; video clue key BOXENTRIQ; red letter Y)')
for kw in ('PS', 'ENDGAME', 'BOXENTRIQ', 'Y', 'ENDGAMEPS', 'PSENDGAME'):
    for an, alpha in ALPHAS.items():
        key = [alpha.index(c) for c in kw]
        for variant in ('vig', 'beau', 'var'):
            dec = decrypt(CT, key, alpha, variant)
            cand.write('FIXED %s %s %s score=%.1f\n%s\n' % (kw, an, variant, score(dec), dec))
            log('key %-10s %s %-4s score %.1f' % (kw, an, variant, score(dec)))
    # letters-only Vigenere (digits passed through), key advancing on letters only
    L = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    for variant in ('vig', 'beau', 'var'):
        o = []; j = 0
        for ch in CT:
            if ch.isalpha():
                c = L.index(ch); k = L.index(kw[j % len(kw)]); j += 1
                p = (c - k) % 26 if variant == 'vig' else ((k - c) % 26 if variant == 'beau' else (c + k) % 26)
                o.append(L[p])
            else: o.append(ch)
        dec = ''.join(o)
        cand.write('FIXED-LETTERS %s %s score=%.1f\n%s\n' % (kw, variant, score(dec), dec))
        log('key %-10s letters-only %-4s score %.1f' % (kw, variant, score(dec)))
out.close(); cand.close()
