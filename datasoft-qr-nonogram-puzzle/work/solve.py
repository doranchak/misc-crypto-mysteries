#!/usr/bin/env python3
"""Solve the DataSoft / Social Explorer 2015 job puzzle: complete a 21x21 QR code.

Rules (from the puzzle image): every row and column has a clue = the number
of black modules it has in the finished code.  The given grid is the
puzzle's own data file (src/job-2015-puzzle.txt).  Given black modules stay
black; the solver adds black modules.

Method
1. Version-1 QR function patterns (finders, separators, timing lines, dark
   module) are fixed by the standard, so they are filled in first.
2. The 15-bit format word must be one of 32 valid BCH words, written twice.
   Each is tried; a word is kept only if it never puts white where the
   puzzle already has black.
3. The remaining missing black modules can only go in data cells whose row
   and column are both still short.  Every such fill that meets all 42
   clues exactly is enumerated (backtracking, row by row, with column
   capacity pruning).
4. Each fill is unmasked and its 26 codewords are run through Reed-Solomon
   error correction for the EC level in the format word (as a phone scanner
   would).  The raw and corrected readings are both reported, together with
   the modules the correction flips.
"""
import itertools
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from puzzle_data import GRID, ROWS, COLUMNS, N

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "results")

# ---------------------------------------------------------------- GF(256) / RS
EXP = [0] * 512
LOG = [0] * 256
x = 1
for i in range(255):
    EXP[i] = x
    LOG[x] = i
    x <<= 1
    if x & 0x100:
        x ^= 0x11D
for i in range(255, 512):
    EXP[i] = EXP[i - 255]


def gmul(a, b):
    return 0 if a == 0 or b == 0 else EXP[LOG[a] + LOG[b]]


def syndromes(cw, nsym):
    out = []
    for i in range(nsym):
        s = 0
        for c in cw:
            s = gmul(s, EXP[i]) ^ c
        out.append(s)
    return out


def gpow(a, n):
    return 1 if n == 0 else (0 if a == 0 else EXP[(LOG[a] * n) % 255])


def ginv(a):
    return EXP[255 - LOG[a]]


def poly_eval(p, x):
    y = 0
    for c in p:
        y = gmul(y, x) ^ c
    return y


def rs_correct(cw, nsym):
    """Correct up to nsym//2 symbol errors (Berlekamp-Massey, root search, linear solve).

    cw[0] is the highest-degree coefficient.  Returns (fixed codewords, error
    positions) or (None, None) if the word cannot be corrected.
    """
    synd = syndromes(cw, nsym)
    if not any(synd):
        return list(cw), []
    S = [0] + synd  # S[k+1] = syndrome k; S[0] = 0 pad keeps indices non-negative
    err_loc, old_loc = [1], [1]
    for i in range(nsym):
        k = i + 1
        delta = S[k]
        for j in range(1, len(err_loc)):
            delta ^= gmul(err_loc[-(j + 1)], S[k - j])
        old_loc = old_loc + [0]
        if delta:
            if len(old_loc) > len(err_loc):
                new_loc = [gmul(c, delta) for c in old_loc]
                old_loc = [gmul(c, ginv(delta)) for c in err_loc]
                err_loc = new_loc
            scaled = [gmul(c, delta) for c in old_loc]
            width = max(len(err_loc), len(scaled))
            a = [0] * (width - len(err_loc)) + err_loc
            b = [0] * (width - len(scaled)) + scaled
            err_loc = [x ^ y for x, y in zip(a, b)]
    while err_loc and err_loc[0] == 0:
        err_loc.pop(0)
    nerr = len(err_loc) - 1
    if nerr < 1 or nerr * 2 > nsym:
        return None, None
    n = len(cw)
    pos = []
    for poly in (err_loc, err_loc[::-1]):  # accept either coefficient order
        cand = [p_ for p_ in range(n) if poly_eval(poly, gpow(2, (255 - (n - 1 - p_)) % 255)) == 0]
        if len(cand) == nerr:
            pos = cand
            break
    if len(pos) != nerr:
        return None, None
    # error values: solve S_i = sum_k e_k X_k^i  (X_k = alpha^(n-1-p_k))
    xs = [gpow(2, n - 1 - p_) for p_ in pos]
    m = len(xs)
    rows = [[gpow(x, i) for x in xs] + [synd[i]] for i in range(nsym)]
    r = 0
    for c in range(m):
        piv = next((i for i in range(r, nsym) if rows[i][c]), None)
        if piv is None:
            return None, None
        rows[r], rows[piv] = rows[piv], rows[r]
        inv = ginv(rows[r][c])
        rows[r] = [gmul(v, inv) for v in rows[r]]
        for i in range(nsym):
            if i != r and rows[i][c]:
                f = rows[i][c]
                rows[i] = [v ^ gmul(f, w) for v, w in zip(rows[i], rows[r])]
        r += 1
    fixed = list(cw)
    for i, p_ in enumerate(pos):
        fixed[p_] ^= rows[i][m]
    if any(syndromes(fixed, nsym)):
        return None, None
    return fixed, pos

