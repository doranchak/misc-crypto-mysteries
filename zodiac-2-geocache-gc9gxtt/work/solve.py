"""Zodiac #2 (GC9GXTT) - final decryption of both cipher versions.

Reading (as in the 1969 Z340): rows 1-9 and rows 10-18 are two 9x17 blocks read along the
knight's-move diagonal (down 1, right 2, wrapping); row 15 carries Zodiac's copy slip (the
symbol that belongs in column 4 was drawn at the end of the row); row 10, columns 12-17 hold a
literal 'LIFE IS' that the diagonal path skips; rows 19-20 are read straight, with the Z340's
reversed words (EFIL WILL EB NA EASY ENO NI ECIDARAP DEATH).
Substitution: homophonic, the Z340 key's homophone counts per letter, each letter's homophones
used in strict rotation (the cycle orders below are what was observed).
"""
import os, sys, json
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
from mkstreams import V, stream340

# letter -> homophones in the order they are used (cycle)
KEYS = {
 'v2': dict(A='RA*5d', B='fH', C='U', D='Ozl', E='.LY%MB', F='&', G='|', H=';', I='#c6t1', L='+TV', M='_',
            N='W/ZDJ', O='>^Ky', P=':)', R='PF(bE', S='kqX-', T='C2Nj3<', U='G7@', V='8', W='S9', Y='p4'),
 'v1': dict(A='Wz:Ef', B='9-', C='1', D='HY2', E='kFO*d.', F='@', G='j', H='<', I='JC7A#', L='6^X', M='&',
            N='GMK+(', O='8)|Z', P='SB', R='ply>N', S='4RPb', T='L;ct53', U='/T_', V='%', W='qU', Y='DV'),
}
# rows 19-20 word reversal (Z340): segment lengths and whether reversed
TAIL_WORDS = [(4, 1), (4, 0), (2, 1), (2, 1), (4, 0), (3, 1), (2, 1), (8, 1), (5, 0)]
def tail_true_order():
    idx = []; p = 0
    for n, rev in TAIL_WORDS:
        seg = list(range(p, p + n)); idx += seg[::-1] if rev else seg; p += n
    return idx
def decrypt(which):
    key = {s: l for l, syms in KEYS[which].items() for s in syms}
    body, lifeis, tail = stream340(V[which])
    order = tail_true_order()
    cipher_true = body + lifeis + ''.join(tail[i] for i in order)
    pt = ''.join(key[c] for c in cipher_true)
    tail_cipher_order = ''.join(key[c] for c in tail)
    return cipher_true, pt, tail_cipher_order
def cycle_violations(which, cipher_true):
    bad = []
    for l, syms in KEYS[which].items():
        seq = [c for c in cipher_true if c in syms]
        for i, c in enumerate(seq):
            if c != syms[i % len(syms)]: bad.append((l, i, c))
    return bad
if __name__ == '__main__':
    res = {}
    for w in ('v1', 'v2'):
        ct, pt, tco = decrypt(w)
        assert len(set(''.join(KEYS[w].values()))) == 63 == len(''.join(KEYS[w].values()))
        bad = cycle_violations(w, ct)
        print(w, 'symbols', len(''.join(KEYS[w].values())), 'cycle violations:', len(bad), bad[:5])
        print(' tail as written:', tco)
        res[w] = dict(plaintext=pt, cipher_in_reading_order=ct, tail_as_written=tco, cycle_violations=len(bad))
    json.dump(res, open(os.path.join(H, '..', 'results', 'solution.json'), 'w'), indent=1)

def encrypt(which, pt):
    """Re-encipher a 340-letter plaintext (true order) the way the cache cipher was built; returns 20 rows."""
    cyc = KEYS[which]; cnt = {l: 0 for l in cyc}; sym = []
    for l in pt:
        sym.append(cyc[l][cnt[l] % len(cyc[l])]); cnt[l] += 1
    body, lifeis, tail_true = sym[:300], sym[300:306], sym[306:]
    order = tail_true_order(); tail = [None] * 34
    for k, i in enumerate(order): tail[i] = tail_true[k]
    g = [[None] * 17 for _ in range(20)]
    LIFE = [(9, c) for c in range(11, 17)]
    for c_, s in zip(LIFE, lifeis): g[c_[0]][c_[1]] = s
    it = iter(body)
    for s0 in (0, 9):
        r = c0 = 0
        for i in range(153):
            if not (s0 == 9 and (s0 + r, c0) in LIFE): g[s0 + r][c0] = next(it)
            r = (r + 1) % 9; c0 = (c0 + 2) % 17
    row = g[14]; g[14] = row[:3] + row[4:] + [row[3]]          # Zodiac's row-15 copy slip
    g[18] = tail[:17]; g[19] = tail[17:]
    return [''.join(r) for r in g]
if __name__ == '__main__':
    for w in ('v1', 'v2'):
        rows = encrypt(w, res[w]['plaintext'])
        orig = [V[w][i:i + 17] for i in range(0, 340, 17)]
        same = sum(a == b for r1, r2 in zip(rows, orig) for a, b in zip(r1, r2))
        print(w, 're-encipherment matches the cache cipher in', same, 'of 340 cells')
