"""Round 2 (2026-12-16): reproduce u/InJulyAndAugust's solution of r/codes 1ylawee and
rebuild the dad's encipherment exactly.

Solution as posted (comment 19u6074vp0xr7):
  1. Caesar shift -3 on every letter (hint "I'm always three steps ahead").
  2. Write the result in rows of 19 letters (19 + 19 + 10).
  3. Read down the columns: IAM EVE RSO ... DME, then filler.

Equivalent construction used by the encoder below: write the 30-letter message down the
columns of a 3-row grid (3 letters per column, 10 columns), so row r = message[r::3];
put 9 filler letters after row 1 and after row 2; join the rows and shift every letter +3.

usage: python3 round2_solution.py   (no numpy needed) -> results/round2_solution.txt
"""
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
CT = "LHUVHDRDIGJZZJLOKMMDYVXWWXQLPJLPABZCHKPHRUKBFWQH"
W = 19


def shift(s, k):
    return "".join(A[(A.index(c) + k) % 26] for c in s)


def rows_of(s, w):
    return [s[i:i + w] for i in range(0, len(s), w)]


def read_columns(rows):
    w = max(map(len, rows))
    return "".join(r[c] for c in range(w) for r in rows if c < len(r))


def decode(ct, k=3, w=W):
    """u/InJulyAndAugust's decoder: shift -k, rows of w, read down columns."""
    return read_columns(rows_of(shift(ct, -k), w))


def encode(message, filler1, filler2, k=3):
    """Dad's encoder (reconstructed): message down the columns of a 3-row grid,
    filler after rows 1 and 2, rows joined, Caesar +k."""
    assert len(message) % 3 == 0 and len(filler1) == len(filler2)
    r0, r1, r2 = message[0::3], message[1::3], message[2::3]
    return shift(r0 + filler1 + r1 + filler2 + r2, k)


out = []
p = out.append
s3 = shift(CT, -3)
p("ciphertext          " + CT)
p("Caesar -3           " + s3)
p("")
p("rows of 19 (after the shift):")
for r in rows_of(s3, W):
    p("   " + " ".join(r))
dec = decode(CT)
p("")
p("read down columns:  " + dec)
msg, fill = dec[:30], dec[30:]
p("  message (30):     " + " ".join(msg[i:i + 3] for i in range(0, 30, 3)))
p("  filler  (18):     " + " ".join(fill[i:i + 2] for i in range(0, 18, 2)) + "  (2-letter columns 11-19)")
p("  reading:          I AM EVER SO SURE THAT YOU CAN'T FIND ME")
p("")

# --- exact rebuild ---------------------------------------------------------------
F1, F2 = s3[10:19], s3[29:38]          # filler in plaintext (pre-shift) form
p("dad's construction (reconstructed):")
p("  message written down the columns of a 3-row grid:")
for r in range(3):
    p("     row %d: %s" % (r + 1, " ".join(msg[r::3])))
p("  filler after row 1: %s   after row 2: %s   (plaintext form)" % (F1, F2))
p("  same filler in ciphertext form: %s / %s" % (shift(F1, 3), shift(F2, 3)))
re = encode(msg, F1, F2)
p("  encode(message, filler) = %s   %s" % (re, "IDENTICAL to the ciphertext" if re == CT else "MISMATCH"))
assert re == CT
p("  decode(encode(...)) round-trip: %s" % ("ok" if decode(re)[:30] == msg else "FAIL"))
p("")

# --- position map ------------------------------------------------------------------
p("position map (ciphertext index -> role):")
lines = []
k = 0
role = []
for i in range(48):
    r, c = divmod(i, W)
    if c < 10:
        j = 3 * c + r
        role.append(("M", j))
    else:
        role.append(("F", None))
for i, (kind, j) in enumerate(role):
    lines.append("  %2d %s -> %s %s" % (i, CT[i], s3[i], ("message[%d]" % j) if kind == "M" else "filler"))
out.extend(lines)
p("")
p("ciphertext segments: 0-9 message[0::3] | 10-18 filler | 19-28 message[1::3] | 29-37 filler | 38-47 message[2::3]")
p("")

# --- full key table (Caesar +3) ------------------------------------------------------
p("key table, plaintext -> ciphertext (Caesar +3):")
p("  plain  " + " ".join(A))
p("  cipher " + " ".join(shift(A, 3)))
p("")
p("transposition key (rows of 19, read down): plaintext position j -> ciphertext index")
p("  " + "  ".join("%d->%d" % (j, (j % 3) * W + j // 3) for j in range(30)))
p("")

# --- where the round-1 'fingerprints' came from -----------------------------------------
p("round-1 patterns traced to their source:")
for a in range(0, 45, 2):
    if CT[a] == CT[a + 3] and CT[a + 1] == CT[a + 2] and CT[a] != CT[a + 1]:
        src = "filler" if role[a][0] == "F" else "message letters %s" % [role[a + t][1] for t in range(4)]
        p("  mirrored pair %s|%s at %d-%d: %s" % (CT[a:a + 2], CT[a + 2:a + 4], a, a + 3, src))
for i in range(45):
    if CT[i] == CT[i + 3]:
        kinds = "".join(role[t][0] for t in (i, i + 3))
        p("  same letter 3 apart: %s at %d/%d  (%s)" % (CT[i], i, i + 3,
          {"MM": "both message", "FF": "both filler", "MF": "message/filler", "FM": "filler/message"}[kinds]))
text = "\n".join(out) + "\n"
open(os.path.join(HERE, "..", "results", "round2_solution.txt"), "w").write(text)
print(text)
