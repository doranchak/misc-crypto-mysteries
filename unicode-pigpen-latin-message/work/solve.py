#!/usr/bin/env python3
"""Decode r/ciphers 1p8huoo: standard Pigpen written with Unicode look-alike glyphs.

Prints the glyph inventory (code points, names, counts), the decoded text and a
check that every glyph maps to exactly one grid cell of the standard key.
"""
import json, os, unicodedata
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
post = json.load(open(os.path.join(HERE, "..", "src", "post_1p8huoo.json")))["data"][0]
CT = post["selftext"].strip().split("\n")[-1].strip()

# Standard Pigpen: # grid A-I, dotted # grid J-R, X S-V, dotted X W-Z.
# Shape = the grid lines around the letter's cell (T top, R right, B bottom, L left).
SHAPES = {
    "A": "RB", "B": "LRB", "C": "LB", "D": "TRB", "E": "TRBL", "F": "TLB", "G": "TR", "H": "TLR", "I": "TL",
}
for plain, dotted in zip("ABCDEFGHI", "JKLMNOPQR"):
    SHAPES[dotted] = SHAPES[plain] + "."
SHAPES.update({"S": "Xv", "T": "X>", "U": "X<", "V": "X^", "W": "Xv.", "X": "X>.", "Y": "X<.", "Z": "X^."})

# The Unicode glyphs used in the post and the cell shape each one draws.
GLYPH = {
    "⅃": "A",  # U+2143 reversed sans-serif L: lines right + bottom
    "⊔": "B",  # U+2294 square cup: left, right, bottom
    "⌞": "C",  # U+231E bottom left corner: left + bottom
    "⊐": "D",  # U+2290 square original of: top, right, bottom
    "□": "E",  # U+25A1 white square: all four
    "⊏": "F",  # U+228F square image of: top, left, bottom
    "｢": "I",  # U+FF62 halfwidth left corner bracket: top + left
    "⦝": "L",  # U+299D measured right angle with dot: C + dot
    "⟄": "M",  # U+27C4 open superset: D-shape + dot
    "⊡": "N",  # U+22A1 squared dot operator: E + dot
    "⟃": "O",  # U+27C3 open subset: F-shape + dot
    "⸅": "P",  # U+2E05 right dotted substitution bracket: G + dot
    "⍝": "Q",  # U+235D APL up shoe jot: H-shape + dot
    "⟔": "R",  # U+27D4 upper left corner with dot: I + dot
    "v": "S",  # X grid, top wedge
    ">": "T",  # X grid, left wedge
    "<": "U",  # X grid, right wedge
}

if __name__ == "__main__":
    print("ciphertext:", CT)
    cnt = Counter(ch for ch in CT if ch not in " .")
    print(f"{sum(cnt.values())} symbols, {len(cnt)} distinct")
    for ch, n in cnt.most_common():
        print(f"  {ch}  U+{ord(ch):04X}  {n:2d}  {unicodedata.name(ch, '?'):40s} -> {GLYPH.get(ch, '??')}  shape {SHAPES[GLYPH[ch]]}")
    pt = "".join(GLYPH.get(ch, ch) for ch in CT)
    assert all(ch in GLYPH or ch in " ." for ch in CT)
    assert len(set(GLYPH.values())) == len(GLYPH)  # one glyph per letter
    print("plaintext:", pt)
