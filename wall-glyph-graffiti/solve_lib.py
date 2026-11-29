"""Shared text definition, language models and simulated-annealing solvers
for the reading-order / transposition tests (transposition_tests.py)."""
import os, sys, math, random, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glyphs import G

WORDS = {1: [(1, 9)], 2: [(1, 3), (4, 9), (10, 13)], 3: [(1, 4)], 4: [(1, 2), (3, 5), (6, 9), (10, 15)],
         5: [(1, 3), (4, 7)], 6: [(1, 3), (4, 9)], 7: [(1, 3), (4, 8), (10, 10)], 8: [(1, 2), (3, 4)], 9: [(1, 6)]}
_cls = {(g[0], g[1]): g[2] for g in G}
_cls[(9, 3)] = 'Y'          # faint unread glyph in line 9: give it its own symbol
# (7,9) is the plaster patch: unknown length, dropped.

def lines_words():
    """list of lines, each a list of word strings (class letters)."""
    return [[''.join(_cls[(ln, i)] for i in range(a, b + 1)) for (a, b) in WORDS[ln]] for ln in range(1, 10)]

DL = os.environ.get('WORDLISTS', '/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/672232bb-7d29-4e51-866a-467a65b2db3d/scratchpad/dl')
GREEK = set('αβγδεζηθικλμνξοπρστυφχψω')
LATIN = set('abcdefghijklmnopqrstuvwxyz')

def norm(w, lang):
    w = unicodedata.normalize('NFD', w.lower())
    w = ''.join(c for c in w if unicodedata.category(c) != 'Mn').replace('ς', 'σ')
    ok = GREEK if lang == 'el' else LATIN
    return w if w and all(c in ok for c in w) else None

_cache = {}
def load(lang, top=30000):
    if lang in _cache: return _cache[lang]
    freq = collections.Counter()
    for line in open(os.path.join(DL, f'{lang}_50k.txt'), encoding='utf8'):
        p = line.split()
        if len(p) != 2: continue
        w = norm(p[0], lang)
        if w: freq[w] += int(p[1])
        if len(freq) >= top: break
    alpha = sorted(GREEK if lang == 'el' else LATIN)
    tot = sum(freq.values())
    # word-boundary trigram model (damped weights)
    tri = collections.Counter(); bi = collections.Counter()
    for w, f in freq.items():
        s = '^^' + w + '$'; wt = math.log(1 + f)
        for k in range(2, len(s)):
            tri[s[k-2:k+1]] += wt; bi[s[k-2:k]] += wt
    V = len(alpha) + 1
    trilp = {}
    def tlp(a, b, c):
        k = a + b + c
        v = trilp.get(k)
        if v is None:
            v = math.log((tri[k] + 0.05) / (bi[a + b] + 0.05 * V)); trilp[k] = v
        return v
    dict_lp = {w: math.log(f / tot) for w, f in freq.items()}
    anag = {}
    for w, lp in dict_lp.items():
        k = ''.join(sorted(w))
        if lp > anag.get(k, (-1e9, ''))[0]: anag[k] = (lp, w)
    # continuous quadgram model from a sampled running stream (no spaces)
    rng = random.Random(0)
    ws, fs = zip(*freq.most_common(20000))
    stream = ''.join(rng.choices(ws, weights=fs, k=250000))
    q = collections.Counter(stream[i:i+4] for i in range(len(stream) - 3))
    qt = sum(q.values())
    quad = {k: math.log(v / qt) for k, v in q.items()}
    qfloor = math.log(0.01 / qt)
    uc = collections.Counter(stream); ut = sum(uc.values())
    uni = {c: math.log((uc[c] + 1) / (ut + len(alpha))) for c in alpha}
    m = dict(freq=freq, alpha=alpha, tlp=tlp, dict_lp=dict_lp, anag=anag, quad=quad, qfloor=qfloor, uni=uni)
    _cache[lang] = m
    return m

