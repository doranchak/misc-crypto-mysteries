#!/usr/bin/env python3
"""Decode all three drawings from the transcription, re-encode the published
quotations, and check that every inscribed letter / numeral is reproduced."""
import re, string
AZ = string.ascii_uppercase
only = lambda s: re.sub("[^A-Z]", "", s.upper())

# 1. wolf & sabre-tooth: two stones of 3x3 blocks
RIGHT = "NIDNNE DHIAYH TEBUOW BHPEEV UOARIE TTSALH ELNOLE TIGLOH HHWGNT".split()
LEFT = "OFOWTLARO COHHSLHLW RUCIALSDE HTEETRDNM ESDHUADAI SASERPEGN SBBEEOHSS ALEDHUSEA CEPADLFLE".split()
def order(width, bands=3):
    up = True
    for b in range(bands):
        for c in range(width - 1, -1, -1):
            for r in ((2, 1, 0) if up else (0, 1, 2)): yield 3 * b + r, c
            up = not up
def read(g): return "".join(g[r][c] for r, c in order(len(g[0]), len(g) // 3))
def write(t, width):
    g = [[""] * width for _ in range(9)]
    for ch, (r, c) in zip(t, order(width)): g[r][c] = ch
    return ["".join(x) for x in g]
RUB = """When You and I behind the Veil are past,
Oh, but the long, long while the World shall last,
Which of our Coming and Departure heeds
As the Sea's self should heed a pebble-cast."""
q = only(RUB); got = read(RIGHT) + read(LEFT)
print("WOLF  right stone:", read(RIGHT)); print("      left stone: ", read(LEFT))
print("      quatrain letters:", len(q), " inscribed:", len(got), " matches:", q.startswith(got), " left over:", q[len(got):])
assert write(q[:54], 6) == RIGHT and write(q[54:135], 9) == LEFT
print("      re-encoding the quatrain reproduces both stones exactly")

# 2. owl: roman numerals, A=1 ... Z=26
SCROLL = """VIII.V.XVIII V.I.XVIII V.XX.XVIII XXI.XX.VIII XIX.XXIII.VIII IX.III.VIII I.XVIII.V XIV.XV.XX
VI.XV.XVIII I.XII.XII XIII.V.XIV XIV.XV.XVIII VI.XV.XVIII I.XII.XII XX.IX.XIII V.XIX.XX""".split()
def roman(n): return "X" * (n // 10) + ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX"][n % 10]
R2L = {roman(i + 1): c for i, c in enumerate(AZ)}
owl = "".join(R2L[x] for row in SCROLL for x in row.split("."))
v = only("There are truths which are not for all men, nor for all times")
print("OWL  ", owl); assert len(owl) == len(v) == 48 and v[1:] + v[0] == owl
print("      = all 48 letters of the quotation, started at letter 2 with the first T wrapped to the end")
assert [".".join(roman(AZ.index(c) + 1) for c in owl[i:i+3]) for i in range(0, 48, 3)] == SCROLL

# 3. stag: keyword substitution
ROCK = "SBE TJCUEPQE CQ RTHH KR IWACNWH SBCJAQ LWSCEJSHY VWCSCJA RKP KTP VCSQ SK APKV QBWPLEP"
key = "".join(dict.fromkeys("WONDER" + AZ))
stag = ROCK.translate(str.maketrans(key, AZ))
p = "THE UNIVERSE IS FULL OF MAGICAL THINGS PATIENTLY WAITING FOR OUR WITS TO GROW SHARPER"
print("STAG ", stag); assert stag == p and p.translate(str.maketrans(AZ, key)) == ROCK
used = {c for c in p if c != " "}
print("      plain :", AZ); print("      cipher:", key); print("      letters never used, so inferred from the keyword:", "".join(c for c in AZ if c not in used))
print("ALL CHECKS PASS")
