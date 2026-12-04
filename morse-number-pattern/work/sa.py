# simulated annealing mono-substitution on the column-aligned stream (spaces known)
import sys, math, random
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/morse-number-pattern/work')
from data import NUMBERS
from collections import Counter
W = '/Users/doranchak/projects/github/misc-crypto-mysteries/morse-number-pattern/work/'
txt = open('/Users/doranchak/projects/github/misc-crypto-mysteries/xqcp-arg-string/work/en_corpus.txt').read().upper()
txt = ' '.join(''.join(c if 'A' <= c <= 'Z' else ' ' for c in txt).split())
A = ' ABCDEFGHIJKLMNOPQRSTUVWXYZ'
idx = {c: i for i, c in enumerate(A)}
N = 4
C = Counter(txt[i:i+N] for i in range(len(txt) - N + 1))
tot = sum(C.values()); floor = math.log(0.01 / tot)
Q = {k: math.log(v / tot) for k, v in C.items()}
t = NUMBERS.split()
SPACE = {0: '24', 1: '14', 2: '440'}
def stream(D):
    out = []
    for i, x in enumerate(t):
        if x == SPACE[i % 3]: out.append(' ')
        elif len(x) == 3: out.append(x)        # punctuation symbol, kept as its own class
        else: out.append(('c', (int(x) + D[i % 3]) % 100) if D[i % 3] is not None else ('c%d' % (i % 3), int(x)))
    return out
def score(s):
    s = ' ' + s + ' '
    return sum(Q.get(s[i:i+N], floor) for i in range(len(s) - N + 1))
def decode(st, key):
    return ''.join(c if c == ' ' else ("'" if isinstance(c, str) else key[c]) for c in st)
def anneal(st, iters=60000, seed=0):
    rnd = random.Random(seed)
    syms = sorted({c for c in st if isinstance(c, tuple)})
    letters = list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
    freq_order = [s for s, _ in Counter(c for c in st if isinstance(c, tuple)).most_common()]
    eng = 'ETAOINSRHLDCUMFPGWYBVKXJQZ'
    key = {s: eng[i % 26] for i, s in enumerate(freq_order)}
    cur = score(decode(st, key)); best = (cur, dict(key))
    T = 2.0
    for it in range(iters):
        T = 2.0 * (1 - it / iters) + 0.05
        s = rnd.choice(syms); old = key[s]
        if rnd.random() < 0.5:
            s2 = rnd.choice(syms); key[s], key[s2] = key[s2], key[s]
            new = score(decode(st, key))
            if new >= cur or rnd.random() < math.exp((new - cur) / T): cur = new
            else: key[s], key[s2] = key[s2], key[s]
        else:
            key[s] = rnd.choice(letters)
            new = score(decode(st, key))
            if new >= cur or rnd.random() < math.exp((new - cur) / T): cur = new
            else: key[s] = old
        if cur > best[0]: best = (cur, dict(key))
    return best
if __name__ == '__main__':
    d2s = [int(x) if x != 'N' else None for x in sys.argv[1].split(',')]
    for d2 in d2s:
        st = stream([0, 10, d2])
        res = max((anneal(st, int(sys.argv[2]), seed) for seed in range(int(sys.argv[3]))), key=lambda b: b[0])
        print(d2, round(res[0] / len(st), 3), decode(st, res[1]))
