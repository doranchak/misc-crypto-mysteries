#!/usr/bin/env python3
"""Main statistical analysis of Liber Loagaeth (Peterson transcription of Sl. 3189).

Usage: python3 analyze.py <loagaeth_corpus.json> <calls_keys.txt> <refdir> <geneva.txt> <tyndale.txt> <out results.json>

All comparisons use a reduced 21-letter alphabet so that period spelling differences do not count:
  u,v,w -> v ; i,j,y -> i ; k -> c  (the Calls text is distributed already with U->V, Y->I).
Prints scores and statistics only (no candidate plaintexts).
"""
import collections
import json
import math
import random
import re
import sys

RED = str.maketrans({'u': 'v', 'w': 'v', 'j': 'i', 'y': 'i', 'k': 'c'})
ALPHA = 'abcdefghilmnopqrstvxz'


def red(s):
    return re.sub(r'[^a-z]', '', s.lower().translate(RED))


def red_words(s):
    return [w for w in (red(w) for w in re.findall(r'[A-Za-z]+', s)) if w]


# ---------------------------------------------------------------- basic measures
def H1(s):
    c = collections.Counter(s); n = len(s)
    return -sum(v / n * math.log2(v / n) for v in c.values())


def Hcond(s, k):
    """plug-in conditional entropy H(X_k+1 | X_1..k)"""
    if k == 0:
        return H1(s)
    ctx = collections.Counter(s[i:i + k] for i in range(len(s) - k))
    full = collections.Counter(s[i:i + k + 1] for i in range(len(s) - k))
    n = sum(full.values())
    return -sum(v / n * math.log2(v / ctx[g[:k]]) for g, v in full.items())


def IC(s):
    c = collections.Counter(s); n = len(s)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def repeat_cover(s, n=8):
    """fraction of positions covered by an n-gram that occurs at least twice in s"""
    c = collections.Counter(s[i:i + n] for i in range(len(s) - n + 1))
    cov = [0] * len(s)
    for i in range(len(s) - n + 1):
        if c[s[i:i + n]] >= 2:
            for j in range(i, i + n):
                cov[j] = 1
    return sum(cov) / len(s)


def distinct_ngrams(s, n=4):
    return len(set(s[i:i + n] for i in range(len(s) - n + 1)))


def sukhotin(s):
    """Sukhotin's vowel-identification algorithm on adjacency counts."""
    letters = sorted(set(s))
    idx = {c: i for i, c in enumerate(letters)}
    m = [[0] * len(letters) for _ in letters]
    for a, b in zip(s, s[1:]):
        if a != b:
            m[idx[a]][idx[b]] += 1
            m[idx[b]][idx[a]] += 1
    sums = [sum(r) for r in m]
    vowels = []
    cons = set(range(len(letters)))
    while True:
        cand = max(cons, key=lambda i: sums[i]) if cons else None
        if cand is None or sums[cand] <= 0:
            break
        vowels.append(letters[cand]); cons.discard(cand)
        for i in cons:
            sums[i] -= 2 * m[i][cand]
    return vowels


def window_stats(s, N, reps=6, rng=None):
    """average measures over `reps` random windows of N letters"""
    rng = rng or random.Random(7)
    out = collections.defaultdict(float)
    for _ in range(reps):
        st = rng.randrange(0, max(1, len(s) - N))
        w = s[st:st + N]
        out['H1'] += H1(w); out['H2'] += Hcond(w, 1); out['H3'] += Hcond(w, 2)
        out['IC'] += IC(w); out['rep8'] += repeat_cover(w, 8); out['rep6'] += repeat_cover(w, 6)
        out['d4'] += distinct_ngrams(w, 4) / N * 1000
    return {k: v / reps for k, v in out.items()}


# ---------------------------------------------------------------- n-gram language model
class Tri:
    def __init__(self, text, l=(0.1, 0.3, 0.6)):
        self.u = collections.Counter(text); self.n = len(text)
        self.b = collections.Counter(text[i:i + 2] for i in range(len(text) - 1))
        self.t = collections.Counter(text[i:i + 3] for i in range(len(text) - 2))
        self.l = l; self.V = len(ALPHA)

    def p(self, a, b, c):
        l1, l2, l3 = self.l
        p1 = (self.u[c] + 0.5) / (self.n + 0.5 * self.V)
        p2 = self.b[b + c] / self.u[b] if self.u[b] else p1
        p3 = self.t[a + b + c] / self.b[a + b] if self.b[a + b] else p2
        return l1 * p1 + l2 * p2 + l3 * p3

    def xent(self, s):
        tot = 0.0
        for i in range(2, len(s)):
            tot -= math.log2(self.p(s[i - 2], s[i - 1], s[i]))
        return tot / (len(s) - 2)


