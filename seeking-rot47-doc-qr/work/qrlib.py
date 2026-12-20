# Minimal QR (version 1-3) structure helpers: function patterns, format info, masks,
# codeword placement and data-segment parsing.  Pure Python/numpy.
import numpy as np

ALIGN = {1: [], 2: [6, 18], 3: [6, 22]}
# (total codewords, ec codewords per block, blocks) for versions 1-3, levels L,M,Q,H
EC = {1: {'L': (26, 7, 1), 'M': (26, 10, 1), 'Q': (26, 13, 1), 'H': (26, 17, 1)},
      2: {'L': (44, 10, 1), 'M': (44, 16, 1), 'Q': (44, 22, 1), 'H': (44, 28, 1)},
      3: {'L': (70, 15, 1), 'M': (70, 26, 1), 'Q': (70, 18, 2), 'H': (70, 22, 2)}}
ECBITS = {'L': 1, 'M': 0, 'Q': 3, 'H': 2}


def size(ver):
    return 17 + 4 * ver


def function_map(ver):
    """returns (known, value, fmt_positions)
    known[i,j]=True for finder/separator/timing/alignment/dark module;
    value[i,j]=1 for dark; fmt_positions = two lists of 15 (row,col) for format bits 14..0"""
    n = size(ver)
    known = np.zeros((n, n), bool)
    val = np.zeros((n, n), int)

    def finder(r, c):
        for i in range(-1, 8):
            for j in range(-1, 8):
                rr, cc = r + i, c + j
                if 0 <= rr < n and 0 <= cc < n:
                    known[rr, cc] = True
                    d = 0 <= i <= 6 and 0 <= j <= 6 and (i in (0, 6) or j in (0, 6) or (2 <= i <= 4 and 2 <= j <= 4))
                    val[rr, cc] = int(d)
    finder(0, 0); finder(0, n - 7); finder(n - 7, 0)
    for k in range(8, n - 8):
        known[6, k] = known[k, 6] = True
        val[6, k] = val[k, 6] = int(k % 2 == 0)
    al = ALIGN[ver]
    for r in al:
        for c in al:
            if known[r, c]:
                continue
            for i in range(-2, 3):
                for j in range(-2, 3):
                    known[r + i, c + j] = True
                    val[r + i, c + j] = int(max(abs(i), abs(j)) != 1)
    known[4 * ver + 9, 8] = True; val[4 * ver + 9, 8] = 1
    # format info positions, bit index 14 (MSB) .. 0
    f1 = [(8, c) for c in (0, 1, 2, 3, 4, 5, 7, 8)] + [(r, 8) for r in (7, 5, 4, 3, 2, 1, 0)]
    f2 = [(r, 8) for r in range(n - 1, n - 8, -1)] + [(8, c) for c in range(n - 8, n)]
    # standard: bits 0..14 ; f1 lists bit 14 first? Use ISO order: copy 1 bit i at:
    # i=0..5 -> (8,i)? (ISO: bits 14..9 along row 8 cols 0..5). We store MSB-first lists.
    return known, val, f1, f2


FORMAT_MASK = 0b101010000010010


def bch_format(data5):
    g = 0b10100110111
    v = data5 << 10
    for i in range(14, 9, -1):
        if v & (1 << i):
            v ^= g << (i - 10)
    return ((data5 << 10) | v) ^ FORMAT_MASK


ALL_FORMATS = {bch_format(d): d for d in range(32)}


def decode_format(bits15):
    """bits15: int (MSB first). returns (ec_level, mask, distance) of nearest valid"""
    best = min(ALL_FORMATS, key=lambda c: bin(c ^ bits15).count('1'))
    d = ALL_FORMATS[best]
    ecl = {v: k for k, v in ECBITS.items()}[d >> 3]
    return ecl, d & 7, bin(best ^ bits15).count('1'), best


MASKS = [lambda i, j: (i + j) % 2 == 0, lambda i, j: i % 2 == 0, lambda i, j: j % 3 == 0,
         lambda i, j: (i + j) % 3 == 0, lambda i, j: (i // 2 + j // 3) % 2 == 0,
         lambda i, j: (i * j) % 2 + (i * j) % 3 == 0, lambda i, j: ((i * j) % 2 + (i * j) % 3) % 2 == 0,
         lambda i, j: ((i + j) % 2 + (i * j) % 3) % 2 == 0]


def data_positions(ver):
    """module coordinates of data bits in placement order (zigzag), excluding format areas"""
    n = size(ver)
    known, val, f1, f2 = function_map(ver)
    reserved = known.copy()
    for (r, c) in f1 + f2:
        reserved[r, c] = True
    pos = []
    j = n - 1
    upward = True
    while j > 0:
        if j == 6:
            j -= 1
        rows = range(n - 1, -1, -1) if upward else range(n)
        for i in rows:
            for c in (j, j - 1):
                if not reserved[i, c]:
                    pos.append((i, c))
        upward = not upward
        j -= 2
    return pos


def read_codewords(grid, ver, mask):
    pos = data_positions(ver)
    bits = [grid[i, j] ^ int(MASKS[mask](i, j)) for (i, j) in pos]
    total = EC[ver]['L'][0]
    cws = []
    for k in range(total):
        b = bits[8 * k:8 * k + 8]
        cws.append(int(''.join(map(str, b)), 2))
    return cws, pos


def parse_data(data, ver):
    bits = ''.join(f'{b:08b}' for b in data)
    p = 0
    out = []
    ALNUM = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:'
    while p + 4 <= len(bits):
        mode = int(bits[p:p + 4], 2); p += 4
        if mode == 0:
            break
        if mode == 4:   # byte
            ln = int(bits[p:p + 8], 2); p += 8
            bs = bytes(int(bits[p + 8 * k:p + 8 * k + 8], 2) for k in range(ln)); p += 8 * ln
            out.append(('byte', bs))
        elif mode == 2:  # alnum
            ln = int(bits[p:p + 9], 2); p += 9
            s = ''
            for k in range(ln // 2):
                v = int(bits[p:p + 11], 2); p += 11
                s += ALNUM[v // 45] + ALNUM[v % 45]
            if ln % 2:
                s += ALNUM[int(bits[p:p + 6], 2)]; p += 6
            out.append(('alnum', s))
        elif mode == 1:  # numeric
            ln = int(bits[p:p + 10], 2); p += 10
            s = ''
            for k in range(ln // 3):
                s += '%03d' % int(bits[p:p + 10], 2); p += 10
            r = ln % 3
            if r == 2:
                s += '%02d' % int(bits[p:p + 7], 2); p += 7
            elif r == 1:
                s += '%d' % int(bits[p:p + 4], 2); p += 4
            out.append(('num', s))
        else:
            out.append(('mode?', mode))
            break
    return out