# ---------------------------------------------------------------- QR layout
EC_BITS = {0b01: "L", 0b00: "M", 0b11: "Q", 0b10: "H"}
EC_V1 = {"L": (19, 7), "M": (16, 10), "Q": (13, 13), "H": (9, 17)}  # data, ec codewords


def bch_format(data5):
    v = data5 << 10
    g = 0b10100110111
    for i in range(14, 9, -1):
        if v & (1 << i):
            v ^= g << (i - 10)
    return ((data5 << 10) | v) ^ 0b101010000010010


FORMATS = {}
for ec in (0, 1, 2, 3):
    for mask in range(8):
        FORMATS[(EC_BITS[ec], mask)] = bch_format((ec << 3) | mask)

# format bit i (0 = least significant) positions, copy 1 and copy 2 (ISO 18004)
FMT1 = [(0, 8), (1, 8), (2, 8), (3, 8), (4, 8), (5, 8), (7, 8), (8, 8), (8, 7), (8, 5), (8, 4), (8, 3), (8, 2), (8, 1), (8, 0)]
FMT2 = [(8, 20), (8, 19), (8, 18), (8, 17), (8, 16), (8, 15), (8, 14), (8, 13), (14, 8), (15, 8), (16, 8), (17, 8), (18, 8), (19, 8), (20, 8)]
# (row, col) of format bit i (bit 0 = LSB), as in ISO/IEC 18004 and Nayuki's reference generator


def function_cells():
    fixed = {}
    for (r0, c0) in ((0, 0), (0, 14), (14, 0)):
        for r in range(-1, 8):
            for c in range(-1, 8):
                rr, cc = r0 + r, c0 + c
                if 0 <= rr < N and 0 <= cc < N:
                    inside = 0 <= r <= 6 and 0 <= c <= 6
                    ring = inside and (r in (0, 6) or c in (0, 6))
                    core = 2 <= r <= 4 and 2 <= c <= 4
                    fixed[(rr, cc)] = 1 if (ring or core) else 0
    for i in range(8, 13):
        fixed[(6, i)] = 1 if i % 2 == 0 else 0
        fixed[(i, 6)] = 1 if i % 2 == 0 else 0
    fixed[(13, 8)] = 1  # dark module, version 1
    return fixed