class Bi:
    def __init__(self, seqs):
        self.u = collections.Counter(); self.b = collections.Counter()
        for s in seqs:
            self.u.update(s); self.b.update(s[i:i + 2] for i in range(len(s) - 1))
        self.n = sum(self.u.values())

    def xent(self, seqs):
        tot = 0.0; k = 0
        for s in seqs:
            for i in range(1, len(s)):
                a, c = s[i - 1], s[i]
                p1 = (self.u[c] + 0.5) / (self.n + 10.5)
                p2 = (self.b[a + c] + 0.5 * 21 * p1) / (self.u[a] + 0.5 * 21) if a in self.u else p1
                tot -= math.log2(p2); k += 1
        return tot / max(1, k)


# ---------------------------------------------------------------- grid helpers
def directions(grid):
    """yield reading sequences of a 49x49 grid in several directions; '.' cells are skipped"""
    G = grid
    R = len(G); C = max(len(r) for r in G)
    cell = lambda r, c: G[r][c] if c < len(G[r]) else '.'
    rows = [''.join(ch for ch in G[r] if ch != '.') for r in range(R)]
    cols = [''.join(cell(r, c) for r in range(R) if cell(r, c) != '.') for c in range(C)]
    diag = []
    anti = []
    for d in range(-(R - 1), C):
        diag.append(''.join(cell(r, r + d) for r in range(R) if 0 <= r + d < C and cell(r, r + d) != '.'))
    for s_ in range(R + C - 1):
        anti.append(''.join(cell(r, s_ - r) for r in range(R - 1, -1, -1) if 0 <= s_ - r < C and cell(r, s_ - r) != '.'))
    return {'rows L>R': rows, 'rows R>L': [r[::-1] for r in rows], 'cols T>B': cols, 'cols B>T': [c[::-1] for c in cols],
            'diag \\': diag, 'anti-diag /': anti}


def mono_climb(cipher, model, iters=8000, restarts=8, seed=1):
    """monoalphabetic substitution hill-climb (cipher letters -> ALPHA) scored by the trigram model.
    Vectorised: score = sum over distinct cipher trigrams of count * log2 p(mapped trigram)."""
    import numpy as np
    rng = random.Random(seed)
    A = ALPHA; V = len(A); ix = {c: i for i, c in enumerate(A)}
    if not hasattr(model, '_lp'):
        lp = np.zeros((V, V, V))
        for a in A:
            for b in A:
                for c in A:
                    lp[ix[a], ix[b], ix[c]] = math.log2(model.p(a, b, c))
        model._lp = lp
    lp = model._lp
    cl = sorted(set(cipher)); ci = {c: i for i, c in enumerate(cl)}
    tg = collections.Counter(cipher[i:i + 3] for i in range(len(cipher) - 2))
    ta = np.array([ci[t[0]] for t in tg]); tb = np.array([ci[t[1]] for t in tg]); tc = np.array([ci[t[2]] for t in tg])
    w = np.array(list(tg.values()), dtype=float); n = w.sum()
    def score(key):
        return float((w * lp[key[ta], key[tb], key[tc]]).sum() / n)
    best = (-1e9, None)
    for _ in range(restarts):
        key = np.array(rng.sample(range(V), len(cl)))
        sc = score(key)
        for _ in range(iters):
            k2 = key.copy()
            if rng.random() < 0.8:
                i, j = rng.sample(range(len(cl)), 2); k2[i], k2[j] = key[j], key[i]
            else:
                unused = sorted(set(range(V)) - set(key.tolist()))
                if not unused:
                    continue
                k2[rng.randrange(len(cl))] = rng.choice(unused)
            s2 = score(k2)
            if s2 >= sc:
                key, sc = k2, s2
        if sc > best[0]:
            best = (sc, key)
    return best


