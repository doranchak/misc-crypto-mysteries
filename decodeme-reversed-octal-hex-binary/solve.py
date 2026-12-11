#!/usr/bin/env python3
"""Peel the r/DecodeMe cku844 post (u/ImDefinatelyNotEmily, 2019-08-01).

Layers, outermost first:
  1. reverse the whole string (character by character)
  2. octal  -> ASCII  (space-separated 2-digit octal codes: 40 = ' ', 60..63 = '0'..'3')
  3. hex    -> ASCII  (space-separated 2-digit hex codes: 20 = ' ', 30/31 = '0'/'1')
  4. binary -> ASCII  (space-separated 8-bit groups)
  5. decimal-> ASCII  (space-separated decimal codes)

Then re-encodes the plaintext with the same recipe and checks that the result
matches the post character for character.  Writes results/layers.txt and
results/token_stats.txt.
"""
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
post = open(os.path.join(HERE, "source", "ciphertext.txt")).read().rstrip("\n")


def peel(s):
    layers = [("as posted", s)]
    s = s[::-1];                                         layers.append(("1. reversed", s))
    s = "".join(chr(int(t, 8)) for t in s.split());      layers.append(("2. from octal", s))
    s = "".join(chr(int(t, 16)) for t in s.split());     layers.append(("3. from hex", s))
    s = "".join(chr(int(t, 2)) for t in s.split());      layers.append(("4. from binary", s))
    s = bytes(int(t) for t in s.split()).decode("utf-8"); layers.append(("5. from decimal", s))
    return layers


def encode(plain):
    """CyberChef-style: To Decimal, To Binary (8), To Hex, To Octal (all space-delimited), Reverse."""
    a = " ".join(str(b) for b in plain.encode("utf-8"))
    b = " ".join(format(ord(c), "08b") for c in a)
    c = " ".join(format(ord(x), "02x") for x in b)
    d = " ".join(format(ord(x), "o") for x in c)
    return d[::-1]


layers = peel(post)
plain = layers[-1][1]
ok = encode(plain) == post

os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
with open(os.path.join(HERE, "results", "layers.txt"), "w") as f:
    for name, s in layers:
        f.write(f"== {name}  ({len(s)} chars)\n{s}\n\n")
    f.write(f"Re-encoding {plain!r} reproduces the post exactly: {ok}\n")

toks = post.split()
with open(os.path.join(HERE, "results", "token_stats.txt"), "w") as f:
    f.write(f"{len(post)} characters, {len(toks)} two-digit tokens\n")
    f.write("token counts: " + ", ".join(f"{t}:{n}" for t, n in sorted(Counter(toks).items())) + "\n")
    trip = Counter(tuple(toks[i:i + 3]) for i in range(0, len(toks), 3))
    f.write("triples: " + ", ".join(f"{' '.join(t)}:{n}" for t, n in trip.most_common()) + "\n")

for name, s in layers:
    print(f"{name:16s} {len(s):5d}  {s[:70]}{'...' if len(s) > 70 else ''}")
print("re-encode matches post:", ok)
