#!/usr/bin/env python3
"""Readings tried for the repeated plaintext block  cca94578221b-122.130735
and for the "telegram" hint.  Standard library only:  python3 -I work/filler_checks.py
Nothing here produced a meaningful reading; the output is the negative-results record.
"""
import datetime, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
F = "cca94578221b-122.130735"
print("filler block:", F)

# 1. as coordinates
print("\n1. coordinates")
print("   94.578221, -122.130735 : latitude > 90, not a valid point")
print("   -122.130735, 94.578221 : latitude < -90, not valid either")
print("   45.78221, -122.130735  (dropping the leading 9): rural Skamania County, Washington,")
print("      Mowitch West Road (OpenStreetMap Nominatim reverse lookup, queried once by hand)")
print("   -122.130735 is the longitude of Redmond/Bellevue, WA; no latitude in the block fits it")

# 2. hex / numbers
print("\n2. numbers")
h = "cca94578221b"
print(f"   0x{h} = {int(h, 16)}; bytes {bytes.fromhex(h)!r} (not ASCII)")
for t in (94578221, 945782210, 122130735, 1221307350):
    print(f"   unix {t:>10} = {datetime.datetime.fromtimestamp(t, datetime.timezone.utc):%Y-%m-%d %H:%M:%S} UTC")
print("   12 hex digits = the length of a short git commit id / Docker image id; no source found to look it up in")

# 3. A1Z26 / keypad / teleprinter readings of the digits
D = "94578221" + "122130735"
print("\n3. digit readings")
print("   A1Z26 single digits:", "".join(chr(64 + int(d)) if d != "0" else "_" for d in D))
ita2_letters = dict(zip("1234567890", "QWERTYUIOP"))   # ITA2 / Baudot: figures share keys with QWERTY top row
print("   teleprinter (ITA2) figures typed in letters shift:", "".join(ita2_letters[d] for d in D))

# 4. Chinese telegraph code (the 'telegram' hint) on 4-digit groups
ctc = {}
for line in open(os.path.join(HERE, "ctc_codes.tsv"), encoding="utf-8"):
    if line.startswith("#"):
        continue
    code, src, ch = line.rstrip("\n").split("\t")
    ctc.setdefault(code, ch)
print("\n4. Chinese telegraph code, 4-digit groups")
for label, digits in (("9457 8221 1221 3073 5", "94578221122130735"),
                      ("4578 2211 2213 0735 (drop the leading 9)", "4578221122130735"),
                      ("9457 8221 0122 1307 35 (keep the 0 of -122)", "945782210122130735")):
    groups = [digits[i:i + 4] for i in range(0, len(digits) - len(digits) % 4, 4)]
    print(f"   {label:45s} -> {''.join(ctc.get(g, '?') for g in groups)}  (no Chinese sense)")

# 5. Morse / telegraph structure
print("\n5. Morse-like signals")
print("   the only '-' and '.' in each block are '-122.130735' -> '-.' = N, the same for all 83 blocks")
print("   blocks per filler line 10, 10, 20, 43: as A1Z26 J, J, T, (43 out of range); no Morse pattern")
print("   trailing spaces per line (Markdown line breaks): 4,4,4,4,4,2,4,4,0 - editor artefact")
