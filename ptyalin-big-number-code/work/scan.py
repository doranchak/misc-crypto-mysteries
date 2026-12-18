"""Negative-control scans: which bitmap heights give a coherent picture, and do the
other obvious readings (bytes, A1Z26 pairs, base-26/27) give text?
Prints scores only."""
import os, random, string
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
k = int(open(os.path.join(root, 'src', 'number.txt')).read().split()[0])
out = []
def log(s=''):
    print(s); out.append(s)

def coherence(m, h):
    """share of horizontally adjacent pixel pairs that agree, over columns
    0..ceil(bits/h); plus share of ink."""
    w = (m.bit_length() + h - 1) // h
    same = tot = ink = 0
    for y in range(h):
        prev = None
        for x in range(w):
            b = (m >> (x * h + y)) & 1
            ink += b
            if prev is not None:
                same += (b == prev); tot += 1
            prev = b
    return same / tot, ink / (w * h)

log('1. Bitmap heights 2..40, bits read column-major (bit 17x+y style)')
log('   h  k%h  coh(k)  coh(k/h)   (coh = share of equal horizontal neighbours; random ~0.50)')
for h in range(2, 41):
    c1, _ = coherence(k, h)
    c2 = coherence(k // h, h)[0] if k % h == 0 else None
    flag = '  <-- Tupper height' if h == 17 else ''
    log(f'  {h:2d} {k % h:4d}  {c1:.3f}   {"" if c2 is None else f"{c2:.3f}"}{flag}')
rng = random.Random(1)
ctrl = [coherence(int(''.join(rng.sample(str(k), len(str(k))))) // 17, 17)[0] for _ in range(200)]
log(f'   control: 200 digit-shuffles of k, then /17 at h=17: max coh {max(ctrl):.3f}, mean {sum(ctrl)/len(ctrl):.3f}')

log('')
log('2. k as big-endian bytes')
b = k.to_bytes((k.bit_length() + 7) // 8, 'big')
pr = sum(32 <= c < 127 for c in b) / len(b)
log(f'   {len(b)} bytes, printable ASCII share {pr:.2f} (English text would be ~1.00); zero bytes {b.count(0)}')
b2 = (k // 17).to_bytes(((k // 17).bit_length() + 7) // 8, 'big')
log(f'   k/17: {len(b2)} bytes, printable share {sum(32 <= c < 127 for c in b2) / len(b2):.2f}')

log('')
log('3. Decimal digits')
s = str(k)
from collections import Counter
c = Counter(s)
chi = sum((c[d] - len(s) / 10) ** 2 / (len(s) / 10) for d in '0123456789')
log(f'   digit counts {dict(sorted(c.items()))}; chi2 vs uniform = {chi:.1f} (9 df, 5% cut 16.9)')
pairs = [int(s[i:i + 2]) for i in range(0, len(s) - 1, 2)]
ok = sum(1 <= p <= 26 for p in pairs)
log(f'   A1Z26 on fixed digit pairs: {ok}/{len(pairs)} pairs in 1..26 (all would be needed)')
ic = sum(v * (v - 1) for v in c.values()) / (len(s) * (len(s) - 1))
log(f'   digit IC {ic:.4f} (uniform 0.1000)')

log('')
log('4. Base-26 / base-27 letters of k (score = share of the 9 commonest English letters ETAOINSHR)')
common = set('ETAOINSHR')
for base, alpha in [(26, string.ascii_uppercase), (27, '_' + string.ascii_uppercase)]:
    n, t = k, []
    while n:
        n, r = divmod(n, base); t.append(alpha[r])
    t = ''.join(reversed(t))
    sc = sum(ch in common for ch in t) / len(t)
    log(f'   base {base}: {len(t)} symbols, common-letter share {sc:.2f} (English ~0.70, random ~{9/len(alpha):.2f})')
open(os.path.join(root, 'results', 'scan.txt'), 'w').write('\n'.join(out) + '\n')
