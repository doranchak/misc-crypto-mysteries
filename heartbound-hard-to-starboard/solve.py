#!/usr/bin/env python3
"""Heartbound ARG "Hard to starboard! / Mind the table. / Don't fall off." -- verifier.

Decodes the original 6x12 hex block (June 2019, as posted by u/AACMIV on
r/cryptograms c5vemw), u/Motorman76's 180-degree-rotated copy, and the later
reissue with U markers that the community solved in Sept 2019, and shows that
all three give the same 12 Unicode code points.

Rule for the original block:
  1. "Hard to starboard!"  -> turn the block 180 degrees (string reversal).
  2. Each 12-digit row = two 6-digit cells:  CCC OOO
       CCC = a column of the Unicode code chart (U+CCC0 .. U+CCCF)
       OOO = how many cells to count down that column
  3. "Mind the table. Don't fall off." -> when the count runs past cell F,
     carry on at the top of the next column, i.e. code point = CCC*16 + OOO.
  4. Read the left cells top to bottom, then the right cells.
"""
import json
import unicodedata

ORIGINAL = """300050810240
B10E40910C40
900E40400C40
B00A40310640
D00440110840
610E40C00840""".split()

MOTORMAN76 = """04800C04E016
04801104400D
04601304A00B
04C00404E009
04C01904E01B
042018050003""".split()

REISSUE = """3050UBF40U9E40U
BA40UD440U6F40U
8340U9D40U4C40U
3740U1940UC840U""".split()

ANSWER = "ҌґѳӄәиӶэҫөӻԃ"   # URL path segment the community found (Sept 2019)


def rot180(lines):
    return [ln[::-1] for ln in reversed(lines)]


def cells(rot_lines):
    """[[ (col, off), (col, off) ], ...] for each rotated row."""
    out = []
    for ln in rot_lines:
        assert len(ln) == 12, ln
        out.append([(int(ln[i:i + 3], 16), int(ln[i + 3:i + 6], 16)) for i in (0, 6)])
    return out


def decode_original(lines, rotate=True, order="columns", rule="carry"):
    rows = cells(rot180(lines) if rotate else lines)
    seq = [c for col in range(2) for c in (r[col] for r in rows)] if order == "columns" \
        else [c for r in rows for c in r]
    cps = []
    for col, off in seq:
        if rule == "carry":            # count on into the next column (don't fall off)
            cps.append(col * 16 + off)
        elif rule == "wrap":           # wrap round inside the same column
            cps.append(col * 16 + off % 16)
        elif rule == "decimal":        # count read as a decimal number
            cps.append(col * 16 + int(format(off, "x")))
    return cps


def decode_reissue(lines):
    flat = "".join(rot180(lines))
    return [int(t, 16) for t in flat.split("U") if t]


def main():
    assert rot180(ORIGINAL) == MOTORMAN76, "Motorman76's copy is not the 180-degree turn"
    print("Motorman76's block == original turned 180 degrees: True")

    cps_orig = decode_original(ORIGINAL)
    cps_motor = decode_original(MOTORMAN76, rotate=False)
    cps_re = decode_reissue(REISSUE)
    txt = "".join(map(chr, cps_orig))
    print("original  ->", " ".join(f"U+{c:04X}" for c in cps_orig), txt)
    print("Motorman76->", "".join(map(chr, cps_motor)), "(read as given, no turn)")
    print("reissue   ->", " ".join(f"U+{c:04X}" for c in cps_re), "".join(map(chr, cps_re)))
    print("all equal to the found answer:", cps_orig == cps_motor == cps_re == [ord(c) for c in ANSWER])

    rows = cells(MOTORMAN76)
    print("\nrow  left cell          right cell")
    for i, r in enumerate(rows):
        desc = []
        for col, off in r:
            cp = col * 16 + off
            spill = " (falls past F -> next column)" if off > 15 else ""
            desc.append(f"{col:03X}+{off:03X} = U+{cp:04X} {chr(cp)}{spill}")
        print(i + 1, " | ".join(desc))
    offs = [off for r in rows for _, off in r]
    cols = [col for r in rows for col, _ in r]
    print("\ncounts:", [f"{o:X}" for o in offs], " max", max(offs), " spilling:", sum(o > 15 for o in offs), "of 12")
    print("columns all even:", all(c % 2 == 0 for c in cols), [f"{c:03X}" for c in cols])

    # re-encode: largest even column <= the character's own column, count = remainder,
    # first half in the left cells, second half in the right cells, then turn 180 degrees
    def cell(cp):
        col = (cp >> 4) & ~1
        return f"{col:03X}{cp - col * 16:03X}"
    half = len(ANSWER) // 2
    rebuilt = rot180([cell(ord(ANSWER[i])) + cell(ord(ANSWER[i + half])) for i in range(half)])
    print("re-encoding the answer with even columns reproduces the posted block:", rebuilt == ORIGINAL)

    print("\nalternatives (should not read):")
    for label, kw in [("wrap inside column", dict(rule="wrap")),
                      ("count read as decimal", dict(rule="decimal")),
                      ("row-by-row order", dict(order="rows")),
                      ("no 180-degree turn", dict(rotate=False))]:
        try:
            s = "".join(map(chr, decode_original(ORIGINAL, **kw)))
        except ValueError:
            s = "(impossible: the counts contain the hex digits B, C, D)"
        print(f"  {label:24s} {s!r}")

    table = []
    for i, cp in enumerate(cps_orig):
        table.append(dict(i=i + 1, cp=f"U+{cp:04X}", ch=chr(cp), name=unicodedata.name(chr(cp))))
    print()
    for t in table:
        print(t["i"], t["cp"], t["ch"], t["name"])
    json.dump(table, open(__file__.replace("solve.py", "results.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
