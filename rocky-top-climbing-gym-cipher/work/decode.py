#!/usr/bin/env python3
"""Decode the Rocky Top climbing-gym chalkboard cipher.

Method (first published by u/Shadow_Spade in r/codes 1ldhi3q):
  1. Run-length expand: a digit n multiplies the following letter (2Y -> YY, 3R -> RRR).
  2. Split into groups of 3 letters.
  3. ROCKYTOP gives the octal digits R0 O1 C2 K3 Y4 T5 O6 P7 (O is 1 OR 6).
  4. First letter of a group: Y (4) = letter, R (0) = space/punctuation.
     The last two letters form a 2-digit octal number v (0..63):
        v  0..25 -> A..Z      v 38..63 -> a..z
        R-groups: 00 = space, 03 = comma, 01/06 = period
Every O is ambiguous (1 or 6); we list all readings and pick the
one that is a valid symbol (only YTO = d/i and YOR = I/k need context).
"""
import itertools, json, re, sys

LINES = [
    "YORYTK3RYPOY2TYTC3RYTRY2OYTOYOC2Y",
    "P3RYT2YO2YTCYP3RK3RYP2YTCY2OY2O3R2YOY",
    "OKYTOYT2YO2YO2YTO2RO3RYORYTK3RYTO",
    "YPO3RYOPYTCYTKYPCYPRYTCYP4RYPOYOY3RY",
    "T2YOY2RK3RYP2YTC3RYPRY2T2YOY2OY2O3RYO",
    "TYOPYTCYPOYTCYOKYTO3RYTOYPO3RYT2YO",
    "2YTCYP3RO",
]
CLUES = {"fire": "YRTYTOYOPYTC", "wizard": "YCOYTOY2P2YOYOPYTO",
         "dragon": "YRKYOP2YOYT2YO2YOK"}
DIG = {"R": [0], "O": [1, 6], "C": [2], "K": [3], "Y": [4], "T": [5], "P": [7]}
PUNCT = {0: " ", 3: ",", 1: ".", 6: "."}


def expand(s):
    return re.sub(r"(\d)([A-Z])", lambda m: m.group(2) * int(m.group(1)), s)


def sym(flag, v):
    if flag == 4:
        if 0 <= v <= 25:
            return chr(65 + v)
        if 38 <= v <= 63:
            return chr(97 + v - 38)
        return None
    if flag == 0:
        return PUNCT.get(v)
    return None


def readings(tri):
    out = []
    for a, b, c in itertools.product(DIG[tri[0]], DIG[tri[1]], DIG[tri[2]]):
        s = sym(a, 8 * b + c)
        if s is not None and s not in out:
            out.append(s)
    return out


def groups(s):
    e = expand(s)
    assert len(e) % 3 == 0, (len(e), e)
    return [e[i:i + 3] for i in range(0, len(e), 3)]


def main():
    ct = "".join(LINES)
    g = groups(ct)
    res = {"expanded_len": len(expand(ct)), "groups": len(g), "tokens": []}
    for t in g:
        res["tokens"].append([t, readings(t)])
    amb = sorted({t for t, r in res["tokens"] if len(r) != 1})
    print("expanded length", res["expanded_len"], "groups", res["groups"])
    print("ambiguous group types:", {t: readings(t) for t in amb})
    print("invalid groups:", [t for t, r in res["tokens"] if not r])
    for k, v in CLUES.items():
        print(k, [(t, readings(t)) for t in groups(v)])
    json.dump(res, open(sys.argv[1], "w"), indent=1) if len(sys.argv) > 1 else None


if __name__ == "__main__":
    main()