MASKS = [
    lambda r, c: (r + c) % 2 == 0,
    lambda r, c: r % 2 == 0,
    lambda r, c: c % 3 == 0,
    lambda r, c: (r + c) % 3 == 0,
    lambda r, c: (r // 2 + c // 3) % 2 == 0,
    lambda r, c: (r * c) % 2 + (r * c) % 3 == 0,
    lambda r, c: ((r * c) % 2 + (r * c) % 3) % 2 == 0,
    lambda r, c: ((r + c) % 2 + (r * c) % 3) % 2 == 0,
]


def data_order(reserved):
    """Module positions in data-bit order (upward/downward zigzag)."""
    order = []
    c = N - 1
    upward = True
    while c > 0:
        if c == 6:
            c -= 1
        rows = range(N - 1, -1, -1) if upward else range(N)
        for r in rows:
            for cc in (c, c - 1):
                if (r, cc) not in reserved:
                    order.append((r, cc))
        upward = not upward
        c -= 2
    return order


def decode_bits(bits, ndata):
    """Decode QR data codewords (numeric/alnum/byte modes) for version 1."""
    pos = 0

    def take(n):
        nonlocal pos
        v = int("".join(map(str, bits[pos:pos + n])), 2)
        pos += n
        return v
    out = []
    segs = []
    limit = ndata * 8
    alnum = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:"
    while pos + 4 <= limit:
        mode = take(4)
        if mode == 0:
            break
        if mode == 0b0100:
            n = take(8)
            s = bytes(take(8) for _ in range(n)).decode("utf-8", "replace")
            segs.append(("byte", n, s))
        elif mode == 0b0010:
            n = take(9)
            s = ""
            for _ in range(n // 2):
                v = take(11)
                s += alnum[v // 45] + alnum[v % 45]
            if n % 2:
                s += alnum[take(6)]
            segs.append(("alphanumeric", n, s))
        elif mode == 0b0001:
            n = take(10)
            s = ""
            for _ in range(n // 3):
                s += "%03d" % take(10)
            if n % 3 == 2:
                s += "%02d" % take(7)
            elif n % 3 == 1:
                s += "%d" % take(4)
            segs.append(("numeric", n, s))
        else:
            segs.append(("unknown mode %d" % mode, 0, ""))
            break
        out.append(segs[-1][2])
    return "".join(out), segs


def main():
    fixed = function_cells()
    reserved = set(fixed) | set(FMT1) | set(FMT2)
    order = data_order(reserved)
    assert len(order) == 26 * 8, len(order)

    results = []
    log = []
    for (ec, mask), word in sorted(FORMATS.items()):
        g = [row[:] for row in GRID]
        ok = True
        for (r, c), v in fixed.items():
            if g[r][c] == 1 and v == 0:
                ok = False
            g[r][c] = v
        for i in range(15):
            b = (word >> i) & 1
            for (r, c) in (FMT1[i], FMT2[i]):
                if GRID[r][c] == 1 and b == 0:
                    ok = False
                g[r][c] = b
        if not ok:
            continue
        rd = [ROWS[r] - sum(g[r]) for r in range(N)]
        cd = [COLUMNS[c] - sum(g[r][c] for r in range(N)) for c in range(N)]
        if any(v < 0 for v in rd + cd) or sum(rd) != sum(cd):
            log.append(f"format {ec}-{mask}: consistent with givens but clue counts exceeded")
            continue
        cand = {r: [c for c in range(N) if (r, c) not in reserved and g[r][c] == 0 and cd[c] > 0] for r in range(N)}
        # enumerate fills row by row
        fills = []
        colleft = cd[:]

        def rec(r, chosen):
            if r == N:
                if all(v == 0 for v in colleft):
                    fills.append(list(chosen))
                return
            need = rd[r]
            opts = [c for c in cand[r] if colleft[c] > 0]
            if need > len(opts):
                return
            for combo in itertools.combinations(opts, need):
                for c in combo:
                    colleft[c] -= 1
                # prune: remaining column demand must fit remaining row supply
                if sum(colleft) == sum(rd[r + 1:]):
                    rec(r + 1, chosen + [(r, c) for c in combo])
                for c in combo:
                    colleft[c] += 1
        rec(0, [])
        ndata, nec = EC_V1[ec]
        good = 0
        for fill in fills:
            h = [row[:] for row in g]
            for (r, c) in fill:
                h[r][c] = 1
            bits = [h[r][c] ^ (1 if MASKS[mask](r, c) else 0) for (r, c) in order]
            cw = [int("".join(map(str, bits[i * 8:(i + 1) * 8])), 2) for i in range(26)]
            raw_text, _ = decode_bits(bits, ndata)
            corr, errpos = rs_correct(cw, nec)
            if corr is None:
                log.append(f"  fill {fill}: not correctable")
                continue
            good += 1
            fbits = [int(b) for x in corr for b in format(x, "08b")]
            text, segs = decode_bits(fbits, ndata)
            perfect = [row[:] for row in h]
            changed = []
            for k, (r, c) in enumerate(order):
                v = fbits[k] ^ (1 if MASKS[mask](r, c) else 0)
                if v != perfect[r][c]:
                    changed.append((r, c, perfect[r][c], v))
                    perfect[r][c] = v
            results.append({"ec": ec, "mask": mask, "format_word": format(word, "015b"),
                            "added": fill, "codewords": cw, "syndromes": syndromes(cw, nec),
                            "raw_text": raw_text, "corrected_codewords": corr, "error_codewords": errpos,
                            "corrected_modules": changed, "text": text, "segments": segs,
                            "grid": h, "perfect_grid": perfect,
                            "perfect_row_counts": [sum(r_) for r_ in perfect],
                            "perfect_col_counts": [sum(perfect[r_][c_] for r_ in range(N)) for c_ in range(N)]})
        log.append(f"format {ec}-{mask}: {len(fills)} fills meet all clues, {good} decodable with error correction")

    print("\n".join(log))
    print(f"\nsolutions: {len(results)}")
    for s in results:
        print(f"EC {s['ec']}, mask {s['mask']}, format {s['format_word']}; data modules added by the clues: {s['added']}")
        print("raw read (no error correction):", repr(s["raw_text"]), " syndromes:", s["syndromes"])
        print("codewords corrected by Reed-Solomon:", s["error_codewords"], " modules flipped:", s["corrected_modules"])
        print("decoded:", s["text"])
        print("perfect code row counts vs clues:", [a - b for a, b in zip(s["perfect_row_counts"], ROWS)])
        print("perfect code col counts vs clues:", [a - b for a, b in zip(s["perfect_col_counts"], COLUMNS)])
        for row in s["grid"]:
            print("".join("#" if v else "." for v in row))
    json.dump({"solutions": results, "log": log}, open(os.path.join(OUT, "solution.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
