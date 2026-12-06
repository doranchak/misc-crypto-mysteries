"""Unsupervised solve of coordinates-code/code.png.

Model: each line is one word, each coordinate pair is one letter, the 20
distinct pairs map one-to-one onto letters. Nothing about the 5x5 grid layout
is given to the solver -- only English word statistics.

Fitness = word-boundary-aware letter quadgram log-probability, trained on the
word-frequency list in ../dinosaur-comics/qwantzcorpus.txt plus /usr/share/dict/words.
Search = simulated annealing over symbol->letter swaps (26 letters, 20 symbols).

usage: python3 -I solve.py [n_restarts]
"""
import math, random, re, sys, os
from collections import defaultdict, Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(HERE, '..', 'dinosaur-comics', 'qwantzcorpus.txt')  # "count word" per line
N = 4

def build_model():
    cnt, tot = defaultdict(float), 0.0
    def add(word, c):
        nonlocal tot
        s = '^' * (N - 1) + word + '$'
        for i in range(len(s) - N + 1):
            cnt[s[i:i + N]] += c; tot += c
    for ln in open(CORPUS):
        parts = ln.split(None, 1)
        if len(parts) == 2 and parts[0].isdigit():
            w = re.sub(r'[^a-z]', '', parts[1].lower())
            if w: add(w, int(parts[0]))
    for w in open('/usr/share/dict/words'):
        w = re.sub(r'[^a-z]', '', w.lower())
        if w: add(w, 0.5)
    return {k: math.log10(v / tot) for k, v in cnt.items()}, math.log10(0.01 / tot)

MODEL, FLOOR = build_model()
SYMS = sorted(set(p for _, pts in LINES for p in pts))
IDX = {p: i for i, p in enumerate(SYMS)}
TEXTS = [[IDX[p] for p in pts] for _, pts in LINES]
ALPHA = 'abcdefghijklmnopqrstuvwxyz'

def score(key):
    s = 0.0
    for t in TEXTS:
        w = '^^^' + ''.join(key[i] for i in t) + '$'
        for i in range(len(w) - 3):
            s += MODEL.get(w[i:i + 4], FLOOR)
    return s

def anneal(seed, iters=20000):
    rnd = random.Random(seed)
    key = list(ALPHA); rnd.shuffle(key)          # first 20 slots are the symbols
    cur = score(key); best, bk = cur, key[:]
    for it in range(iters):
        T = 2.0 * (1 - it / iters) + 0.05
        a, b = rnd.randrange(20), rnd.randrange(26)
        if a == b: continue
        k2 = key[:]; k2[a], k2[b] = k2[b], k2[a]
        s2 = score(k2)
        if s2 > cur or rnd.random() < math.exp((s2 - cur) / T):
            key, cur = k2, s2
            if cur > best: best, bk = cur, key[:]
    return best, bk

if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    results = [anneal(s) for s in range(n)]
    tally = Counter((round(b, 1), ''.join(k[:20])) for b, k in results)
    print(f'{n} restarts; distinct (score,key) outcomes:')
    for (b, k), c in sorted(tally.items(), key=lambda x: -x[0][0]):
        print(f'  score {b:8.1f}  x{c:<3d} key {k}')
    best, bk = max(results, key=lambda r: r[0])
    print('\nbest decode:')
    for name, pts in LINES:
        print(' ', name, ''.join(bk[IDX[p]] for p in pts))
    print('\nrecovered grid (rows y=144..-144, cols x=-75..45):')
    key = {p: bk[IDX[p]] for p in SYMS}
    for y in (144, 72, 0, -72, -144):
        print(f'{y:>5}  ' + ' '.join(key.get((x, y), '.') for x in (-75, -45, -15, 15, 45)))
