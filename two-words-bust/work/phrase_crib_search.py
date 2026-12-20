"""Known-plaintext test: the OP says this image holds '2 words that are also a phrase'.
For many two-word phrases (pairs of common English words) and several compact encodings that fill
exactly 56 bits (28 base-4 digits), check whether the digit stream equals the hem/gallery stream under
ANY of the 12 strides x 28 offsets and ANY digit relabelling (pattern lookup: exact match required).
Encodings: 8-bit x7 ; 8-bit x5 + CRC-16 (CCITT-FALSE, XMODEM, ARC, KERMIT, MODBUS) ; 7-bit x8 ;
7-bit x5 + CRC-16 (+5 filler bits) ; 6-bit (ASCII-32) x9 (+2) ; 6-bit x6 + CRC-16 (+4) ;
5-bit A1Z26 / A0Z25 / ITA2 x11 (+1) ; 5-bit x8 + CRC-16 ; 5-bit x7 + CRC-16 (+5).
Filler bits: zeros or ones, at the end or at the start.  Prints counts and any exact match."""
import itertools, sys
import numpy as np
CORE = [int(c) for c in '2320202033333223322102000230']
def pattern(seq):
    m = {}; return tuple(m.setdefault(v, len(m)) for v in seq)
P = set()
for s in range(1, 28):
    if np.gcd(s, 28) != 1: continue
    for o in range(28):
        P.add(pattern([CORE[(s * j + o) % 28] for j in range(28)]))
def mk_table(poly, refin):
    tab = []
    for b in range(256):
        if refin:
            rp = int(format(poly, '016b')[::-1], 2); c = b
            for _ in range(8): c = (c >> 1) ^ rp if c & 1 else c >> 1
        else:
            c = b << 8
            for _ in range(8): c = ((c << 1) ^ poly) & 0xFFFF if c & 0x8000 else (c << 1) & 0xFFFF
        tab.append(c)
    return tab
CRCS = {  # name: (poly, init, refin/refout, xorout)
    'CCITT-FALSE': (0x1021, 0xFFFF, 0, 0), 'XMODEM': (0x1021, 0, 0, 0), 'KERMIT': (0x1021, 0, 1, 0),
    'ARC': (0x8005, 0, 1, 0), 'MODBUS': (0x8005, 0xFFFF, 1, 0)}
TABS = {k: mk_table(v[0], v[2]) for k, v in CRCS.items()}
def crc16(data, name):
    poly, init, ref, xo = CRCS[name]; t = TABS[name]; c = init
    if ref:
        for b in data: c = (c >> 8) ^ t[(c ^ b) & 0xFF]
    else:
        for b in data: c = ((c << 8) & 0xFFFF) ^ t[((c >> 8) ^ b) & 0xFF]
    return c ^ xo
ITA2 = {'A': 3, 'B': 25, 'C': 14, 'D': 9, 'E': 1, 'F': 13, 'G': 26, 'H': 20, 'I': 6, 'J': 11, 'K': 15, 'L': 18,
        'M': 28, 'N': 12, 'O': 24, 'P': 22, 'Q': 23, 'R': 10, 'S': 5, 'T': 16, 'U': 7, 'V': 30, 'W': 19, 'X': 29,
        'Y': 21, 'Z': 17, ' ': 4}
def chars5(t, kind):
    if kind == 'a1z26': return ''.join(format(0 if c == ' ' else ord(c) - 64, '05b') for c in t)
    if kind == 'a1z26s27': return ''.join(format(27 if c == ' ' else ord(c) - 64, '05b') for c in t)
    if kind == 'a0z25': return ''.join(format(26 if c == ' ' else ord(c) - 65, '05b') for c in t)
    return ''.join(format(ITA2[c], '05b') for c in t)
def fills(bits):
    k = 56 - len(bits)
    if k < 0: return []
    if k == 0: return [bits]
    return list({bits + '0' * k, bits + '1' * k, '0' * k + bits, '1' * k + bits})
def check(bits):
    d = [int(bits[i:i + 2], 2) for i in range(0, 56, 2)]
    return pattern(d) in P
words = [l.split()[0].upper() for l in open('work/count_1w_top50k.txt')][:2500]
words = [w for w in words if w.isalpha() and (len(w) > 1 or w in ('A', 'I'))]
hits = []; n = 0
def cases(t):
    return {t, t.lower(), t.title(), t.capitalize()}
for a, b in itertools.product(words, repeat=2):
    L = len(a) + len(b)
    if L > 11: continue
    for sep in (' ', ''):
        T = a + sep + b
        if len(T) > 11: continue
        cands = []
        if len(T) == 7:
            for c in cases(T): cands.append(('8bit', c, ''.join(format(ord(x), '08b') for x in c)))
        if len(T) == 5:
            for c in cases(T):
                for nm in CRCS:
                    cands.append(('8bit+' + nm, c, ''.join(format(ord(x), '08b') for x in c) + format(crc16(c.encode(), nm), '016b')))
        if len(T) == 8:
            for c in cases(T): cands.append(('7bit', c, ''.join(format(ord(x), '07b') for x in c)))
        if len(T) <= 5:
            for c in cases(T):
                for nm in ('CCITT-FALSE', 'XMODEM'):
                    for bb in fills(''.join(format(ord(x), '07b') for x in c) + format(crc16(c.encode(), nm), '016b')):
                        cands.append(('7bit+' + nm, c, bb))
        if len(T) == 9:
            for bb in fills(''.join(format(ord(x) - 32, '06b') for x in T)): cands.append(('6bit', T, bb))
        if len(T) <= 6:
            for nm in ('CCITT-FALSE', 'XMODEM'):
                for bb in fills(''.join(format(ord(x) - 32, '06b') for x in T) + format(crc16(T.encode(), nm), '016b')):
                    cands.append(('6bit+' + nm, T, bb))
        for kind in ('a1z26', 'a1z26s27', 'a0z25', 'ita2'):
            if len(T) in (10, 11):
                for bb in fills(chars5(T, kind)): cands.append(('5bit-' + kind, T, bb))
            if len(T) in (7, 8):
                for nm in ('CCITT-FALSE', 'XMODEM'):
                    for bb in fills(chars5(T, kind) + format(crc16(T.encode(), nm), '016b')):
                        cands.append(('5bit-' + kind + '+' + nm, T, bb))
        for enc, txt, bits in cands:
            n += 1
            if len(bits) == 56 and check(bits): hits.append((enc, txt))
print('two-word candidates x encodings tested:', n)
print('exact matches:', len(hits))
for h in hits[:50]: print(h)
