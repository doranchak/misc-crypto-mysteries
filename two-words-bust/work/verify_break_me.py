"""Verify the crib hit 'BREAK ME': 5-bit A1Z26 letters (space = 0) + CRC-16/CCITT-FALSE of the ASCII text,
as 28 base-4 digits, against the hem core and all five MOD-L gallery images."""
import json, os, itertools
import numpy as np
MODL = next(p for p in ('../mod-l-challenge', '../../mod-l-challenge') if os.path.isdir(p))

def crc16_ccitt_false(data):
    c = 0xFFFF
    for b in data:
        c ^= b << 8
        for _ in range(8):
            c = ((c << 1) ^ 0x1021) & 0xFFFF if c & 0x8000 else (c << 1) & 0xFFFF
    return c

def frame_bits(text):
    letters = ''.join(format(0 if ch == ' ' else ord(ch) - 64, '05b') for ch in text)
    crc = crc16_ccitt_false(text.encode('ascii'))
    return letters, format(crc, '016b'), crc

def digits(bits): return [int(bits[i:i + 2], 2) for i in range(0, len(bits), 2)]

text = 'BREAK ME'
lb, cb, crc = frame_bits(text)
T = digits(lb + cb)
S = json.load(open('results/hem_slots.json'))
H = S['digits']; CORE = H[2:30]
out = []
out.append('text %r -> A1Z26 values %s' % (text, [0 if ch == ' ' else ord(ch) - 64 for ch in text]))
out.append('5-bit letters: ' + ' '.join(lb[i:i + 5] for i in range(0, 40, 5)))
out.append('CRC-16/CCITT-FALSE(b%r) = 0x%04X = %s' % (text, crc, cb))
out.append('56 bits as base-4 digits (canonical T): ' + ''.join(map(str, T)))
out.append('hem core (slots 2-29):                  ' + ''.join(map(str, CORE)))
# find all arrangements hem_core[(s*i+o)%28] = f(T[i])
found = []
for s in range(1, 28):
    if np.gcd(s, 28) != 1: continue
    for o in range(28):
        f = {}; ok = True
        for i in range(28):
            a, b = T[i], CORE[(s * i + o) % 28]
            if f.setdefault(a, b) != b: ok = False; break
        if ok and len(set(f.values())) == len(f): found.append((s, o, [f[d] for d in range(4)]))
out.append('hem arrangement(s): ' + '; '.join('hem core slot = %d*i + %d (mod 28), canonical digit 0123 -> hem %s' % (s, o, ''.join(map(str, m))) for s, o, m in found))
# direct reading: hem left to right with the inverse map
for s, o, m in found:
    inv = {v: k for k, v in enumerate(m)}
    seq = [inv[CORE[(s * i + o) % 28]] for i in range(28)]
    bits = ''.join(format(d, '02b') for d in seq)
    vals = [int(bits[i:i + 5], 2) for i in range(0, 40, 5)]
    txt = ''.join(' ' if v == 0 else chr(64 + v) for v in vals)
    c2 = int(bits[40:], 2)
    out.append('decoding the hem back: letters %s -> %r ; CRC field 0x%04X, CRC-16/CCITT-FALSE(%r) = 0x%04X -> %s'
               % (vals, txt, c2, txt, crc16_ccitt_false(txt.encode()), 'MATCH' if c2 == crc16_ccitt_false(txt.encode()) else 'no'))
# gallery images
T5 = json.load(open(MODL + '/results/transcription.json'))
for name in ['gallery1_triangle', 'gallery2_star', 'gallery3_ring', 'gallery4_blob', 'gallery5_spiral']:
    B = T5[name]['levels']; res = []
    for s in range(1, 28):
        if np.gcd(s, 28) != 1: continue
        for o in range(28):
            f = {}; ok = True
            for i in range(28):
                a, b = T[i], B[(s * i + o) % 28]
                if f.setdefault(a, b) != b: ok = False; break
            if ok and len(set(f.values())) == len(f): res.append((s, o, ''.join(str(f[d]) for d in range(4))))
    out.append('%-18s slot = s*i + o: %s' % (name, res))
# pads in canonical labels
for s, o, m in found:
    inv = {v: k for k, v in enumerate(m)}
    out.append('pads in canonical labels: left %s, right %s' % (''.join(str(inv[d]) for d in H[:2]), ''.join(str(inv[d]) for d in H[30:])))
open('results/break_me_verify.txt', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
