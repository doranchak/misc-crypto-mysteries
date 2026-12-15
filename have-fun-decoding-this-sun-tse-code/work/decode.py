#!/usr/bin/env python3
"""Decode u/Damn_carrot's r/cryptograms 1dkyi1h digit string and verify it.

Run from anywhere:  python3 -I work/decode.py   (paths are relative to this file)

Steps
1. read the ciphertext from the archived post record (src/post_arcticshift.json)
2. alignment test: split into 2-digit pairs at offset 0 and offset 1 and see which
   offset lands every pair inside a small code set
3. decode with the key  A..Z = 20..45, '.'=46 ':'=47 ','=48 ';'=49, 90..99 = word break
4. re-encode the plaintext with the same key (+ the observed word-break digits and the
   single-digit pads) and check it reproduces the ciphertext exactly
5. compare word by word with Amiot's 1772 French text of Sun Tzu, Article I
"""
import collections
import difflib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = os.path.join(ROOT, "results")
os.makedirs(RES, exist_ok=True)

post = json.load(open(os.path.join(ROOT, "src", "post_arcticshift.json")))["data"][0]
ct = post["selftext"].strip().split("\n")[-1].strip()
assert ct.isdigit(), "last line of selftext should be the digit string"

log = []
def out(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    log.append(s)

out("ciphertext length:", len(ct), "digits")
out("digit counts:", dict(sorted(collections.Counter(ct).items())))

# ---------- 2. alignment test ----------
CODESET = set(range(20, 50)) | set(range(90, 100))
for off in (0, 1):
    pairs = [ct[i:i + 2] for i in range(off, len(ct) - 1, 2)]
    inset = sum(int(p) in CODESET for p in pairs)
    c = collections.Counter(pairs)
    out(f"offset {off}: {len(pairs)} pairs, {len(c)} distinct, {inset}/{len(pairs)} in 20-49|90-99")

# chance baseline: random digit strings with the same digit frequencies
import random
random.seed(1)
digs = list(ct)
best = 0
for trial in range(2000):
    random.shuffle(digs)
    s = "".join(digs)
    for off in (0, 1):
        pairs = [s[i:i + 2] for i in range(off, len(s) - 1, 2)]
        best = max(best, sum(int(p) in CODESET for p in pairs) / len(pairs))
out(f"shuffled-digit control (2000 shuffles x 2 offsets): best in-set fraction = {best:.3f}")
# a pair is in the set iff its first digit is 2, 3, 4 or 9; chance of that per pair:
import math
f = sum(ct.count(d) for d in "2349") / len(ct)
out(f"P(first digit in 2349) = {f:.3f}; P(all 406 pairs in set by chance) ~ 10^{406 * math.log10(f):.0f}")

# ---------- 3. decode ----------
KEY = {n: chr(ord("A") + n - 20) for n in range(20, 46)}
KEY.update({46: ".", 47: ":", 48: ",", 49: ";"})
for n in range(90, 100):
    KEY[n] = " "

lead, body, tail = ct[0], ct[1:-1], ct[-1]
pairs = [int(body[i:i + 2]) for i in range(0, len(body), 2)]
assert len(body) % 2 == 0
pt = "".join(KEY[p] for p in pairs)
# readable form: a space after punctuation
readable = re.sub(r"([.:,;])", r"\1 ", pt).replace("  ", " ").strip()
out("pads: leading digit", repr(lead), "trailing digit", repr(tail))
out("decoded", len(pairs), "codes")
open(os.path.join(RES, "plaintext.txt"), "w").write(readable + "\n")
out("plaintext written to results/plaintext.txt")

# key usage table
use = collections.Counter(pairs)
with open(os.path.join(RES, "key_usage.txt"), "w") as f:
    for n in sorted(use):
        f.write(f"{n:02d}\t{KEY[n] if KEY[n] != ' ' else '(word break)'}\t{use[n]}\n")
out("code usage written to results/key_usage.txt")

# ---------- 4. re-encode ----------
breaks = [p - 90 for p in pairs if p >= 90]
INV = {v: k for k, v in KEY.items() if v != " "}
it = iter(breaks)
enc = lead + "".join(f"{(90 + next(it)) if ch == ' ' else INV[ch]:02d}" for ch in pt) + tail
out("re-encode reproduces ciphertext exactly:", enc == ct)
out("word-break variant digits (90+d), in order:", "".join(map(str, breaks)))
# does the variant sequence hide letters?  read it as pairs under A=20 and A=01, both offsets
bs = "".join(map(str, breaks))
for off in (0, 1):
    pp = [int(bs[i:i + 2]) for i in range(off, len(bs) - 1, 2)]
    a20 = sum(20 <= n <= 45 for n in pp)
    a01 = sum(1 <= n <= 26 for n in pp)
    out(f"  variant digits as pairs, offset {off}: {a20}/{len(pp)} in A=20 range, {a01}/{len(pp)} in A=01 range (no words either way)")

# ---------- 5. compare with Amiot 1772 ----------
AMIOT = ("Sun-tse dit : les troupes sont la grande affaire d'un Etat; c'est d'elles que dependent "
         "la vie ou la mort des Sujets, l'agrandissement ou la decadence de l'Empire : ne pas faire "
         "de serieuses reflexions sur ce qui les concerne, ne pas travailler a les bien regler, c'est "
         "montrer une trop grande indifference pour la conservation ou pour la perte de ce qu'on a de "
         "plus cher, & c'est ce qu'on ne doit pas trouver parmi nous.")
def words(s):
    s = s.upper().replace("-", " ").replace("'", " ")
    return re.findall(r"[A-Z&]+|[.:,;]", s)
a, b = words(AMIOT), words(pt)
sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
diffs = []
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op != "equal":
        diffs.append(f"{op}: Amiot {a[i1:i2]} -> post {b[j1:j2]}")
out(f"tokens: Amiot {len(a)}, post {len(b)}, matching {sum(x.size for x in sm.get_matching_blocks())}")
for d in diffs:
    out("  ", d)

open(os.path.join(RES, "decode_log.txt"), "w").write("\n".join(log) + "\n")
