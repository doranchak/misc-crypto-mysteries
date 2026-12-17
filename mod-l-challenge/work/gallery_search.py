"""Negative searches on the 28-digit gallery stream.

Because the five gallery images are stride/offset/relabel versions of each
other, the unknown "canonical" order is (if the creator's software uses the
same kind of rule) one of 12 strides x 28 offsets, and the digit values one of
24 relabellings: 8064 candidate streams.  Each is read as 7 bytes (digits
MSB-first or LSB-first within a byte) and tested.

Prints counts only (no candidate texts).  Run:
    /opt/homebrew/bin/python3.11 -I work/gallery_search.py
Writes results/gallery_search.txt
"""
import itertools
import os
import sys
from math import gcd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modl import CRC16, ROOT, crc, crc16_ccitt_false, transcription  # noqa: E402


ref = transcription()["gallery2_star"]["levels"]
N = 28
words = set(w.strip().upper() for w in open("/usr/share/dict/words") if len(w.strip()) >= 3)


def streams():
    for s in range(1, N):
        if gcd(s, N) != 1:
            continue
        for o in range(N):
            ordered = [ref[(s * j + o) % N] for j in range(N)]
            for perm in itertools.permutations(range(4)):
                yield s, o, perm, [perm[x] for x in ordered]


def to_bytes(d, lsbd):
    out = []
    for i in range(0, N, 4):
        g = d[i:i + 4][::-1] if lsbd else d[i:i + 4]
        out.append(g[0] * 64 + g[1] * 16 + g[2] * 4 + g[3])
    return out


c = dict.fromkeys(["streams", "frames", "ccitt", "ccitt_xor", "crc16_catalog", "ascii8", "ascii7",
                   "ascii8_xor", "trit_words"], 0)
for s, o, perm, d in streams():
    c["streams"] += 1
    for lsbd in (0, 1):
        B = to_bytes(d, lsbd)
        c["frames"] += 1
        if crc16_ccitt_false(bytes(B[:5])) == B[5] * 256 + B[6]:
            c["ccitt"] += 1
        if all(32 <= b < 127 for b in B):
            c["ascii8"] += 1
        pl = bytes(B[:5]); cc = (B[5] * 256 + B[6], B[6] * 256 + B[5])
        for v in CRC16:
            if crc(pl, 16, *v) in cc:
                c["crc16_catalog"] += 1
        for k in range(256):
            BB = [b ^ k for b in B]
            if crc16_ccitt_false(bytes(BB[:5])) == BB[5] * 256 + BB[6]:
                pr = sum(32 <= b < 127 for b in BB[:5])
                if pr == 5:
                    c["ccitt_xor"] += 1
            if all(32 <= b < 127 for b in BB) and sum(chr(b).isalpha() or b == 32 for b in BB) == 7:
                c["ascii8_xor"] += 1
    bits = "".join(format(x, "02b") for x in d)
    for lsb in (0, 1):
        vals = [int(bits[i:i + 7][::-1] if lsb else bits[i:i + 7], 2) for i in range(0, 56, 7)]
        if all(chr(v).isalpha() or v == 32 for v in vals) and any(w in words for w in "".join(map(chr, vals)).split()):
            c["ascii7"] += 1

# rare digit as a start marker + 27 ternary digits = 9 letters (A-Z + space)
from collections import Counter  # noqa: E402
cnt = Counter(ref); rare = [k for k in cnt if cnt[k] == 1][0]; r = ref.index(rare)
others = sorted(k for k in cnt if k != rare)
alph = ["ABCDEFGHIJKLMNOPQRSTUVWXYZ ", " ABCDEFGHIJKLMNOPQRSTUVWXYZ"]
trit_tests = 0
for s in range(1, N):
    if gcd(s, N) != 1:
        continue
    order = [ref[(r + s * j) % N] for j in range(1, N)]
    for p3 in itertools.permutations(range(3)):
        m = {others[i]: p3[i] for i in range(3)}
        tt = [m[x] for x in order]
        for msb in (1, 0):
            vals = [(g[0] * 9 + g[1] * 3 + g[2]) for g in (tt[i:i + 3] if msb else tt[i:i + 3][::-1] for i in range(0, 27, 3))]
            for a in alph:
                trit_tests += 1
                txt = "".join(a[v] for v in vals)
                if any(len(w) >= 4 and w in words for w in txt.split()):
                    c["trit_words"] += 1

lines = [
    "Gallery stream searches (reference = gallery2_star, East-based)",
    f"candidate streams (12 strides x 28 offsets x 24 digit maps): {c['streams']}",
    f"7-byte frames tested (MSB-/LSB-first digits): {c['frames']}",
    "",
    f"payload(5)+CRC-16/CCITT-FALSE matches: {c['ccitt']}   (chance ~{c['frames'] / 65536:.2f})",
    f"payload(5)+any of {len(CRC16)} CRC-16 variants (either byte order): {c['crc16_catalog']}   (chance ~{c['frames'] * len(CRC16) * 2 / 65536:.1f})",
    f"all 7 bytes printable ASCII: {c['ascii8']}",
    f"XOR with any constant byte, CCITT match AND printable payload: {c['ccitt_xor']}",
    f"XOR with any constant byte, all 7 bytes letters/space: {c['ascii8_xor']}",
    f"8 x 7-bit letters/space containing a dictionary word (>=3): {c['ascii7']}",
    f"rare digit = start marker, 27 trits -> 9 chars, containing a 4+ letter word: {c['trit_words']} of {trit_tests}",
]
txt = "\n".join(lines)
print(txt)
with open(os.path.join(ROOT, "results", "gallery_search.txt"), "w") as f:
    f.write(txt + "\n")