def main():
    corpus, callsf, refdir, genevaf, tyndalef, outf = sys.argv[1:7]
    D = json.load(open(corpus))
    leaves = D['leaves']
    res = {}
    # --------------------------- texts
    grid = [l for l in leaves if l['layout'] == 'grid']
    series = [l for l in leaves if l['layout'] == 'series']
    diag = [l for l in leaves if l['layout'] == 'diagonal']
    T = {
        'Loagaeth grid leaves 2a-25a': red(''.join(l['text'] for l in grid)),
        'Loagaeth series leaves 25b-28b': red(''.join(l['text'] for l in series)),
        'Loagaeth diagonal leaves 29a-48b': red(''.join(l['text'] for l in diag)),
        'Loagaeth leaf 1 (word text)': red(''.join(D['leaf1_words'])),
    }
    T['Loagaeth all tables'] = T['Loagaeth grid leaves 2a-25a'] + T['Loagaeth series leaves 25b-28b'] + T['Loagaeth diagonal leaves 29a-48b']
    calls_raw = open(callsf).read()
    calls_txt = calls_raw.split('The Corrected Enochian Keys, 1-19')[1].split('The Aethyrs')[0]
    calls_words = red_words(re.sub(r'=+', ' ', calls_txt))
    T['Enochian Calls 1-19'] = ''.join(calls_words)
    refs = {'English (Geneva Bible 1599)': genevaf, 'English (Tyndale 1530s)': tyndalef}
    names = {'la': 'Latin', 'cy': 'Welsh', 'de': 'German', 'it': 'Italian', 'hu': 'Hungarian', 'fi': 'Finnish',
             'mi': 'Maori', 'haw': 'Hawaiian', 'eu': 'Basque', 'tr': 'Turkish'}
    import os
    for code, nm in names.items():
        p = os.path.join(refdir, code + '.txt')
        if os.path.exists(p):
            refs[nm + ' (Wikipedia)'] = p
    reftexts = {}
    refwords = {}
    for nm, p in refs.items():
        raw = open(p, errors='ignore').read()
        if 'Geneva' in nm or 'Tyndale' in nm:
            raw = re.sub(r'\[\d+:\d+\]|###.*', ' ', raw)
        ws = red_words(raw)
        refwords[nm] = ws
        reftexts[nm] = ''.join(ws)[:400000]
    for nm, t in reftexts.items():
        T[nm] = t
    res['sizes'] = {k: len(v) for k, v in T.items()}

    # --------------------------- letter frequencies
    freq = {}
    for k, v in T.items():
        c = collections.Counter(v); n = len(v)
        freq[k] = {ch: round(100 * c[ch] / n, 2) for ch in ALPHA}
    res['freq'] = freq
    # raw (unreduced) Loagaeth frequency incl. u/v/y/k separately
    raw_all = ''.join(l['text'] for l in leaves).lower()
    rc = collections.Counter(raw_all)
    res['freq_raw_tables'] = {ch: rc[ch] for ch in sorted(rc)}
    # per-leaf profile
    per_leaf = []
    for l in leaves:
        t = l['text'].lower()
        c = collections.Counter(t); n = len(t)
        rt = red(t)
        per_leaf.append({'id': l['id'], 'layout': l['layout'], 'n': n,
                         'a': round(100 * c['a'] / n, 2), 'e': round(100 * c['e'] / n, 2),
                         'u': round(100 * c['u'] / n, 2), 'v': round(100 * c['v'] / n, 2),
                         'x': round(100 * c['x'] / n, 2), 'z': round(100 * c['z'] / n, 2),
                         'i': round(100 * c['i'] / n, 2), 'y': round(100 * c['y'] / n, 2),
                         'H2': round(Hcond(rt, 1), 3), 'H3': round(Hcond(rt, 2), 3),
                         'rep8': round(repeat_cover(rt, 8), 3)})
    res['per_leaf'] = per_leaf

    # --------------------------- entropy / repetition at matched sizes
    stats = {}
    for N in (5000, 20000):
        stats[N] = {}
        for k, v in T.items():
            if len(v) >= N:
                stats[N][k] = {a: round(b, 4) for a, b in window_stats(v, N).items()}
    res['stats'] = stats

    # --------------------------- Sukhotin vowels
    res['sukhotin'] = {k: sukhotin(v[:60000]) for k, v in T.items()}

    # --------------------------- cross-entropy matrix (trigram models, 40k train / 5k test)
    models = {}
    tests = {}
    for k, v in T.items():
        if len(v) > 10000:
            mid = len(v) // 2  # hold out 5000 letters from the middle, train on the rest
            tr, te = v[:mid] + v[mid + 5000:], v[mid:mid + 5000]
        else:
            tr, te = v[:len(v) * 2 // 3], v[len(v) * 2 // 3:]
        tests[k] = te
        if len(v) >= 30000 or k in ('Enochian Calls 1-19', 'Loagaeth leaf 1 (word text)'):
            models[k] = Tri(tr)
    xm = {}
    for tk, ts in tests.items():
        xm[tk] = {mk: round(m.xent(ts), 3) for mk, m in models.items()}
    res['xent'] = xm

    # --------------------------- direction test on grid leaves (bigram, leave-one-out)
    dir_res = []
    for l in grid + series:
        others = [o for o in grid if o['id'] != l['id']]
        m = Bi([red(r) for o in others for r in o['rows']])
        G = [red(r) if len(red(r)) == len(r) else r for r in l['grid']]
        G = [''.join(ch if ch == '.' else red(ch) or '.' for ch in row) for row in l['grid']]
        ds = directions(G)
        dir_res.append({'id': l['id'], 'layout': l['layout'], **{k: round(m.xent(v), 3) for k, v in ds.items()}})
    # diagonal leaves: Peterson's lines vs other directions over the half-filled square
    mg = Bi([red(r) for o in grid for r in o['rows']])
    for l in diag:
        G = [''.join(ch if ch == '.' else (red(ch) or '.') for ch in row) for row in l['grid']]
        ds = directions(G)
        ds = {'Peterson lines': [red(r) for r in l['rows']], **ds}
        dir_res.append({'id': l['id'], 'layout': 'diagonal', **{k: round(mg.xent(v), 3) for k, v in ds.items()}})
    res['directions'] = dir_res

    # --------------------------- building blocks
    allt = T['Loagaeth all tables']
    bl = {}
    for n in (5, 6, 8, 10):
        c = collections.Counter(allt[i:i + n] for i in range(len(allt) - n + 1))
        top = c.most_common(25)
        out = []
        for g, k in top:
            nleaves = sum(1 for l in leaves if g in red(l['text']))
            out.append([g, k, nleaves])
        bl[n] = out
    res['blocks'] = bl
    # longest repeated substring between different leaves (cap search)
    lrs = []
    texts = {l['id']: red(l['text']) for l in leaves}
    for n in (30, 25, 20, 16):
        seen = {}
        hits = []
        for lid, t in texts.items():
            for i in range(0, len(t) - n + 1):
                g = t[i:i + n]
                if g in seen and seen[g] != lid:
                    hits.append((g, seen[g], lid))
                seen.setdefault(g, lid)
        if hits:
            lrs.append({'n': n, 'count': len(hits), 'examples': hits[:8]})
    res['long_repeats'] = lrs

    # --------------------------- cipher tests: substitution-invariant profile
    prof = {}
    for k, v in T.items():
        c = sorted(collections.Counter(v).values(), reverse=True); n = len(v)
        prof[k] = [round(100 * x / n, 2) for x in c[:10]]
    res['sorted_profile'] = prof

    # monoalphabetic hill climb against English and Latin trigram models, with controls
    eng = T['English (Geneva Bible 1599)']
    lat = T.get('Latin (Wikipedia)')
    mono = {}
    m_en = Tri(eng[:300000])
    targets = {'leaf 2a': red(grid[0]['text']), 'leaf 14a': red([l for l in grid if l['id'] == 'l14a'][0]['text']),
               'leaf 35a (diagonal)': red([l for l in diag if l['id'] == 'l35a'][0]['text'])}
    rng = random.Random(3)
    perm = rng.sample(ALPHA, len(ALPHA)); kk = dict(zip(ALPHA, perm))
    ctl = ''.join(kk[ch] for ch in eng[350000:352400])
    mono['English model: genuine English (no key)'] = round(m_en.xent(eng[350000:352400]), 3)
    import time; t0 = time.time()
    s, _ = mono_climb(ctl, m_en); mono['English model: control (English under random key), solved'] = round(-s, 3)
    sh = list(eng[350000:352400]); rng.shuffle(sh); s, _ = mono_climb(''.join(sh), m_en)
    mono['English model: control (shuffled English letters), best key'] = round(-s, 3)
    for nm, t in targets.items():
        s, _ = mono_climb(t, m_en); mono['English model: Loagaeth ' + nm + ', best key'] = round(-s, 3)
    if lat:
        m_la = Tri(lat[:300000])
        mono['Latin model: genuine Latin (no key)'] = round(m_la.xent(lat[350000:352400] if len(lat) > 352400 else lat[-2400:]), 3)
        for nm, t in list(targets.items())[:2]:
            s, _ = mono_climb(t, m_la); mono['Latin model: Loagaeth ' + nm + ', best key'] = round(-s, 3)
    res['mono'] = mono

    # skip readings of the whole table stream (every k-th letter) under English model
    skip = []
    base = allt[:60000]
    for k in list(range(2, 13)) + [49, 50, 48]:
        seq = ''.join(base[i::k] for i in range(k))[:20000]
        skip.append([k, round(m_en.xent(seq), 3)])
    skip.append(['as written', round(m_en.xent(base[:20000]), 3)])
    res['skip'] = skip

    # --------------------------- words
    def wstats(ws, label):
        c = collections.Counter(ws); n = len(ws)
        ranks = sorted(c.values(), reverse=True)
        xs = [math.log(i + 1) for i in range(min(100, len(ranks)))]
        ys = [math.log(v) for v in ranks[:len(xs)]]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        slope = sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / sum((a - mx) ** 2 for a in xs)
        lens = collections.Counter(len(w) for w in ws)
        ini = collections.Counter(w[0] for w in ws).most_common(6)
        fin = collections.Counter(w[-1] for w in ws).most_common(6)
        fin2 = collections.Counter(w[-2:] for w in ws if len(w) > 2).most_common(8)
        return {'label': label, 'tokens': n, 'types': len(c), 'TTR': round(len(c) / n, 3),
                'hapax_share_of_types': round(sum(1 for v in c.values() if v == 1) / len(c), 3),
                'mean_len': round(sum(map(len, ws)) / n, 2), 'zipf_slope_top100': round(slope, 3),
                'len_dist': {k: round(v / n, 3) for k, v in sorted(lens.items()) if k <= 14},
                'top': c.most_common(15), 'initial': ini, 'final': fin, 'final2': fin2}
    l1 = [red(w) for w in D['leaf1_words']]
    l1 = [w for w in l1 if w]
    N1 = len(l1)
    W = {'leaf1': wstats(l1, 'Loagaeth leaf 1 words'), 'calls': wstats(calls_words, 'Enochian Calls 1-19')}
    for nm in ('English (Geneva Bible 1599)', 'Latin (Wikipedia)', 'Welsh (Wikipedia)', 'Hawaiian (Wikipedia)'):
        if nm in refwords:
            ws = refwords[nm]
            W[nm] = wstats(ws[20000:20000 + N1], nm + ' (same token count)')
    # dotted words in grid leaves
    dw = []
    for l in grid:
        for row in l['dots']:
            dw += [red(x) for x in row.split('|') if red(x)]
    W['dotted'] = wstats(dw, 'Loagaeth dotted table words (leaves 2a-5a)')
    res['words'] = W

    # --------------------------- Calls vocabulary in Loagaeth
    cw = sorted(set(w for w in calls_words if len(w) >= 4))
    stream = allt + ' ' + ' '.join(l1)
    hits = [w for w in cw if w in stream]
    # control: same-length strings made by shuffling letters within each Calls word
    rng = random.Random(11)
    ctl_hits = []
    for t in range(30):
        n = 0
        for w in cw:
            s = list(w); rng.shuffle(s)
            if ''.join(s) in stream:
                n += 1
        ctl_hits.append(n)
    l1set = set(l1)
    exact = sorted(set(w for w in calls_words if len(w) >= 3) & l1set)
    res['calls_overlap'] = {'calls_types_len4plus': len(cw), 'found_in_loagaeth': len(hits), 'examples': hits[:60],
                            'shuffled_control_mean': round(sum(ctl_hits) / len(ctl_hits), 1),
                            'shuffled_control_max': max(ctl_hits),
                            'exact_word_matches_with_leaf1': exact}

    # --------------------------- glosses and titles
    gl = {}
    for w in ['gohed', 'ascha', 'canse', 'crvscanse', 'pola', 'pala', 'loagaeth', 'logah', 'galvah', 'zvresch']:
        gl[w] = {'tables': allt.count(red(w)), 'leaf1_tokens': sum(1 for x in l1 if x == red(w))}
    res['gloss_hits'] = gl
    tt = []
    for l in leaves:
        ws = [red(w) for w in re.findall(r'[A-Za-z]+', l['title']) if len(red(w)) >= 4]
        own = red(l['text'])
        tt.append({'id': l['id'], 'title': l['title'],
                   'words_in_own_table': [w for w in ws if w in own],
                   'words_elsewhere': [w for w in ws if any(w in red(o['text']) for o in leaves if o['id'] != l['id'])]})
    res['titles'] = tt
    json.dump(res, open(outf, 'w'), indent=1)
    print('done')


if __name__ == '__main__':
    main()
