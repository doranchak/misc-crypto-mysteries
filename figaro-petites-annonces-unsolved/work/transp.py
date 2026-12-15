"""transp.py TEXT...: brute-force simple transpositions (reversal, rail fence 2-6, columnar width 2-8 with all
column orders, read by rows or by columns, both directions) scored with the no-space French 4-gram LM."""
import sys, itertools
from array import array
LM = array('f'); LM.frombytes(open('work/fr_fig_nosp.bin', 'rb').read())
def score(s):
    A = B = C = 26; t = 0.0
    for ch in s:
        d = ord(ch) - 97
        if not 0 <= d < 26: continue
        t += LM[((A*27+B)*27+C)*27+d]; A, B, C = B, C, d
    return t / max(1, len(s))
def rail(s, k):
    n = len(s); pat = list(range(k)) + list(range(k - 2, 0, -1)); rails = [pat[i % len(pat)] for i in range(n)]
    order = sorted(range(n), key=lambda i: (rails[i], i)); out = [''] * n
    for j, i in enumerate(order): out[i] = s[j]
    return ''.join(out)
def col_dec(s, perm):  # ciphertext read off columns in order perm; plaintext written by rows
    n = len(s); w = len(perm); h = -(-n // w); full = n % w or w
    lens = [h if c < full else h - 1 for c in range(w)]
    cols = {}; p = 0
    for c in perm: cols[c] = s[p:p + lens[c]]; p += lens[c]
    return ''.join(cols[c][r] for r in range(h) for c in range(w) if r < len(cols[c]))
def col_enc(s, perm):
    w = len(perm); return ''.join(s[c::w] for c in perm)
for t in sys.argv[1:]:
    s = ''.join(c for c in t.lower() if c.isalpha()); res = []
    for x, nm in ((s, 'id'), (s[::-1], 'rev')):
        res.append((score(x), nm, x))
        for k in range(2, 7): res.append((score(rail(x, k)), f'{nm}-rail{k}', rail(x, k)))
        for w in range(2, 9):
            for perm in itertools.permutations(range(w)):
                d = col_dec(x, perm); res.append((score(d), f'{nm}-coldec{perm}', d))
                e = col_enc(x, perm); res.append((score(e), f'{nm}-colenc{perm}', e))
    res.sort(reverse=True)
    print(t)
    for r in res[:4]: print(f'  {r[0]:.3f} {r[1]} {r[2]}')
