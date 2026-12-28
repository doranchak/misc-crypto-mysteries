"""Cipher 44 (Dostin): 'Dostin' is the other half of the spoonerism of 'Dustin Hoffman', so the
bit groups are Huffman-coded English words (spaces and punctuation kept).

How it was broken
1. Lone 4-bit word 1110 (twice) is A or I. The word 11100111 begins with it and is followed by A,
   so it is 'AS A' -> A=1110, S=0111.
2. The tail '0000110100 <36 bits> 10110111 <37 bits>.' fits THE PASSWORD IS X: the 36-bit word
   contains A S S (1110 0111 0111) right after a 6-bit P, and IS gives I=1011.
3. With those cribs a crossword-style backtracking search (Norvig top-20k word list, each cipher
   word split into 3-10-bit codewords, prefix-free consistency, most-constrained word first)
   filled 26 of 29 words in 23 s: THIS USES A BASIC FORM OF COMPRESSION KNOWN AS A ? TREE WHICH
   REPRESENTS LETTERS WITH ? OF VARIABLE LENGTH DEPENDENT ON THE RELATIVE FREQUENCY THE PASSWORD IS ?
4. The derived code then decodes the three gaps on its own: HUFFMAN, CODONS, DENDRITIC.
This script rebuilds the code from the plaintext words (each split is unique), checks that it is
prefix-free and a complete binary tree, compares its lengths with a Huffman code built from the
message's own letter counts, and decodes every group with it.
Password: dendritic (oracle OK).
"""
import os, re, heapq
from collections import Counter
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
t = open(B + '/src/puzzles/44.txt').read()
body = t[t.index('challenge.') + 10:t.index('Good luck')]
toks = re.findall(r'[01]+|[,.]', body)
W = [x for x in toks if x not in ',.']
CRIB = ("THIS USES A BASIC FORM OF COMPRESSION KNOWN AS A HUFFMAN TREE WHICH REPRESENTS LETTERS "
        "WITH CODONS OF VARIABLE LENGTH DEPENDENT ON THE RELATIVE FREQUENCY THE PASSWORD IS").split()
assert len(CRIB) == len(W) - 1          # last word (the password) is left to the code

def splits(b, w, code):
    out = []
    def rec(i, pos, c):
        if i == len(w):
            if pos == len(b): out.append(dict(c))
            return
        L = w[i]
        if L in c:
            if b.startswith(c[L], pos): rec(i + 1, pos + len(c[L]), c)
            return
        for l in range(2, 12):
            cw = b[pos:pos + l]
            if len(cw) < l: break
            if any(v.startswith(cw) or cw.startswith(v) for v in c.values()): continue
            c[L] = cw; rec(i + 1, pos + l, c); del c[L]
    rec(0, 0, dict(code)); return out

code = {}
for _ in range(3):                       # short words first; keep splits that are unique
    for i in sorted(range(len(CRIB)), key=lambda i: len(W[i])):
        s = splits(W[i], CRIB[i], code)
        if len(s) == 1: code = s[0]
inv = {v: k for k, v in code.items()}
def dec(b):
    out, cur = '', ''
    for ch in b:
        cur += ch
        if cur in inv: out += inv[cur]; cur = ''
    return out + ('[' + cur + ']' if cur else '')
plain = ' '.join(dec(x) if x not in ',.' else x for x in toks).replace(' ,', ',').replace(' .', '.')
print(plain)
print('code:', ' '.join(f'{k}={v}' for k, v in sorted(code.items(), key=lambda x: (len(x[1]), x[1]))))
kraft = sum(2.0 ** -len(v) for v in code.values())
print('Kraft sum (1.0 = complete tree):', kraft)
cnt = Counter(c for w in plain.split() for c in w if c.isalpha())
h = [(n, i, [L]) for i, (L, n) in enumerate(sorted(cnt.items()))]; heapq.heapify(h); depth = Counter()
k = len(h)
while len(h) > 1:
    a, b = heapq.heappop(h), heapq.heappop(h)
    for L in a[2] + b[2]: depth[L] += 1
    heapq.heappush(h, (a[0] + b[0], k, a[2] + b[2])); k += 1
cost = lambda d: sum(cnt[L] * d[L] for L in cnt)
print('bits with this code:', cost({L: len(code[L]) for L in cnt}), ' optimal Huffman bits:', cost(depth))
open(B + '/results/44_plain.txt', 'w').write(plain + '\n')
