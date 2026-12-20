"""Which text encodings give a 28-digit base-4 stream whose digit counts look like {1, 8, 9, 10}
(one digit used once)?  Encode many two-word phrases built from common words and tally.
Prints rates only."""
import random, sys, os, collections
_here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, next(p for p in (os.path.join(_here, '..', '..', 'mod-l-challenge', 'work'), os.path.join(_here, '..', '..', '..', 'mod-l-challenge', 'work')) if os.path.isdir(p)))
from modl import crc16_ccitt_false  # noqa: E402
random.seed(1)
W = [l.split()[0].upper() for l in open('work/count_1w_top50k.txt')][:3000]
def digits_from_bits(b): return [int(b[i:i + 2], 2) for i in range(0, len(b) - 1, 2)]
def enc(ph, kind):
    if kind == '5B+CRC16 (MOD-L frame)':
        if len(ph) != 5: return None
        p = ph.encode(); bs = p + crc16_ccitt_false(p).to_bytes(2, 'big'); return ''.join(format(x, '08b') for x in bs)
    if kind == '7 bytes 8-bit':
        if len(ph) != 7: return None
        return ''.join(format(ord(c), '08b') for c in ph)
    if kind == '8 chars 7-bit':
        if len(ph) != 8: return None
        return ''.join(format(ord(c), '07b') for c in ph)
    if kind == '11 chars 5-bit A1Z26 (+1 bit)':
        if len(ph) != 11: return None
        return ''.join(format(0 if c == ' ' else ord(c) - 64, '05b') for c in ph) + '0'
    if kind == '9 chars 6-bit SIXBIT (+2 bits)':
        if len(ph) != 9: return None
        return ''.join(format(ord(c) - 32, '06b') for c in ph) + '00'
kinds = ['5B+CRC16 (MOD-L frame)', '7 bytes 8-bit', '8 chars 7-bit', '11 chars 5-bit A1Z26 (+1 bit)', '9 chars 6-bit SIXBIT (+2 bits)']
stats = {k: [0, 0, collections.Counter()] for k in kinds}
for _ in range(400000):
    a, b = random.choice(W), random.choice(W)
    for case in (str.upper, str.lower):
        ph = case(a + ' ' + b)
        for k in kinds:
            bits = enc(ph if '5-bit' not in k and 'SIXBIT' not in k else ph.upper(), k)
            if bits is None: continue
            d = digits_from_bits(bits)[:28]
            c = sorted(collections.Counter(d).get(i, 0) for i in range(4))
            stats[k][0] += 1
            if c[0] <= 1: stats[k][1] += 1
            if c == [1, 8, 9, 10]: stats[k][2]['exact'] += 1
for k in kinds:
    n, m, ex = stats[k]
    print('%-32s phrases %7d   one digit used <=1 times: %6.2f%%   exact {1,8,9,10}: %d' % (k, n, 100 * m / max(n, 1), ex['exact']))
import math
# uniform random digits
r = 0; ex = 0
for _ in range(200000):
    d = [random.randrange(4) for _ in range(28)]
    c = sorted(collections.Counter(d).get(i, 0) for i in range(4))
    r += c[0] <= 1; ex += c == [1, 8, 9, 10]
print('%-32s samples %7d   one digit used <=1 times: %6.2f%%   exact: %d' % ('uniform random digits', 200000, 100 * r / 200000, ex))