# ---------------------------------------------------------------- scorers
WB = 1.5
def word_score(m, p, mode='plain'):
    """score one plaintext word. mode 'plain': trigram + dictionary bonus;
    'anagram': dictionary bonus if any anagram of p is a word, else letter-model floor."""
    tlp = m['tlp']
    if mode == 'anagram':
        s = sum(m['uni'][c] for c in p)
        hit = m['anag'].get(''.join(sorted(p)))
        if hit: s += WB * max(0, hit[0] + 16)
        return s
    t = '^^' + p + '$'
    s = sum(tlp(t[k-2], t[k-1], t[k]) for k in range(2, len(t)))
    lp = m['dict_lp'].get(p)
    if lp is not None: s += WB * max(0, lp + 16)
    return s

def sa_words(m, words, mode='plain', restarts=40, iters=12000, seed=1):
    glyphs = sorted({g for w in words for g in w}); alpha = m['alpha']
    rng = random.Random(seed); best_all = (-1e18, None)
    def score(key): return sum(word_score(m, ''.join(key[g] for g in w), mode) for w in words)
    for r in range(restarts):
        key = dict(zip(glyphs, rng.sample(alpha, len(glyphs))))
        cur = score(key); best = (cur, dict(key)); T = 8.0
        for it in range(iters):
            g = rng.choice(glyphs); old = key[g]; new = rng.choice(alpha)
            if new == old: continue
            other = next((h for h in glyphs if key[h] == new), None)
            key[g] = new
            if other: key[other] = old
            sc = score(key)
            if sc >= cur or rng.random() < math.exp((sc - cur) / T):
                cur = sc
                if cur > best[0]: best = (cur, dict(key))
            else:
                key[g] = old
                if other: key[other] = new
            T = max(0.05, T * 0.9995)
        if best[0] > best_all[0]: best_all = best
    sc, key = best_all
    return sc, ' '.join(''.join(key[g] for g in w) for w in words)

def sa_cont(m, seq, restarts=20, iters=15000, seed=1, T0=6.0, Tmin=0.05):
    """seq: string of glyph classes (no spaces); quadgram scoring."""
    glyphs = sorted(set(seq)); alpha = m['alpha']; quad = m['quad']; fl = m['qfloor']
    idx = {g: i for i, g in enumerate(glyphs)}; s_idx = [idx[c] for c in seq]
    rng = random.Random(seed); best_all = (-1e18, None)
    def score(key):
        p = ''.join(key[i] for i in s_idx)
        return sum(quad.get(p[i:i+4], fl) for i in range(len(p) - 3))
    for r in range(restarts):
        key = rng.sample(alpha, len(glyphs)); spare = [a for a in alpha if a not in key]
        cur = score(key); best = (cur, list(key)); T = T0
        decay = (Tmin / T0) ** (1.0 / iters)
        for it in range(iters):
            i = rng.randrange(len(glyphs))
            if spare and rng.random() < 0.3:
                j = rng.randrange(len(spare)); key[i], spare[j] = spare[j], key[i]; undo = ('s', i, j)
            else:
                k = rng.randrange(len(glyphs)); key[i], key[k] = key[k], key[i]; undo = ('k', i, k)
            sc = score(key)
            if sc >= cur or rng.random() < math.exp((sc - cur) / T):
                cur = sc
                if cur > best[0]: best = (cur, list(key))
            else:
                if undo[0] == 's': key[i], spare[undo[2]] = spare[undo[2]], key[i]
                else: key[i], key[undo[2]] = key[undo[2]], key[i]
            T *= decay
        if best[0] > best_all[0]: best_all = best
    sc, key = best_all
    return sc, ''.join(key[i] for i in s_idx)

def encipher(text, lang, seed=7):
    """planted control: mono-substitute a plaintext into class-like capitals."""
    words = [norm(w, lang) for w in text.split()]
    letters = sorted(set(''.join(words)))
    rng = random.Random(seed); sym = rng.sample('ABCDEFGHIJKLMNOPQRSTUVWXYZ', len(letters))
    mp = dict(zip(letters, sym))
    return [''.join(mp[c] for c in w) for w in words]
