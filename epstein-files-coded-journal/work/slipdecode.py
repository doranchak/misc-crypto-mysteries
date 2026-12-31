"""Slip-tolerant decoder for the two-row journal code.

The writer sometimes puts two consecutive letters in the same row (or skips one), which
flips the top/bottom phase for the rest of the line.  Strict alternation (railfence.decode)
then garbles the tail.  Here every order-preserving merge of the two rows is allowed; a
beam search picks the merge that maximises an English 5-gram score (AZdecrypt table,
jarlve reddit v1912) minus a penalty for each break of the alternation.  Punctuation and
'#' travel with the letter before them.
usage: slipdecode.py trans/FILE.txt [penalty]
"""
import gzip, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from railfence import decode as strict
TABLE = os.path.expanduser('~/projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams/5-grams_english_jarlve_reddit_v1912.gz')
_T = None
def table():
    global _T
    if _T is None:
        _T = gzip.open(TABLE).read()
    return _T

def tokens(row):
    out = []
    for c in row.replace(' ', ''):
        if c.isalnum() or c == '#':
            out.append(c)
        elif out:
            out[-1] += c
        else:
            out.append(c)
    return out

def score5(ctx):
    a = [ord(c) - 65 for c in ctx]
    if any(x < 0 or x > 25 for x in a): return None
    k = (((a[0] * 26 + a[1]) * 26 + a[2]) * 26 + a[3]) * 26 + a[4]
    return table()[k]

def slip_decode(top, bot, penalty=300, beam=400):
    T, B = tokens(top), tokens(bot)
    # state: (i, j, lastrow, letters_tail(str), text, score, slips)
    beams = [(0, 0, 1, '', '', 0.0, 0)]
    total = len(T) + len(B)
    for step in range(total):
        nxt = {}
        for i, j, last, tail, text, sc, sl in beams:
            for row in (0, 1):
                if row == 0 and i >= len(T): continue
                if row == 1 and j >= len(B): continue
                tok = T[i] if row == 0 else B[j]
                s = sc; slips = sl
                if row == last and step > 0:
                    s -= penalty; slips += 1
                if step == 0 and row == 1:
                    s -= penalty; slips += 1
                ch = tok[0].upper()
                nt = (tail + ch)[-5:] if ch.isalpha() else tail
                if ch.isalpha() and len(nt) == 5:
                    v = score5(nt)
                    if v is not None: s += v
                elif ch == '#':
                    s += 120  # neutral-ish
                key = (i + (row == 0), j + (row == 1), row, nt[-4:])
                cand = (key[0], key[1], row, nt, text + tok, s, slips)
                if key not in nxt or nxt[key][5] < s:
                    nxt[key] = cand
        beams = sorted(nxt.values(), key=lambda b: -b[5])[:beam]
    best = max(beams, key=lambda b: b[5])
    return best[4], best[6]

if __name__ == '__main__':
    from check import read_pairs
    pen = float(sys.argv[2]) if len(sys.argv) > 2 else 300
    for k, p in enumerate(read_pairs(sys.argv[1])):
        t, b = p[0], (p[1] if len(p) > 1 else '')
        s = strict(t, b); d, n = slip_decode(t, b, pen)
        flag = '' if n == 0 else f'   [{n} slip(s); strict: {s}]'
        print(f'{k+1:2d}: {d}{flag}')
