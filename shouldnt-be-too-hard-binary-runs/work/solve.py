#!/usr/bin/env python3
"""Decode r/codes 3ytxt2 "Shouldn't be too hard." (u/noobly_dangers, 2015-12-30).

Chain found here (standard library only):
  digits -> pairs (z, o) = run of z zeros then o ones -> bit string
  -> each block = 24 bits = 3 ASCII digit characters -> a 3-digit number
  -> number / 8 -> A1Z26 letter.
A pair whose 'ones' digit is 7, 8 or 9 ends a block; those ones are padding
(the "things not like the others"). Some blocks end with 0 ones instead.

Usage: python3 -I work/solve.py   (from the report folder or anywhere)
Writes results/solve_output.txt and results/results.json next to this script's folder.
"""
import json, os, random, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CT_LINES = open(os.path.join(ROOT, "src", "ciphertext.txt")).read().split()
CT = "".join(CT_LINES)
OUT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s)
    print(s)


def pairs_of(lines):
    """Pairs are aligned within each posted line (each line has 54 digits)."""
    ps = []
    for ln in lines:
        assert len(ln) % 2 == 0
        ps += [ln[i:i + 2] for i in range(0, len(ln), 2)]
    return ps


def blocks_of(ps):
    """Split the pair list after every pair whose second digit is 7, 8, 9 or 0."""
    out, cur = [], []
    for p in ps:
        cur.append(p)
        if p[1] in "7890":
            out.append(cur)
            cur = []
    return out, cur


def decode_block(bl):
    bits = "".join("0" * int(p[0]) + "1" * int(p[1]) for p in bl)
    pad = int(bl[-1][1])
    body = bits[:len(bits) - pad]
    return bits, body, pad


