"""Keyless check of the solved frame format, with no crib: for every stride x offset x digit map of the
hem core (12 x 28 x 24 = 8,064 streams), read 8 five-bit letters (0 = space, 1-26 = A-Z) + a 16-bit
CRC-16/CCITT-FALSE of the ASCII text.  Count how many streams are valid frames."""
import itertools
import numpy as np
CORE = [int(c) for c in '2320202033333223322102000230']
def crc(data):
    c = 0xFFFF
    for b in data:
        c ^= b << 8
        for _ in range(8): c = ((c << 1) ^ 0x1021) & 0xFFFF if c & 0x8000 else (c << 1) & 0xFFFF
    return c
n = letters_ok = 0; hits = []
for s in range(1, 28):
    if np.gcd(s, 28) != 1: continue
    for o in range(28):
        for perm in itertools.permutations(range(4)):
            seq = [perm[CORE[(s * i + o) % 28]] for i in range(28)]
            bits = ''.join(format(d, '02b') for d in seq)
            vals = [int(bits[i:i + 5], 2) for i in range(0, 40, 5)]
            n += 1
            if max(vals) > 26: continue
            letters_ok += 1
            txt = ''.join(' ' if v == 0 else chr(64 + v) for v in vals)
            if crc(txt.encode()) == int(bits[40:], 2): hits.append((s, o, perm, txt))
print('streams tried (hem core as canonical order j -> hem slot s*j+o, digit map perm):', n)
print('all 8 values are letters/space:', letters_ok)
print('CRC-16/CCITT-FALSE valid frames: %d  (chance expectation %.3f)' % (len(hits), letters_ok / 65536))
for h in hits: print('  stride %d offset %d map %s -> %r' % h)
