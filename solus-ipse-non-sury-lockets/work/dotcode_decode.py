"""Minimal DotCode decoder (AIM ISS DotCode rev 4.0 structure, tables from zint backend/dotcode.c).
Input: grid of rows of 0/1 (H x W, dots only on (row+col) even positions).
Output: dict with mask, raw codewords, RS status, data codewords, decoded text and a trace."""
import itertools

PAT = [0x155,0x0ab,0x0ad,0x0b5,0x0d5,0x156,0x15a,0x16a,0x1aa,0x0ae,0x0b6,0x0ba,0x0d6,0x0da,0x0ea,0x12b,0x12d,0x135,0x14b,0x14d,
0x153,0x159,0x165,0x169,0x195,0x1a5,0x1a9,0x057,0x05b,0x05d,0x06b,0x06d,0x075,0x097,0x09b,0x09d,0x0a7,0x0b3,0x0b9,0x0cb,
0x0cd,0x0d3,0x0d9,0x0e5,0x0e9,0x12e,0x136,0x13a,0x14e,0x15c,0x166,0x16c,0x172,0x174,0x196,0x19a,0x1a6,0x1ac,0x1b2,0x1b4,
0x1ca,0x1d2,0x1d4,0x05e,0x06e,0x076,0x07a,0x09e,0x0bc,0x0ce,0x0dc,0x0e6,0x0ec,0x0f2,0x0f4,0x117,0x11b,0x11d,0x127,0x133,
0x139,0x147,0x163,0x171,0x18b,0x18d,0x193,0x199,0x1a3,0x1b1,0x1c5,0x1c9,0x1d1,0x02f,0x037,0x03b,0x03d,0x04f,0x067,0x073,
0x079,0x08f,0x0c7,0x0e3,0x0f1,0x11e,0x13c,0x178,0x18e,0x19c,0x1b8,0x1c6,0x1cc]
INV = {p: i for i, p in enumerate(PAT)}
GF = 113

def is_corner(c, r, H, W):
    if c == 0 and r == 0: return True
    if H & 1:
        if (c == W-2 and r == 0) or (c == W-1 and r == 1): return True
    else:
        if c == W-1 and r == 0: return True
    if H & 1:
        if c == 0 and r == H-1: return True
    else:
        if (c == 0 and r == H-2) or (c == 1 and r == H-1): return True
    if (c == W-2 and r == H-1) or (c == W-1 and r == H-2): return True
    return False

