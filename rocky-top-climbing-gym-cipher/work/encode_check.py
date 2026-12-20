#!/usr/bin/env python3
"""Re-encode the plaintext and compare with the chalkboard character for character.

Encoder: char -> flag digit + 2 octal digits (A..Z = 0..25, a..z = 38..63,
space = 000, '.' = 001, ',' = 003), digits written with ROCKYTOP letters
(1 and 6 both become O), then every run of >= 2 equal letters is written
as <count><letter> (run-length), ignoring group boundaries.
Also tallies which value (1 or 6) each O took in the solution.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decode import LINES, CLUES

LET = "ROCKYTOP"
PUN = {" ": 0, ".": 1, ",": 3}


def code(ch):
    if ch in PUN:
        f, v = 0, PUN[ch]
    elif "A" <= ch <= "Z":
        f, v = 4, ord(ch) - 65
    elif "a" <= ch <= "z":
        f, v = 4, ord(ch) - 97 + 38
    else:
        raise ValueError(ch)
    return [f, v // 8, v % 8]


def encode(pt):
    s = "".join(LET[d] for ch in pt for d in code(ch))
    return re.sub(r"(([A-Z])\2+)", lambda m: f"{len(m.group(1))}{m.group(2)}", s)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    pt = json.load(open(os.path.join(here, "..", "results", "plaintext.json")))["plaintext"]
    board = "".join(LINES)
    enc = encode(pt)
    print("board len", len(board), "re-encoded len", len(enc), "identical", enc == board)
    for k in CLUES:
        print(k, encode(k.capitalize()) == CLUES[k])
    ones = sixes = 0
    for ch in pt:
        for d in code(ch):
            ones += d == 1
            sixes += d == 6
    print("O as 1:", ones, " O as 6:", sixes)
    # where does the 'well and good' space go missing?
    alt = pt.replace("andgood", "and good")
    print("with the space restored, board would be", len(encode(alt)), "chars")
