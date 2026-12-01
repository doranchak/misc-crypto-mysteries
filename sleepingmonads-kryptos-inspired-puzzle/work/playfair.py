import sys
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/sleepingmonads-kryptos-inspired-puzzle/work')
from ngram import score
def square(key, merge=('J','I')):
    s = ''
    for ch in (key + 'ABCDEFGHIJKLMNOPQRSTUVWXYZ').upper():
        if ch == merge[0]: ch = merge[1]
        if ch.isalpha() and ch not in s: s += ch
    return s
def pf_dec(c, sq):
    pos = {ch: divmod(i, 5) for i, ch in enumerate(sq)}
    out = []
    for i in range(0, len(c) - 1, 2):
        a, b = c[i], c[i+1]
        (r1, c1), (r2, c2) = pos[a], pos[b]
        if r1 == r2: out += [sq[r1*5 + (c1-1) % 5], sq[r2*5 + (c2-1) % 5]]
        elif c1 == c2: out += [sq[((r1-1) % 5)*5 + c1], sq[((r2-1) % 5)*5 + c2]]
        else: out += [sq[r1*5 + c2], sq[r2*5 + c1]]
    return ''.join(out)
