#!/usr/bin/env python3
"""Reproduce the solution of u/IKilledThatFox's "Random cipher I made"
(r/Cipher 1rti54q, 2026-03-14).

Simple version  : each QWERTY letter -> the symbol in the same place on
                  Gboard's second symbols page (=\\<).
Complicated one : the same key, but the n-th time a letter occurs in a
                  sentence its key is moved n-1 places to the right
                  (wrapping round inside its keyboard row).

Run:  python3 solve.py [path/to/count_1w.txt]
With a word-frequency file it also re-runs the dictionary beam search that
found the plaintext; without one it only verifies.
"""
import json, math, os, sys

ROWS = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]
# Gboard "=\<" page laid over QWERTY.  Row 2 has ten symbols for nine
# letters: K sits between { and } (the OP typed both for K in QUICK).
KEY = dict(zip("QWERTYUIOP", "~`|•√π÷×§∆"))
KEY.update(zip("ASDFGHJKL", "£¢€¥^°={\\"))
KEY.update(zip("ZXCVBNM", "%©®™✓[]"))
SYM2LET = {v: k for k, v in KEY.items()}
SYM2LET["}"] = "K"

def pos(ch):
    for r, row in enumerate(ROWS):
        if ch in row:
            return r, row.index(ch)
    raise KeyError(ch)

def base(ctext):
    """Read symbols as the letters on the same keys (no shift)."""
    return "".join(SYM2LET.get(c, c) for c in ctext)

def encode_simple(ptext):
    return "".join(KEY.get(c, c) for c in ptext.upper())

def encode_complicated(ptext, restart_each_line=True):
    out, cnt = [], {}
    for ch in ptext.upper():
        if ch == "\n" and restart_each_line:
            cnt = {}
        if ch not in KEY:
            out.append(ch)
            continue
        r, i = pos(ch)
        row = ROWS[r]
        n = cnt.get(ch, 0)
        out.append(KEY[row[(i + n) % len(row)]])
        cnt[ch] = n + 1
    return "".join(out)

def shifts(ptext, ctext):
    """Observed shift of every letter (cipher key minus plain key, in-row)."""
    res = []
    for p, c in zip(ptext, ctext):
        if p == " ":
            continue
        rp, ip = pos(p)
        rc, ic = pos(SYM2LET[c])
        assert rp == rc, (p, c)
        res.append((p, (ic - ip) % len(ROWS[rp])))
    return res

# ---------------------------------------------------------------- the post
HERE = os.path.dirname(os.path.abspath(__file__))
post = json.load(open(os.path.join(HERE, "work", "reddit_post_arctic_shift.json")))["data"][0]
lines = [l for l in post["selftext"].split("\n") if l.strip() and l.strip() != "."
         and not l.startswith(("Here", "And here"))]
S1, S2, C1, C2 = lines
print("raw post lines (from the markdown source, carets intact):")
for l in lines:
    print("   ", l)

PS1 = "THIS IS A SECRET MESSAGE"
PS2 = "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG"
PC1 = "THIS IS REALLY COMPLICATED TO ME"
PC2 = "I NEED SOME SORT OF PROGRAM FOR THIS PROBABLY"

print("\n== simple version: read every symbol as its key ==")
for c, p in ((S1, PS1), (S2, PS2)):
    print("  cipher:", c)
    print("  keys  :", base(c))
    print("  plain :", p)
    enc = encode_simple(p)
    diff = [(pp, cc, ee) for pp, cc, ee in zip(p, c.replace("{}", "{"), enc) if cc != ee]
    print("  differences from a clean encoding:", diff or "none")

print("\n== complicated version ==")
for c, p in ((C1, PC1), (C2, PC2)):
    print("  cipher :", c)
    print("  keys   :", base(c))
    print("  plain  :", p)
    obs = shifts(p, c)
    exp, cnt = [], {}
    for ch, _ in obs:
        exp.append(cnt.get(ch, 0) % len(ROWS[pos(ch)[0]]))
        cnt[ch] = cnt.get(ch, 0) + 1
    print("  shift used    :", "".join(str(s) for _, s in obs))
    print("  n-1 (rule)    :", "".join(str(e) for e in exp),
          " mismatches:", sum(1 for (_, s), e in zip(obs, exp) if s != e))
    print("  clean encoding:", encode_complicated(p))

# The OP's own tally for line 2 explains all 11 mismatches with 3 slips.
def op_tally(ptext, ctext):
    cnt, bad = {}, 0
    obs = iter(shifts(ptext, ctext))
    for wi, w in enumerate(ptext.split(" ")):
        for li, ch in enumerate(w):
            _, s = next(obs)
            if s != cnt.get(ch, 0) % len(ROWS[pos(ch)[0]]):
                bad += 1
            if wi == 0:
                continue                         # slip 1: opening "I" never tallied
            if w == "NEED" and li == 2:
                cnt["R"] = cnt.get("R", 0) + 1   # slip 2: 2nd E (written with R's key) tallied as R
                continue
            if w == "SORT" and ch == "O":
                continue                         # slip 3: SORT's O (written with P's key) not tallied
            cnt[ch] = cnt.get(ch, 0) + 1
    return bad
print("\n  line 2 mismatches under the OP-tally model with 3 slips:", op_tally(PC2, C2))

print("\n  what Reddit displayed (carets turned into superscript):")
print("   ", C2.replace("^", ""))
print("  -> two letters vanish: the G of PROGRAM and the F of FOR were both '^'")

print("\n  hint 16 1 14 7 18 1 13 =",
      "".join(chr(64 + int(n)) for n in "16 1 14 7 18 1 13".split()))

# --------------------------------------------- optional dictionary search
if len(sys.argv) > 1:
    freq = {}
    for line in open(sys.argv[1]):
        w, c = line.split()
        if w.isalpha() and (len(w) > 1 or w in "ia"):
            freq[w.upper()] = int(c)
        if len(freq) >= 20000:
            break
    tot = sum(freq.values())
    LP = {w: math.log10(c / tot) for w, c in freq.items()}
    bylen = {}
    for w in LP:
        bylen.setdefault(len(w), []).append(w)

    def step(w, cw, cnt, resync):
        cnt, d = dict(cnt), 0
        for x, c in zip(w, cw):
            rx, ix = pos(x)
            rc, ic = pos(c)
            if rx != rc:
                return None
            n = len(ROWS[rx])
            s = (ic - ix) % n
            if cnt.get(x, 0) % n != s:
                if not resync:
                    return None
                d += 1
            cnt[x] = (s if resync else cnt.get(x, 0)) + 1
        return d, cnt

    def beam(ctext, resync, pen=2.0, width=300):
        cws = [base(w) for w in ctext.split()]
        beams = [(0.0, 0, [], {})]
        for cw in cws:
            nb = []
            for sc, dv, ws, cnt in beams:
                for w in bylen.get(len(cw), []):
                    r = step(w, cw, cnt, resync)
                    if r:
                        nb.append((sc + LP[w] - pen * r[0], dv + r[0], ws + [w], r[1]))
            nb.sort(key=lambda t: -t[0])
            beams = nb[:width]
            if not beams:
                return [("dead at " + cw,)]
        return [(round(b[0], 1), b[1], " ".join(b[2])) for b in beams[:5]]

    print("\n== dictionary beam search, strict rule ==")
    for c in (C1, C2):
        for b in beam(c, False):
            print("   ", b)
    print("== tolerant (tally may slip; penalty 2 per slip, tally resyncs) ==")
    for b in beam(C2, True):
        print("   ", b)
