"""Gallery payload, follow-up of 2026-12-18: the 56 bits are 5-bit letters + CRC-16.

Frame (found via the same author's "Two words...." bust, ../two-words-bust/):
    8 letters, A=1 ... Z=26, space=0, 5 bits each, MSB first      (40 bits)
    + CRC-16/CCITT-FALSE of the same text as ASCII bytes, big-endian (16 bits)
    -> 28 base-4 digits, MSB first.

The script
  1. builds the canonical 28 digits for the answer and checks the CRC,
  2. finds, for each gallery image, every slot rule s*i+o (mod 28) and digit
     relabelling that turns the canonical digits into the image's transcribed
     digits (slot of message digit i, drawn digit = map[message digit]),
  3. repeats the keyless search: all 12 strides x 28 offsets x 24 relabellings
     of the gallery star, read as 5-bit letters + CRC, and as 8-bit bytes + CRC
     (the reading the 2026-12-17 report tried), printing counts and keys only,
  4. shows why the 8-bit test missed it.

Run from mod-l-challenge/:  /opt/homebrew/bin/python3.11 -I work/gallery_5bit.py
Writes results/gallery_5bit.txt
"""
import itertools
import os
import sys
from math import gcd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modl import ROOT, crc16_ccitt_false, from_digits, transcription  # noqa: E402

N = 28
GAL = ["gallery1_triangle", "gallery2_star", "gallery3_ring", "gallery4_blob", "gallery5_spiral"]
ALPHA = " ABCDEFGHIJKLMNOPQRSTUVWXYZ"   # value 0 = space, 1..26 = A..Z


def encode5(text):
    bits = "".join(format(ALPHA.index(c), "05b") for c in text)
    bits += format(crc16_ccitt_false(text.encode("ascii")), "016b")
    return [int(bits[i:i + 2], 2) for i in range(0, len(bits), 2)]


def decode5(d):
    bits = "".join(format(x, "02b") for x in d)
    vals = [int(bits[i:i + 5], 2) for i in range(0, len(bits) - 16, 5)]
    crcv = int(bits[-16:], 2)
    if any(v > 26 for v in vals):
        return None, False
    text = "".join(ALPHA[v] for v in vals)
    return text, crc16_ccitt_false(text.encode("ascii")) == crcv


def rules(canon, img):
    out = []
    for s in range(1, N):
        if gcd(s, N) != 1:
            continue
        for o in range(N):
            f = {}
            ok = True
            for i in range(N):
                a, b = canon[i], img[(s * i + o) % N]
                if f.setdefault(a, b) != b:
                    ok = False
                    break
            if ok and len(set(f.values())) == len(f):
                out.append((s, o, "".join(str(f[d]) for d in range(4))))
    return out


tr = transcription()
lines = []
P = lines.append

ANSWER = "BREAK ME"
canon = encode5(ANSWER)
P("Gallery payload as 5-bit letters + CRC-16/CCITT-FALSE")
P("=" * 54)
P("letters: " + " ".join(f"{c if c != ' ' else '_'}={ALPHA.index(c):2d}={ALPHA.index(c):05b}" for c in ANSWER))
P(f"CRC-16/CCITT-FALSE(ASCII text) = 0x{crc16_ccitt_false(ANSWER.encode()):04X}")
P("canonical digits: " + "".join(map(str, canon)))
P("gallery1_triangle: " + "".join(map(str, tr["gallery1_triangle"]["levels"])))
P("triangle == canonical (plain order): " + str(canon == tr["gallery1_triangle"]["levels"]))
txt, ok = decode5(canon)
P(f"decode5(canonical) = {txt!r}, CRC ok = {ok}")
P("")
P("Per-image rule: image slot (s*i + o) mod 28 holds message digit i, drawn as map[digit]")
for k in GAL:
    img = tr[k]["levels"]
    r = rules(canon, img)
    P(f"  {k:18s} " + "; ".join(f"{s}i+{o}  map {m}" for s, o, m in r) + f"   ({len(r)} solution{'s' if len(r) != 1 else ''})")
    # round trip: read the image back with its rule
    s, o, m = r[0]
    inv = {int(m[d]): d for d in range(4)}
    back = [inv[img[(s * i + o) % N]] for i in range(N)]
    P(f"  {'':18s} read back -> {decode5(back)}")
P("")

# keyless search on the gallery star
ref = tr["gallery2_star"]["levels"]
tried = letters = 0
hits5, hits8 = [], []
for s in range(1, N):
    if gcd(s, N) != 1:
        continue
    for o in range(N):
        for m in itertools.permutations(range(4)):
            d = [m[ref[(s * i + o) % N]] for i in range(N)]
            tried += 1
            t, okc = decode5(d)
            if t is not None:
                letters += 1
                if okc:
                    hits5.append((s, o, "".join(map(str, m))))
            b = from_digits(d)
            if crc16_ccitt_false(b[:5]) == int.from_bytes(b[5:], "big"):
                hits8.append((s, o, "".join(map(str, m))))
P("Keyless search over the gallery star (canonical digit i = map[star slot (s*i+o) mod 28])")
P(f"  orders x relabellings tried: {tried}")
P(f"  5-bit: readings with all 8 values in 0..26: {letters}; CRC-valid: {len(hits5)}  (chance ~{letters / 65536:.3f})")
for h in hits5:
    P(f"    stride {h[0]} offset {h[1]} map {h[2]}")
P(f"  8-bit (5 bytes + CRC over those bytes): CRC-valid: {len(hits8)}  (chance ~{tried / 65536:.3f})")
P("")
b = from_digits(canon)
P("Why the 8-bit test missed it")
P("  canonical digits as 7 bytes: " + " ".join(f"{x:02X}" for x in b))
P(f"  the last two bytes are the CRC (0x{int.from_bytes(b[5:], 'big'):04X}), byte-aligned because 8 x 5 = 40 bits = 5 bytes,")
P(f"  but CRC(those 5 packed bytes) = 0x{crc16_ccitt_false(b[:5]):04X}: the CRC covers the 8-character ASCII text, not the packed bits.")

out = "\n".join(lines) + "\n"
print(out, end="")
with open(os.path.join(ROOT, "results", "gallery_5bit.txt"), "w") as f:
    f.write(out)
