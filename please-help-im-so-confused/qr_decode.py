#!/usr/bin/env python3
"""
Minimal QR decoder (version 1, 21x21) used to read the code hidden in the glyphs.

decode(matrix) -> dict(ecl, mask, errors_corrected, mode, text, ...)
matrix[y][x] is truthy for a dark module.  Raises ValueError if it does not decode.
"""
SIZE = 21
ECL_BITS = {1: "L", 0: "M", 3: "Q", 2: "H"}
DATA_CW = {"L": 19, "M": 16, "Q": 13, "H": 9}          # version 1, one block
ALNUM = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:"

# ---------------------------------------------------------------- GF(256)
EXP, LOG = [0] * 512, [0] * 256
_x = 1
for _i in range(255):
    EXP[_i] = _x
    LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    EXP[_i] = EXP[_i - 255]


def gmul(a, b):
    return 0 if a == 0 or b == 0 else EXP[LOG[a] + LOG[b]]


def poly_eval(p, x):                     # p[0] is the highest-degree coefficient
    y = 0
    for c in p:
        y = gmul(y, x) ^ c
    return y


def rs_syndromes(cw, nec):
    return [poly_eval(cw, EXP[i]) for i in range(nec)]


def rs_correct(cw, nec):
    """Berlekamp-Massey + Chien + Forney.  Returns (corrected codewords, n_errors)."""
    synd = rs_syndromes(cw, nec)
    if not any(synd):
        return cw[:], 0
    # Berlekamp-Massey (Lambda stored low-degree first)
    lam, b, L, m, bb = [1], [1], 0, 1, 1
    for n in range(nec):
        d = synd[n]
        for i in range(1, L + 1):
            if i < len(lam):
                d ^= gmul(lam[i], synd[n - i])
        if d == 0:
            m += 1
            continue
        t = lam[:]
        coef = gmul(d, EXP[255 - LOG[bb]])
        lam = lam + [0] * max(0, len(b) + m - len(lam))
        for i, bi in enumerate(b):
            lam[i + m] ^= gmul(coef, bi)
        if 2 * L <= n:
            L, b, bb, m = n + 1 - L, t, d, 1
        else:
            m += 1
    n = len(cw)
    pos = [n - 1 - i for i in range(n)
           if poly_eval(lam[::-1], EXP[(255 - i) % 255]) == 0]
    if len(pos) != L:
        raise ValueError("uncorrectable")
    # Forney
    omega = [0] * nec
    for i in range(nec):
        for j in range(min(i + 1, len(lam))):
            omega[i] ^= gmul(lam[j], synd[i - j])
    out = cw[:]
    for p in pos:
        i = n - 1 - p
        xinv = EXP[(255 - i) % 255]
        num = 0
        for k, c in enumerate(omega):
            num ^= gmul(c, EXP[(LOG[xinv] * k) % 255] if xinv else 0)
        den = 0
        for k in range(1, len(lam), 2):
            den ^= gmul(lam[k], EXP[(LOG[xinv] * (k - 1)) % 255])
        if den == 0:
            raise ValueError("uncorrectable")
        out[p] ^= gmul(EXP[i], gmul(num, EXP[255 - LOG[den]]))
    if any(rs_syndromes(out, nec)):
        raise ValueError("uncorrectable")
    return out, len(pos)


# ------------------------------------------------------------- QR structure
def _bch_format(data5):
    rem = data5
    for _ in range(10):
        rem = (rem << 1) ^ ((rem >> 9) * 0x537)
    return ((data5 << 10) | rem) ^ 0x5412


def read_format(m):
    c1 = ([m[i][8] for i in range(6)] + [m[7][8], m[8][8], m[8][7]] +
          [m[8][14 - i] for i in range(9, 15)])
    c2 = ([m[8][SIZE - 1 - i] for i in range(8)] + [m[SIZE - 15 + i][8] for i in range(8, 15)])
    w1 = sum(int(bool(b)) << i for i, b in enumerate(c1))
    w2 = sum(int(bool(b)) << i for i, b in enumerate(c2))
    best = None
    for d in range(32):
        f = _bch_format(d)
        dist = min(bin(f ^ w1).count("1"), bin(f ^ w2).count("1"))
        if best is None or dist < best[0]:
            best = (dist, d)
    if best[0] > 3:
        raise ValueError("format info unreadable")
    return ECL_BITS[best[1] >> 3], best[1] & 7, best[0]


