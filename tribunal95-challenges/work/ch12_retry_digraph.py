"""Challenge 12 first word, retry of 26 December 2026."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
import math, itertools
A25 = 'ABCDEFGHIKLMNOPQRSTUVWXYZ'  # J merged
W = {}
for line in open(os.path.join(HERE, 'data', 'count_1w_top50k.txt')):
    w, c = line.split()
    if w.isalpha() and (len(w) >= 3 or w in ('a','i','an','at','be','by','do','go','he','if','in','is','it','me','my','no','of','on','or','so','to','up','us','we','am','as')):
        W[w.upper()] = math.log10(int(c))
def seg(s):
    s = s.replace('J', 'I')
    n = len(s); best = [0.0] + [-1e9] * n
    for i in range(1, n + 1):
        best[i] = best[i-1] - 4.0
        for j in range(max(0, i - 14), i):
            w = s[j:i]
            if w in W: best[i] = max(best[i], best[j] + W[w] - 8.5)
    return best[n]
def sq(k):
    s = ''
    for c in (k.replace('J', 'I') + A25):
        if c not in s: s += c
    return s
KEYS = """BINGO OGNIB SECRET TERCES VIGNERE VIGENERE REVERSE SHESHACH BABEL NAGASAKI FATMAN FATMANCITY SPAMMIMIC PASSWORD HINT
ENIGMA AMGINE ATBASH QWERTY DVORAK BLOOD RING WIND LAUGHTER TEAPOT LETTER CLUE RIDDLE TRIBUNAL PUZZLE CHALLENGE TWELVE
HIROSHIMA MORSE CIPHER KEY EMPTY RAINBOW CROSS ELEVEN SALT WAKANDA GRAHAM ARCHIMEDES DIRAPH DIGRAPH SPIRAL DIAGONAL
BLOWFISH SECRETVIGNERE VIGNERESECRET PLAYFAIR KEYWORD""".split()
KEYS = list(dict.fromkeys(KEYS)) + ['']
texts = {'w': 'OFRBNINCDFBR', 'raw': 'GYKWFOFERYWK'}
texts.update({k + '_rev': v[::-1] for k, v in list(texts.items())})
def pos(S):
    return {c: divmod(i, 5) for i, c in enumerate(S)}
def playfair_dec(t, S):
    P = pos(S); o = ''
    for a, b in zip(t[0::2], t[1::2]):
        (ra, ca), (rb, cb) = P[a], P[b]
        if ra == rb: o += S[ra*5 + (ca-1) % 5] + S[rb*5 + (cb-1) % 5]
        elif ca == cb: o += S[((ra-1) % 5)*5 + ca] + S[((rb-1) % 5)*5 + cb]
        else: o += S[ra*5 + cb] + S[rb*5 + ca]
    return o
def foursq_dec(t, S1, S2, P=A25):
    # cipher squares S1 (top-right), S2 (bottom-left); plain squares standard
    p1, p2 = pos(S1), pos(S2); o = ''
    for a, b in zip(t[0::2], t[1::2]):
        (ra, ca), (rb, cb) = p1[a], p2[b]
        o += P[ra*5 + cb] + P[rb*5 + ca]
    return o
def twosq_dec(t, S1, S2, vertical):
    p1, p2 = pos(S1), pos(S2); o = ''
    for a, b in zip(t[0::2], t[1::2]):
        (ra, ca), (rb, cb) = p1[a], p2[b]
        if vertical:
            if ca == cb: o += a + b
            else: o += S1[ra*5 + cb] + S2[rb*5 + ca]
        else:
            if ra == rb: o += b + a
            else: o += S1[ra*5 + cb] + S2[rb*5 + ca]
    return o
def bifid_dec(t, S, period):
    P = pos(S); o = ''
    for i in range(0, len(t), period):
        blk = t[i:i+period]
        nums = []
        for c in blk: nums += list(P[c])
        n = len(blk); rows, cols = nums[:n], nums[n:]
        o += ''.join(S[r*5 + c] for r, c in zip(rows, cols))
    return o
res = []
for tn, t in texts.items():
    t = t.replace('J', 'I')
    for k in KEYS:
        S = sq(k)
        res.append((seg(playfair_dec(t, S)), playfair_dec(t, S), f'{tn} playfair {k}'))
        for p in (2, 3, 4, 5, 6, 7, 12):
            x = bifid_dec(t, S, p); res.append((seg(x), x, f'{tn} bifid{p} {k}'))
    for k1, k2 in itertools.product(KEYS, KEYS):
        S1, S2 = sq(k1), sq(k2)
        x = foursq_dec(t, S1, S2); res.append((seg(x), x, f'{tn} foursq {k1}/{k2}'))
        for v in (0, 1):
            x = twosq_dec(t, S1, S2, v); res.append((seg(x), x, f'{tn} twosq{"V" if v else "H"} {k1}/{k2}'))
res.sort(reverse=True)
seen = set(); n = 0
for sc, s, d in res:
    if s in seen: continue
    seen.add(s); n += 1; print(round(sc, 1), s, d)
    if n > 25: break
print(len(res))