def decode(text):
    ps = pairs_of(text.split())
    blocks, rest = blocks_of(ps)
    rows = []
    for bl in blocks:
        bits, body, pad = decode_block(bl)
        chars = "".join(chr(int(body[i:i + 8], 2)) for i in range(0, len(body), 8)) if len(body) % 8 == 0 else None
        num = int(chars) if chars and all(c in "0123456789" for c in chars) else None
        letter = chr(64 + num // 8) if num is not None and num % 8 == 0 and 1 <= num // 8 <= 26 else None
        rows.append(dict(pairs=bl, bits=bits, body=body, body_len=len(body), pad=pad,
                         ascii=chars, number=num, div8=None if num is None else num / 8, letter=letter))
    return rows, rest


def encode(plain, pads):
    """Inverse: letters -> 8*n as 3 ASCII digits -> bits -> (zeros, ones) pairs, last ones = pad."""
    letters = [c for c in plain.upper() if "A" <= c <= "Z"]
    digits = ""
    for k, c in enumerate(letters):
        num = 8 * (ord(c) - 64)
        bits = "".join(format(ord(ch), "08b") for ch in "%03d" % num)
        # run-length as (zeros, ones) pairs; bits start with 0 and end with 0
        runs, i = [], 0
        while i < len(bits):
            z = 0
            while i < len(bits) and bits[i] == "0":
                z += 1; i += 1
            o = 0
            while i < len(bits) and bits[i] == "1":
                o += 1; i += 1
            runs.append([z, o])
        assert runs[-1][1] == 0
        runs[-1][1] = pads[k % len(pads)]
        digits += "".join("%d%d" % (z, o) for z, o in runs)
    return [digits[i:i + 54] for i in range(0, len(digits), 54)]


# ---------------------------------------------------------------- main decode
say("Ciphertext:", len(CT), "digits in", len(CT_LINES), "lines of", [len(l) for l in CT_LINES])
say("Digit counts:", dict(sorted(Counter(CT).items())))
pos = {d: sorted(set(i % 2 for ln in CT_LINES for i, c in enumerate(ln) if c == d)) for d in "0123456789"}
say("Parity of position within line (0 = 1st digit of a pair):", pos)

rows, rest = decode("\n".join(CT_LINES))
say("\nBlocks:", len(rows), " leftover pairs:", rest)
say("%-3s %-26s %-26s %4s %3s %-5s %4s %3s %s" % ("#", "pairs", "24-bit body", "len", "pad", "ascii", "num", "/8", "letter"))
for k, r in enumerate(rows, 1):
    say("%-3d %-26s %-26s %4d %3d %-5s %4s %3s %s" % (k, " ".join(r["pairs"]), r["body"], r["body_len"], r["pad"],
                                                     r["ascii"], r["number"], int(r["div8"]), r["letter"]))
pt = "".join(r["letter"] for r in rows)
say("\nPlaintext:", pt, "->", "ALWAYS WATCHING" if pt == "ALWAYSWATCHING" else "?")
assert all(r["body_len"] == 24 for r in rows)
assert all(r["ascii"].isdigit() for r in rows)
assert all(r["number"] % 8 == 0 for r in rows)
assert pt == "ALWAYSWATCHING"

# max run of ones inside any stream of ASCII digit bytes -> the 7/8/9 runs cannot be data
mx = 0
for a in "0123456789":
    for b in "0123456789":
        s = format(ord(a), "08b") + format(ord(b), "08b")
        mx = max(mx, max(len(x) for x in s.split("0")))
say("Longest run of 1s possible inside ASCII digits '0'-'9' (also across byte boundaries):", mx)
pads = [r["pad"] for r in rows]
say("Padding ones per block (the 'not like the others' digits):", pads)

# ---------------------------------------------------------------- round trip
re_lines = encode("ALWAYS WATCHING", pads)
say("\nRe-encoded with the same padding equals the post:", re_lines == CT_LINES)
assert re_lines == CT_LINES

# ---------------------------------------------------------------- null control
# shuffle the 81 pairs (keeps every digit and the pair structure) and run the same pipeline
random.seed(1)
ps = pairs_of(CT_LINES)
trials, hits24, all_digit_blocks, best_digit_frac = 20000, 0, 0, 0.0
dig_fracs = []
for t in range(trials):
    q = ps[:]
    random.shuffle(q)
    lines = ["".join(q[i:i + 27]) for i in range(0, 81, 27)]
    rr, _ = decode("\n".join(lines))
    if all(r["body_len"] == 24 for r in rr):
        hits24 += 1
    nbytes = ndig = 0
    for r in rr:
        b = r["body"]
        for i in range(0, len(b) - 7, 8):
            nbytes += 1
            ndig += 0x30 <= int(b[i:i + 8], 2) <= 0x39
    f = ndig / max(1, nbytes)
    dig_fracs.append(f)
    if all(r["number"] is not None for r in rr):
        all_digit_blocks += 1
dig_fracs.sort()
say("\nNull control: %d random shuffles of the 81 pairs through the same pipeline" % trials)
say("  shuffles where every block body is exactly 24 bits:", hits24)
say("  shuffles where every block reads as 3 ASCII digits:", all_digit_blocks)
say("  share of 8-bit bytes that are ASCII digits: median %.2f, 99th pct %.2f, max %.2f (real message: 1.00)"
    % (dig_fracs[len(dig_fracs) // 2], dig_fracs[int(len(dig_fracs) * .99)], dig_fracs[-1]))

# ---------------------------------------------------------------- separator digits: any hidden message?
say("\nPadding digits read other ways (looking for a second message):")
say("  as pairs -> ASCII:", "".join(chr(int("%d%d" % (pads[i], pads[i + 1]))) for i in range(0, 14, 2)))
say("  sum:", sum(pads), " counts:", dict(Counter(pads)))
say("  zero pads fall after letters:", [rows[i]["letter"] + "(#%d)" % (i + 1) for i in range(14) if pads[i] == 0])

# ---------------------------------------------------------------- full key table
say("\nFull key, letter -> number -> ASCII digits -> bits -> run pairs (before padding):")
key = []
for n in range(1, 27):
    L = chr(64 + n)
    num = 8 * n
    asc = "%03d" % num
    bits = "".join(format(ord(c), "08b") for c in asc)
    runs = encode(L, [0])[0]
    key.append(dict(letter=L, n=n, number=num, ascii=asc, bits=bits, pairs=" ".join(runs[i:i + 2] for i in range(0, len(runs), 2))))
    say("  %s %2d %3d '%s' %s  %s" % (L, n, num, asc, bits, key[-1]["pairs"]))

json.dump(dict(source="https://www.reddit.com/r/codes/comments/3ytxt2/shouldnt_be_too_hard/",
               ciphertext_lines=CT_LINES, plaintext="ALWAYS WATCHING",
               blocks=[{k: v for k, v in r.items() if k != "bits"} for r in rows],
               padding=pads, key=key,
               null_control=dict(trials=trials, all_24bit=hits24, all_ascii_digit_blocks=all_digit_blocks,
                                 digit_byte_share_median=dig_fracs[len(dig_fracs) // 2],
                                 digit_byte_share_max=dig_fracs[-1])),
          open(os.path.join(ROOT, "results", "results.json"), "w"), indent=1)
open(os.path.join(ROOT, "results", "solve_output.txt"), "w").write("\n".join(OUT) + "\n")