def unfold(grid):
    """Inverse of zint dc_fold_dotstream: returns the dot stream (list of bits) and the
    order list [(row,col), ...] giving which cell each stream bit came from."""
    H, W = len(grid), len(grid[0])
    order = []
    if H & 1:   # horizontal folding (row-major, rows flipped)
        for r in range(H):
            for c in range(W):
                if (c + r) % 2 == 0 and not is_corner(c, r, H, W):
                    order.append((H-r-1, c))
        flat = [W-2, H*W-2, 2*W-1, (H-1)*W-1, 0, (H-1)*W]
    else:       # vertical folding (column-major)
        for c in range(W):
            for r in range(H):
                if (c + r) % 2 == 0 and not is_corner(c, r, H, W):
                    order.append((r, c))
        flat = [(H-1)*W-1, (H-2)*W, H*W-2, (H-1)*W+1, W-1, 0]
    for f in flat:
        order.append((f // W, f % W))
    return [grid[r][c] for r, c in order], order

# ---- GF(113) arithmetic, primitive element 3 ----
EXP = [1]*(2*GF); LOG = [0]*GF
for i in range(1, GF-1):
    EXP[i] = EXP[i-1]*3 % GF
for i in range(GF-1, 2*GF): EXP[i] = EXP[i-(GF-1)]
for i in range(GF-1): LOG[EXP[i]] = i
def inv(a): return EXP[(GF-1-LOG[a]) % (GF-1)]

def rs_encode(data, nc):
    """Port of zint dc_rsencode for a single block (enough for symbols < 112 codewords)."""
    from math import prod
    g = rs_generator(nc)
    e = [0]*nc
    for d in data:
        k = (d + e[0]) % GF
        for j in range(nc-1):
            e[j] = (GF - (g[j+1]*k) % GF + e[j+1]) % GF
        e[nc-1] = (GF - (g[nc]*k) % GF) % GF
    return [(GF - x) % GF for x in e]

_GEN = {}
def rs_generator(nc):
    """Generator polynomial with roots 3^1..3^nc (matches zint coefs table; verified in self_test)."""
    if nc in _GEN: return _GEN[nc]
    g = [1]
    for i in range(1, nc+1):
        root = EXP[i]
        ng = [0]*(len(g)+1)
        for j, co in enumerate(g):
            ng[j] = (ng[j] + co) % GF
            ng[j+1] = (ng[j+1] - co*root) % GF
        g = ng
    _GEN[nc] = g
    return g

def poly_eval(cw, x):
    """Evaluate codeword as polynomial, highest degree first."""
    v = 0
    for c in cw: v = (v*x + c) % GF
    return v

def syndromes(cw, nc):
    return [poly_eval(cw, EXP[i]) for i in range(1, nc+1)]

def rs_correct(cw, nc, erasures=()):
    """Correct up to floor((nc - e)/2) errors + e erasures with Berlekamp-Massey + Forney.
    cw: list (highest degree first). Returns (corrected list, error positions) or (None, None)."""
    n = len(cw)
    if len(erasures) > nc: return None, None
    S = syndromes(cw, nc)
    if not any(S) and not erasures: return list(cw), []
    # brute-force-free approach: Berlekamp-Massey with erasure locator init
    def pmul(a, b):
        r = [0]*(len(a)+len(b)-1)
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                r[i+j] = (r[i+j] + x*y) % GF
        return r
    # positions as power: coefficient index i (from start) has degree n-1-i
    Lam = [1]
    for p in erasures:
        Lam = pmul(Lam, [1, (-EXP[n-1-p]) % GF])  # (1 - X_p x), lowest degree first
    # BM (lowest-degree-first polynomials)
    C = Lam[:]; B = Lam[:]; L = len(erasures); m = 1; b = 1
    for k in range(len(erasures), nc):
        d = S[k]
        for i in range(1, L+1):
            if i < len(C): d = (d + C[i]*S[k-i]) % GF
        if d == 0:
            m += 1; continue
        coef = d * inv(b) % GF
        T = C[:]
        shifted = [0]*m + B
        if len(shifted) > len(C): C = C + [0]*(len(shifted)-len(C))
        for i, x in enumerate(shifted): C[i] = (C[i] - coef*x) % GF
        if 2*L <= k + len(erasures):
            L = k + 1 + len(erasures) - L
            B = T; b = d; m = 1
        else:
            m += 1
    while len(C) > 1 and C[-1] == 0: C.pop()
    # Chien search
    pos = []
    for i in range(n):
        Xinv = EXP[(GF-1 - (n-1-i)) % (GF-1)]
        v = 0
        for j, c in enumerate(C): v = (v + c*pow(Xinv, j, GF)) % GF
        if v == 0: pos.append(i)
    if len(pos) != len(C)-1: return None, None
    if 2*(len(pos) - len(erasures)) + len(erasures) > nc: return None, None
    # Forney: Omega = S(x)*Lambda(x) mod x^nc ; with roots 3^1.. (fcr=1)
    Sx = S[:]  # S_1..S_nc as lowest-degree-first S(x)=S1 + S2 x + ...
    Om = pmul(Sx, C)[:nc]
    dC = [(j*C[j]) % GF for j in range(1, len(C))]
    out = list(cw)
    for i in pos:
        X = EXP[(n-1-i) % (GF-1)]; Xinv = inv(X)
        om = sum(c*pow(Xinv, j, GF) for j, c in enumerate(Om)) % GF
        dl = sum(c*pow(Xinv, j, GF) for j, c in enumerate(dC)) % GF
        if dl == 0: return None, None
        mag = (-om * inv(dl)) % GF   # fcr = 1  => e = -Omega(X^-1)/Lambda'(X^-1)
        out[i] = (out[i] - mag) % GF
    if any(syndromes(out, nc)): return None, None
    return out, pos

MASKSTEP = [0, 3, 7, 17]

def decode_codewords(data):
    """Decode DotCode data codewords (after unmasking). Returns (text, trace, gs1flag)."""
    out = []; trace = []; mode = 'C'; i = 0; gs1 = None
    shiftB = 0; shiftC = 0; shiftA = 0; first = True
    while i < len(data):
        v = data[i]
        cur = mode
        if shiftB: cur = 'B'
        elif shiftC: cur = 'C'
        elif shiftA: cur = 'A'
        if cur == 'C':
            if v < 100:
                out.append('%02d' % v); trace.append((v, 'C', 'digits %02d' % v))
                if first and gs1 is None: gs1 = True
            elif v == 100: trace.append((v, 'C', '17xxxxxx10 macro')); out.append('(17)...(10)')
            elif v == 101: mode = 'A'; trace.append((v, 'C', 'Latch A'))
            elif 102 <= v <= 105: shiftB = v - 101; trace.append((v, 'C', 'Shift B x%d' % shiftB)); i += 1; first = False; continue
            elif v == 106: mode = 'B'; trace.append((v, 'C', 'Latch B'))
            elif v == 107:
                trace.append((v, 'C', 'FNC1' + (' (first position: non-GS1 data starting with digits)' if first else ' (GS)')))
                if first: gs1 = False
                else: out.append('\x1d')
            elif v == 108: trace.append((v, 'C', 'FNC2/ECI'))
            elif v == 109: trace.append((v, 'C', 'FNC3'))
            elif v == 110: trace.append((v, 'C', 'Upper Shift A'))
            elif v == 111: trace.append((v, 'C', 'Upper Shift B'))
            elif v == 112: trace.append((v, 'C', 'Binary Latch')); mode = 'X'
            if shiftC: shiftC -= 1
        elif cur == 'B':
            if v < 96: out.append(chr(v + 32)); trace.append((v, 'B', repr(chr(v+32))))
            elif v == 96: out.append('\r\n'); trace.append((v, 'B', 'CRLF'))
            elif v in (97, 98, 99, 100): out.append({97:'\t',98:'\x1c',99:'\x1d',100:'\x1e'}[v]); trace.append((v,'B','ctrl'))
            elif v == 101: shiftA = 1; trace.append((v, 'B', 'Shift A'))
            elif v == 102: mode = 'A'; trace.append((v, 'B', 'Latch A'))
            elif 103 <= v <= 105: shiftC = v - 101; trace.append((v, 'B', 'Shift C x%d' % shiftC))
            elif v == 106: mode = 'C'; trace.append((v, 'B', 'Latch C'))
            elif v == 107: out.append('\x1d'); trace.append((v, 'B', 'FNC1'))
            else: trace.append((v, 'B', 'special %d' % v))
            if shiftB and not (103 <= v <= 105): shiftB -= 1
        elif cur == 'A':
            if v < 64: out.append(chr(v + 32)); trace.append((v, 'A', repr(chr(v+32))))
            elif v < 96: out.append(chr(v - 64)); trace.append((v, 'A', 'ctrl %d' % (v-64)))
            elif v == 106: mode = 'C'; trace.append((v,'A','Latch C'))
            elif v == 102: mode = 'B'; trace.append((v,'A','Latch B'))
            else: trace.append((v, 'A', 'special %d' % v))
            if shiftA: shiftA -= 1
        else:
            trace.append((v, 'X', 'binary')); 
        first = False
        i += 1
    return ''.join(out), trace, gs1

def decode_grid(grid, allow_correct=True):
    H, W = len(grid), len(grid[0])
    stream, order = unfold(grid)
    ndots = H*W//2
    dl = 1
    while 9*((dl+1) + 3 + (dl+1)//2) + 2 <= ndots: dl += 1
    ncw = dl + 3 + dl//2
    mask = stream[0]*2 + stream[1]
    cws = []; bad = []
    for k in range(ncw):
        bits = stream[2+9*k: 2+9*k+9]
        p = int(''.join(map(str, bits)), 2)
        if p in INV: cws.append(INV[p])
        else: cws.append(0); bad.append(k)
    nc = ncw - dl
    full = [mask] + cws   # RS over mask + data + ecc
    S = syndromes(full, nc)
    fixed, pos = (full, []) if not any(S) and not bad else (rs_correct(full, nc, [b+1 for b in bad]) if allow_correct else (None, None))
    res = dict(H=H, W=W, mask=mask, cws=cws, bad_patterns=bad, data_len=dl, ecc_len=nc, syndrome_ok=not any(S) and not bad)
    if fixed is None:
        res['status'] = 'uncorrectable'; use = full
    else:
        res['status'] = 'ok' if not pos else 'corrected %d codeword(s) at %s' % (len(pos), pos)
        use = fixed
    res['corrected_positions'] = pos
    data = [(use[1+j] - j*MASKSTEP[use[0] if fixed else mask]) % GF for j in range(dl)]
    res['data'] = data
    txt, trace, gs1 = decode_codewords(data)
    res['text'] = txt; res['trace'] = trace; res['gs1'] = gs1
    return res

def self_test():
    # check generator matches zint table for nc=7 and nc=3
    assert rs_generator(3) == [1, 74, 12, 62], rs_generator(3)
    assert rs_generator(7) == [1, 111, 56, 17, 92, 1, 28, 15], rs_generator(7)
    print('generator polys match zint table')
if __name__ == '__main__':
    self_test()
