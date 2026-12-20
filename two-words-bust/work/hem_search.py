"""Brute-force the obvious MOD-L style readings of the 32 hem digits.
Orders: slot (s*j + o) mod 32 for every odd stride s and offset o (covers both directions);
digit maps: all 24 relabellings; bytes: 4 digits per byte, MSB first or LSB first.
Checks: CRC-16 (25 catalogue variants, both byte orders) on 6+2, CRC-8 on 7+1, printable ASCII,
and uppercase-letters/space text. Prints counts and only frames that pass a check."""
import itertools, sys, os
_here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, next(p for p in (os.path.join(_here, '..', '..', 'mod-l-challenge', 'work'), os.path.join(_here, '..', '..', '..', 'mod-l-challenge', 'work')) if os.path.isdir(p)))
from modl import CRC16, crc  # noqa: E402

D = [int(c) for c in open('results/hem_digits.txt').read().split()[0]]
N = len(D); assert N == 32
CRC8 = [(0x07, 0, 0, 0, 0), (0x07, 0, 0, 0, 0x55), (0x07, 0xFF, 1, 1, 0), (0x9B, 0xFF, 0, 0, 0),
        (0x39, 0, 1, 1, 0), (0x1D, 0xFF, 0, 0, 0xFF), (0x31, 0, 1, 1, 0), (0x9B, 0, 1, 1, 0),
        (0xD5, 0, 0, 0, 0), (0x1D, 0xFD, 0, 0, 0)]
n = 0; hits = []
printable = upper = 0
for s in range(1, N, 2):
    for o in range(N):
        seq = [D[(s * j + o) % N] for j in range(N)]
        for perm in itertools.permutations(range(4)):
            q = [perm[v] for v in seq]
            for lsb in (0, 1):
                bs = bytes((sum(q[i + k] << (2 * (3 - k if not lsb else k)) for k in range(4))) for i in range(0, N, 4))
                n += 1
                pl, c = bs[:6], bs[6:]
                for vi, v in enumerate(CRC16):
                    cv = crc(pl, 16, *v)
                    if cv.to_bytes(2, 'big') == c or cv.to_bytes(2, 'little') == c:
                        hits.append(('crc16', vi, s, o, perm, lsb, bs.hex()))
                for vi, v in enumerate(CRC8):
                    if crc(bs[:7], 8, *v) == bs[7]:
                        hits.append(('crc8', vi, s, o, perm, lsb, bs.hex()))
                if all(32 <= b < 127 for b in bs):
                    printable += 1
                    if all(b == 32 or 65 <= b <= 90 or 97 <= b <= 122 for b in bs):
                        upper += 1; hits.append(('letters', s, o, perm, lsb, bs.decode()))
print('frames tried', n)
print('all-printable frames', printable, ' expected by chance ~%.1f' % (n * (95 / 256) ** 8))
print('letters/space-only frames', upper, ' expected by chance ~%.3f' % (n * (53 / 256) ** 8))
print('CRC-16 hits', sum(h[0] == 'crc16' for h in hits), ' expected by chance ~%.2f' % (n * len(CRC16) * 2 / 65536))
print('CRC-8 hits', sum(h[0] == 'crc8' for h in hits), ' expected by chance ~%.1f' % (n * len(CRC8) / 256))
for h in hits:
    if h[0] in ('crc16', 'letters'):
        print(h)
