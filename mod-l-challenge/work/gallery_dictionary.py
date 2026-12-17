"""Plaintext-first test of the gallery stream.

For a guessed plaintext we build a 7-byte frame, turn it into 28 base-4
digits and ask whether the gallery stream is a stride/offset/relabel copy of
it.  Since the four digit values occur 1, 8, 9 and 10 times, a relabelling is
forced by the counts, so the test is an exact lookup of the "count-class"
pattern among the 336 stride/offset orders (x2 digit orders in a byte).  A
random frame passes with probability ~1e-10, so any hit would be decisive.

Frames tried: 7 raw chars; 5 chars + each CRC-16 variant (both byte orders);
6 chars + CRC-8 variants or sum8; 4 chars + length byte + CRC-16; 3 chars +
CRC-32.  Candidates: every /usr/share/dict/words entry of 2-7 letters in 4
casings, with optional punctuation, plus short phrases (NICE TRY, HELLO...).

Run: /opt/homebrew/bin/python3.11 -I work/gallery_dictionary.py
Writes results/gallery_dictionary.txt
"""
import os
import sys
import zlib
from collections import Counter
from math import gcd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modl import CRC16, ROOT, crc, to_digits, transcription  # noqa: E402

CRC8 = [(0x07, 0, 0, 0, 0), (0x07, 0, 0, 0, 0x55), (0x07, 0xFF, 1, 1, 0), (0x9B, 0xFF, 0, 0, 0),
        (0x39, 0, 1, 1, 0), (0x1D, 0xFD, 0, 0, 0), (0x1D, 0xFF, 0, 0, 0xFF), (0x31, 0, 1, 1, 0),
        (0xD5, 0, 0, 0, 0), (0x9B, 0, 1, 1, 0), (0x2F, 0xFF, 0, 0, 0xFF), (0x1D, 0xC7, 1, 1, 0),
        (0x07, 0xFF, 0, 0, 0), (0x31, 0xFF, 0, 0, 0)]

ref = transcription()["gallery2_star"]["levels"]
N = 28


def cls(seq):
    c = Counter(seq)
    return tuple(c[d] for d in seq)


table = set()
for s in range(1, N):
    if gcd(s, N) != 1:
        continue
    for o in range(N):
        o2 = [ref[(s * j + o) % N] for j in range(N)]
        table.add(cls(o2))
        o3 = []
        for i in range(0, N, 4):
            o3 += o2[i:i + 4][::-1]
        table.add(cls(o3))

base = set()
for w in open("/usr/share/dict/words"):
    w = w.strip()
    for v in (w, w.lower(), w.upper(), w.capitalize()):
        if 2 <= len(v) <= 7:
            base.add(v)
phr = ["NICE TRY", "Nice try", "nice try", "HI THERE", "HEY YOU", "GOOD JOB", "Good job", "WELL DONE",
       "HA HA", "HAHA", "LOL", "YES", "NO", "OK", "HI", "BYE", "GG", "WOW", "OOPS", "NOPE", "MOD-L", "MODL",
       "FIS", "QUILL", "COLE", "FORD", "CWF", "1", "42", "123", "1234", "12345", "2026", "SOS", "HELP",
       "HELLO", "Hello", "hello", "I AM", "I am", "WE ARE", "We are", "LOVE", "Love", "PEACE", "TRUTH", "HOPE"]
base.update(phr)
cands = set()
for w in base:
    for p in ["", ".", "!", "?", " ", "!!", "..", "?!"]:
        if 2 <= len(w + p) <= 7:
            cands.add(w + p)

tested = 0
hits = []
for t in sorted(cands):
    b = t.encode()
    L = len(b)
    F = []
    if L == 7:
        F.append(b)
    if L == 5:
        for v in CRC16:
            x = crc(b, 16, *v)
            F += [b + x.to_bytes(2, "big"), b + x.to_bytes(2, "little")]
    if L == 6:
        F += [b + bytes([crc(b, 8, *v)]) for v in CRC8] + [b + bytes([sum(b) % 256])]
    if L == 4:
        for v in CRC16:
            x = crc(b, 16, *v)
            F.append(bytes([4]) + b + x.to_bytes(2, "big"))
    if L == 3:
        x = zlib.crc32(b)
        F += [b + x.to_bytes(4, "big"), b + x.to_bytes(4, "little")]
    for f in F:
        tested += 1
        if cls(to_digits(f)) in table:
            hits.append(t)

lines = ["Plaintext-first structural test of the gallery stream",
         f"candidate texts: {len(cands)}", f"frames tested: {tested}", f"hits: {len(hits)}"]
txt = "\n".join(lines)
print(txt)
with open(os.path.join(ROOT, "results", "gallery_dictionary.txt"), "w") as f:
    f.write(txt + "\n")
