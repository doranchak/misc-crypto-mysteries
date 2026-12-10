"""Statistics of the 16-mask key stream (keystream.txt) for the report -> keystream_tests.json.
Run solve.py first.  Usage: python3 -I work/keystream_tests.py"""
import json, os, math, random, collections
HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(HERE, '..', *a)
random.seed(1)
pb = open(P('plaintext.txt'), 'rb').read()
cb = open(P('ciphertext.bin'), 'rb').read()
ks = [int(x, 16) for x in open(P('keystream.txt')).read().split()]
assert len(ks) == len(pb) == len(cb) and all(a ^ b == k for a, b, k in zip(pb, cb, ks))
n = len(ks)
ORDER = [0xE3, 0xE7, 0x87, 0x20, 0xFF, 0xDF, 0xF9, 0x1C, 0x06, 0x01, 0x0E, 0xFE, 0x18, 0xF1, 0x78, 0x00]
hist = collections.Counter(ks)
ORDER.sort(key=lambda m: -hist[m])

def MI(a, b):
    N = len(a); ca = collections.Counter(a); cb_ = collections.Counter(b); cab = collections.Counter(zip(a, b))
    return sum(v / N * math.log2(v * N / (ca[x] * cb_[y])) for (x, y), v in cab.items())
def z_mi(a, b, reps=60):
    m = MI(a, b); sh = []
    for _ in range(reps):
        bb = list(b); random.shuffle(bb); sh.append(MI(a, bb))
    mu = sum(sh) / reps; sd = (sum((x - mu) ** 2 for x in sh) / reps) ** .5
    return {'mi': round(m, 3), 'shuffled': round(mu, 3), 'sd': round(sd, 3), 'z': round((m - mu) / sd, 1)}

out = {'n': n, 'order': ['%02X' % m for m in ORDER], 'hist': [hist[m] for m in ORDER]}
# lag dependence of the stream on itself
out['lag'] = {str(L): z_mi(ks[:-L], ks[L:]) for L in (1, 2, 3, 4, 5)}
# dependence on text and position
out['dependence'] = {
    'plaintext byte': z_mi(list(pb), ks),
    'previous plaintext byte': z_mi(list(pb[:-1]), ks[1:]),
    'previous ciphertext byte': z_mi(list(cb[:-1]), ks[1:]),
    'position mod 2': z_mi([i % 2 for i in range(n)], ks),
    'position mod 8': z_mi([i % 8 for i in range(n)], ks),
}
# periodicity: best coincidence rate at any shift, relative to chance
ic = sum(v * v for v in hist.values()) / n / n
best = []
for d in range(1, n // 2):
    m = sum(1 for i in range(n - d) if ks[i] == ks[i + d]) / (n - d)
    best.append((m / ic, d))
best.sort(reverse=True)
out['period_best'] = [[round(r, 2), d] for r, d in best[:5]]
# transition counts and ratio to independence
c0 = collections.Counter(ks[:-1]); c1 = collections.Counter(ks[1:]); tr = collections.Counter(zip(ks, ks[1:]))
out['markov_counts'] = [[tr[(a, b)] for b in ORDER] for a in ORDER]
out['markov_expected'] = [[round(c0[a] * c1[b] / (n - 1), 2) for b in ORDER] for a in ORDER]
# continuity test: does the last bit of a mask carry into the first bit of the next (a toggling bit stream)?
def cont(last, first):
    eq = sum(1 for a, b in zip(ks, ks[1:]) if ((a >> last) & 1) == ((b >> first) & 1))
    pa = sum((a >> last) & 1 for a in ks[:-1]) / (n - 1); pb_ = sum((b >> first) & 1 for b in ks[1:]) / (n - 1)
    return [eq, round((n - 1) * (pa * pb_ + (1 - pa) * (1 - pb_)))]
out['continuity'] = {'msb_first': cont(0, 7), 'lsb_first': cont(7, 0)}
# complement flag
comp = [1 if bin(k).count('1') > 4 or k == 0x87 else 0 for k in ks]
out['complement_share'] = round(sum(comp) / n, 3)
out['complement_lag1'] = z_mi(comp[:-1], comp[1:])
# per-bit flip rates
out['bit_rate'] = [round(sum((k >> b) & 1 for k in ks) / n, 3) for b in range(8)]
# Part 1 key stream at every overlap of >= 1000 bytes
p1 = os.path.join(HERE, '..', '..', 'my-own-encrypted-text-hungarian', 'keystream.txt')
if os.path.exists(p1):
    k1 = [int(c) for c in open(p1).read().strip()]
    res = []
    for off in range(0, len(k1) - n + 1):
        res.append(MI(k1[off:off + n], ks))
    sh = []   # the same scan of all offsets against shuffled copies of the Part 2 stream
    for _ in range(8):
        s = list(ks); random.shuffle(s)
        sh.append(max(MI(k1[off:off + n], s) for off in range(0, len(k1) - n + 1, 1)))
    out['part1_cross'] = {'offsets': len(res), 'best': round(max(res), 3), 'best_offset': res.index(max(res)),
                          'shuffled_scan_max': [round(x, 3) for x in sh]}
json.dump(out, open(os.path.join(HERE, 'keystream_tests.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k not in ('markov_counts', 'markov_expected')}, indent=1))
