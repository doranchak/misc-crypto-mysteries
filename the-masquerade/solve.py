#!/usr/bin/env python3
"""
The Masquerade — solution.

Method (from the r/codes thread, reproduced and checked here):
  1. take the 49 tiles in reading order of cipher.png (symbol 1..49, the empty first slot skipped)
  2. lay them out as a 7x7 square, row by row, STARTING AT SYMBOL 29 and wrapping 49 -> 1
  3. each tile is a 3x3 block of QR modules: its nine node positions, lit = dark module
     (this is the "invert black/white" step; the strokes joining lit dots add nothing)
  4. the 21x21 result is a version-1 QR code

Writes solution.json (matrix, decode result, sweep over all 49 starting symbols) and qr.png.
"""
import json
import os

import analysis as A
import qr_decode as Q

HERE = os.path.dirname(os.path.abspath(__file__))
START = 29                                   # symbol number, 1-indexed


def tile_bits(glyph):
    """3x3 lit-node pattern of a 5x5 glyph lattice."""
    return [[glyph[2 * j][2 * i] for i in range(3)] for j in range(3)]


def build(glyphs, start):
    m = [[0] * 21 for _ in range(21)]
    for t in range(49):
        g = glyphs[(start - 1 + t) % 49]
        tr, tc = divmod(t, 7)
        b = tile_bits(g)
        for j in range(3):
            for i in range(3):
                m[3 * tr + j][3 * tc + i] = b[j][i]
    return m


def structure_score(m):
    """matches against the ideal finder patterns (3 x 49 modules) and timing patterns (10)"""
    n = 0
    for y0, x0 in ((0, 0), (0, 14), (14, 0)):
        for j in range(7):
            for i in range(7):
                ring = max(abs(j - 3), abs(i - 3))
                n += m[y0 + j][x0 + i] == (1 if ring == 3 or ring <= 1 else 0)
    for k in range(8, 13):
        want = 1 if k % 2 == 0 else 0
        n += (m[6][k] == want) + (m[k][6] == want)
    return n


def main():
    data = json.load(open(os.path.join(HERE, "data.json")))
    glyphs = [A.unkey(k) for k in data["glyphs"]]

    sweep = []
    for s in range(1, 50):
        m = build(glyphs, s)
        try:
            r = Q.decode(m)
            sweep.append({"start": s, "decodes": True, "text": r["text"], "structure": structure_score(m)})
        except ValueError as e:
            sweep.append({"start": s, "decodes": False, "why": str(e), "structure": structure_score(m)})
    good = [r["start"] for r in sweep if r["decodes"]]
    assert good == [START], good

    m = build(glyphs, START)
    r = Q.decode(m)
    sol = {"start_symbol": START, "matrix": m, "decode": r, "sweep": sweep}
    json.dump(sol, open(os.path.join(HERE, "solution.json"), "w"))

    # qr.png: 16 px modules, 4-module quiet zone
    from PIL import Image
    px, q = 16, 4
    img = Image.new("L", ((21 + 2 * q) * px,) * 2, 255)
    for y in range(21):
        for x in range(21):
            if m[y][x]:
                img.paste(0, ((x + q) * px, (y + q) * px, (x + q + 1) * px, (y + q + 1) * px))
    img.save(os.path.join(HERE, "qr.png"))

    print("start symbol:", START)
    print("decodes at starts:", good, " (other 48 starting points do not)")
    print("ECC level %s, mask %d, format bit errors %d, RS errors corrected %d, mode %s"
          % (r["ecl"], r["mask"], r["format_bit_errors"], r["rs_errors_corrected"], r["modes"]))
    print("payload:", repr(r["text"]))
    best_other = max((x for x in sweep if x["start"] != START), key=lambda x: x["structure"])
    print("structure score: solution %d/157, best other start %d (symbol %d)"
          % (next(x["structure"] for x in sweep if x["start"] == START), best_other["structure"], best_other["start"]))


if __name__ == "__main__":
    main()
