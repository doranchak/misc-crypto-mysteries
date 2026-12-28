"""Cipher 24 (ADFGVX, same key for transposition and substitution): dictionary attack on the
transposition keyword, scored by the index of coincidence of the resulting ADFGVX pairs."""
import sys, os, re, numpy as np
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
t = open(B+'/src/puzzles/24.txt').read().split('=== COMMENTS')[0]
ct = ''.join(re.findall(r'[ADFGVX]{3,}', t[t.index('FFXGDX'):t.index('I’ve also')]))
open(B+'/src/ct/24.txt', 'w').write(ct+'\n')
L = len(ct); print('len', L)
def order(key):
    return sorted(range(len(key)), key=lambda i: (key[i], i))
def untrans(ct, key):
    n = len(key); rows = -(-len(ct)//n); full = len(ct) % n or n
    collen = [rows if i < full else rows-1 for i in range(n)]
    cols = [None]*n; p = 0
    for i in order(key):
        cols[i] = ct[p:p+collen[i]]; p += collen[i]
    return ''.join(cols[c][r] for r in range(rows) for c in range(n) if r < len(cols[c]))
def pair_ioc(s):
    m = {c: i for i, c in enumerate('ADFGVX')}
    a = np.array([m[c] for c in s]); pr = a[0::2][:len(a)//2]*6 + a[1::2][:len(a)//2]
    f = np.bincount(pr, minlength=36); n = f.sum(); return (f*(f-1)).sum()/(n*(n-1))*36
if __name__ == '__main__':
    words = set()
    for w in open('/usr/share/dict/words'):
        w = w.strip().upper()
        if 3 <= len(w) <= 20 and w.isalpha(): words.add(w)
    keys = set()
    for w in words:
        keys.add(w); keys.add(''.join(dict.fromkeys(w)))  # with and without repeated letters
    res = []
    seen = {}
    for k in keys:
        o = tuple(order(k))
        if o in seen: continue
        seen[o] = k
        res.append((pair_ioc(untrans(ct, k)), k))
    res.sort(reverse=True)
    for r in res[:10]: print(round(r[0], 3), r[1])
