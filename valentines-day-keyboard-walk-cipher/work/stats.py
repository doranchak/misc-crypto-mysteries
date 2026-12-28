#!/usr/bin/env python3
"""Ciphertext statistics behind the solution (writes ../results/stats.json and prints a summary).

    python3 stats.py [--corpus a.txt b.txt ...]

The optional corpus (plain English text, e.g. Project Gutenberg novels) is used only for the
simulations that reject the plain autokey family (tests 5 and 6).
"""
import collections, json, math, os, random, re, statistics as st, sys
from functools import reduce

HERE = os.path.dirname(os.path.abspath(__file__))
CT = open(os.path.join(HERE, '..', 'data', 'transcription.txt'), encoding='utf-8').read().strip()
rnd = random.Random(1)
out = {}


def ic(s):
    c = collections.Counter(s); n = len(s)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1)) if n > 1 else 0.0


letters = re.sub('[^A-Z]', '', CT)
words = [w for w in re.split(r"[._,’]", CT) if w]
out['letters'] = len(letters); out['words'] = len(words); out['ic'] = round(ic(letters), 4)

# 1. repeated words and Kasiski distances in the letter stream
pos, p = collections.defaultdict(list), 0
for w in words:
    pos[w].append(p); p += len(w)
rep = {w: v for w, v in pos.items() if len(v) > 1}
dists = [b - a for v in rep.values() for a, b in zip(v, v[1:])]
out['repeated_words'] = {w: v for w, v in rep.items()}
out['kasiski_gcd'] = reduce(math.gcd, dists)


# 2. periodic IC, no reset vs reset at each "_", with z-scores against letter shuffles
def pic(sents, per):
    cols = collections.defaultdict(list)
    for s in sents:
        for i, ch in enumerate(s):
            cols[i % per].append(ch)
    v = [ic(c) for c in cols.values() if len(c) > 1]
    return sum(v) / len(v)


def ztable(sents, periods, trials=200):
    res = {}
    flat = ''.join(sents)
    for per in periods:
        real = pic(sents, per); nul = []
        for _ in range(trials):
            l = list(flat); rnd.shuffle(l); i = 0; ss = []
            for s in sents:
                ss.append(''.join(l[i:i + len(s)])); i += len(s)
            nul.append(pic(ss, per))
        res[per] = (round(real, 4), round((real - st.mean(nul)) / st.pstdev(nul), 1))
    return res


sent_letters = [re.sub('[^A-Z]', '', s) for s in CT.split('_')]
out['periodic_ic_stream'] = ztable([letters], range(2, 13))
out['periodic_ic_sentence_reset'] = ztable(sent_letters, range(2, 13))

# 3. sentence-relative positions (mod 4) of repeated words
occ = collections.defaultdict(list)
for si, s in enumerate(CT.split('_')):
    q = 0
    for w in re.findall('[A-Z]+', s):
        occ[w].append((si + 1, q, q % 4)); q += len(w)
out['repeats_sentence_mod4'] = {w: v for w, v in occ.items() if len(v) > 1}

# 4. word-initial IC (unique words)
U = list(dict.fromkeys(words))
out['unique_words'] = len(U)
out['initial_ic_unique'] = round(ic([w[0] for w in U]), 4)
out['final_ic_unique'] = round(ic([w[-1] for w in U]), 4)
g = collections.defaultdict(set)
for w in U:
    if len(w) >= 3:
        g[(len(w), w[1:])].add(w)
out['same_tail_pairs'] = sum(len(v) - 1 for v in g.values())
out['repeat_tokens'] = len(words) - len(U)

# 5./6. simulations with an English corpus
if '--corpus' in sys.argv:
    texts = []
    for f in sys.argv[sys.argv.index('--corpus') + 1:]:
        s = open(f, encoding='utf-8', errors='ignore').read().upper().replace('’', '').replace("'", '')
        texts.append(re.findall('[A-Z]+', s))

    def sim(W, mode):
        A, B, C = (rnd.sample(range(26), 26) for _ in range(3)); K0 = rnd.randrange(26)
        res, prev = [], None
        for w in W:
            cw = ''
            for j, ch in enumerate(w):
                x = ord(ch) - 65
                kv = K0 if (prev is None or (mode == 'word' and j == 0)) else C[prev]
                cw += chr(65 + A[(B[x] + kv) % 26]); prev = x
            res.append(cw)
        return res

    def wstats(ws):
        uu = set(ws); gg = collections.defaultdict(set)
        for w in uu:
            if len(w) >= 3:
                gg[(len(w), w[1:])].add(w)
        return len(ws) - len(uu), sum(len(v) - 1 for v in gg.values())

    sims = {}
    for mode in ('stream', 'word'):
        v = []
        for _ in range(300):
            ws = rnd.choice(texts); i = rnd.randrange(len(ws) - 200)
            v.append(wstats(sim(ws[i:i + 135], mode)))
        sims[mode] = {'repeat_tokens': (round(st.mean(x[0] for x in v), 1), round(st.pstdev(x[0] for x in v), 1)),
                      'same_tail_pairs': (round(st.mean(x[1] for x in v), 1), round(st.pstdev(x[1] for x in v), 1))}
    out['autokey_simulations'] = sims
    vv = []
    for _ in range(500):
        ws = rnd.choice(texts); i = rnd.randrange(len(ws) - 400)
        W = list(dict.fromkeys(ws[i:i + 250]))[:len(U)]
        vv.append(ic([w[0] for w in W]))
    out['english_initial_ic_unique'] = (round(st.mean(vv), 4), round(st.pstdev(vv), 4))

json.dump(out, open(os.path.join(HERE, '..', 'results', 'stats.json'), 'w'), indent=1)
for k, v in out.items():
    if k not in ('repeated_words', 'repeats_sentence_mod4'):
        print(k, v)
print('repeats (sentence, position, position mod 4):')
for w, v in out['repeats_sentence_mod4'].items():
    print('  ', w, v)