def is_function(y, x):
    if (y < 9 and x < 9) or (y < 9 and x >= SIZE - 8) or (y >= SIZE - 8 and x < 9):
        return True
    return y == 6 or x == 6


MASKS = [
    lambda y, x: (x + y) % 2 == 0,
    lambda y, x: y % 2 == 0,
    lambda y, x: x % 3 == 0,
    lambda y, x: (x + y) % 3 == 0,
    lambda y, x: (x // 3 + y // 2) % 2 == 0,
    lambda y, x: x * y % 2 + x * y % 3 == 0,
    lambda y, x: (x * y % 2 + x * y % 3) % 2 == 0,
    lambda y, x: ((x + y) % 2 + x * y % 3) % 2 == 0,
]


def data_path():
    """(y, x) of the data modules in reading order."""
    out = []
    right = SIZE - 1
    while right >= 1:
        if right == 6:
            right = 5
        for vert in range(SIZE):
            for j in range(2):
                x = right - j
                up = ((right + 1) & 2) == 0
                y = SIZE - 1 - vert if up else vert
                if not is_function(y, x):
                    out.append((y, x))
        right -= 2
    return out


def codewords(m, mask):
    bits = [int(bool(m[y][x])) ^ int(MASKS[mask](y, x)) for y, x in data_path()]
    assert len(bits) == 208, len(bits)
    return [int("".join(map(str, bits[i:i + 8])), 2) for i in range(0, 208, 8)]


def parse(cw_data):
    bits = "".join(f"{c:08b}" for c in cw_data)
    p, out, modes = 0, [], []
    while p + 4 <= len(bits):
        mode = int(bits[p:p + 4], 2)
        p += 4
        if mode == 0:
            break
        if mode == 7:                                   # ECI designator (1-byte form)
            eci = int(bits[p:p + 8], 2); p += 8
            modes.append(f"ECI {eci}")
            continue
        if mode == 4:                                   # byte
            n = int(bits[p:p + 8], 2); p += 8
            out.append(bytes(int(bits[p + 8 * i:p + 8 * i + 8], 2) for i in range(n)))
            p += 8 * n
            modes.append("byte")
        elif mode == 2:                                 # alphanumeric
            n = int(bits[p:p + 9], 2); p += 9
            s = ""
            for _ in range(n // 2):
                v = int(bits[p:p + 11], 2); p += 11
                s += ALNUM[v // 45] + ALNUM[v % 45]
            if n % 2:
                s += ALNUM[int(bits[p:p + 6], 2)]; p += 6
            out.append(s.encode())
            modes.append("alphanumeric")
        elif mode == 1:                                 # numeric
            n = int(bits[p:p + 10], 2); p += 10
            s = ""
            for _ in range(n // 3):
                s += f"{int(bits[p:p + 10], 2):03d}"; p += 10
            if n % 3 == 2:
                s += f"{int(bits[p:p + 7], 2):02d}"; p += 7
            elif n % 3 == 1:
                s += f"{int(bits[p:p + 4], 2):d}"; p += 4
            out.append(s.encode())
            modes.append("numeric")
        else:
            raise ValueError(f"unsupported mode {mode}")
    return b"".join(out).decode("utf-8", "replace"), modes


def decode(m):
    ecl, mask, fdist = read_format(m)
    cw = codewords(m, mask)
    nd = DATA_CW[ecl]
    fixed, nerr = rs_correct(cw, len(cw) - nd)
    text, modes = parse(fixed[:nd])
    return {"ecl": ecl, "mask": mask, "format_bit_errors": fdist,
            "rs_errors_corrected": nerr, "modes": modes, "text": text,
            "codewords": cw, "data_codewords": nd}


if __name__ == "__main__":
    import json, sys
    mat = json.load(open(sys.argv[1]))["matrix"]
    print(json.dumps(decode(mat), indent=1))
