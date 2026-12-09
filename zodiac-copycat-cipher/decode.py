#!/usr/bin/env python3
"""Decode / encode the glyph alphabet of the "Zodiac" Facebook ciphers (2020).

  decode.py                 decode every line of transcription.json (raw key vs reading)
  decode.py -d "⊕⊓H—7θ"     decode glyph text
  decode.py -e "WONT CATCH ME"   encode plain text (J Q X have no glyph; kept lower-case)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(HERE, "transcription.json"), encoding="utf-8"))
KEY = {g["glyph"]: g["letter"] for g in T["glyphs"]}
ENC = {}
for g in T["glyphs"]:  # first listed form of each letter is the default
    ENC.setdefault(g["letter"], g["glyph"])


def decode(s):
    return "".join(KEY.get(c, c) for c in s)


def encode(s):
    return "".join(ENC.get(c, c.lower() if c in "JQX" else c) for c in s.upper())


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "-d":
        print(decode(sys.argv[2]))
    elif len(sys.argv) == 3 and sys.argv[1] == "-e":
        print(encode(sys.argv[2]))
    else:
        for ln in T["lines"]:
            raw = decode(ln["glyphs"])
            flag = "" if raw == ln["reading"] else "   ~ " + ln["reading"]
            print(f"{ln['id']:6} {ln['glyphs']:<22} {raw}{flag}")
