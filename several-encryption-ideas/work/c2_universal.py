# Cipher 2: decode the expanded bit stream with self-delimiting integer codes and test isomorphism with the crib
import os, re
from collections import Counter
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
c = open(os.path.join(base, 'results/c2_ciphertext.txt')).read().strip()
y = open(os.path.join(base, 'private/plaintext_yefim.txt')).read()
VAL = {}
for i, ch in enumerate('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'): VAL[ch] = i
vals = [1 if ch == '.' else VAL[ch] for ch in c]
def stream(vals, first):
    out = []; b = first
    for v in vals:
        out.append(b * v); b = '1' if b == '0' else '0'
    return ''.join(out)
def fib_decode(B):
    out = []; cur = ''
    i = 0; F = [1, 2]
    while len(F) < 60: F.append(F[-1] + F[-2])
    while i < len(B):
        if B[i] == '1' and cur.endswith('1'):
            out.append(sum(F[k] for k, b in enumerate(cur) if b == '1')); cur = ''
        else:
            cur += B[i]
        i += 1
    return out, cur
def unary(B, stop):
    parts = B.split(stop)
    return [len(p) + 1 for p in parts[:-1]], parts[-1]
TT = {'letters': re.sub(r'[^A-Z]', '', y.upper()),
      'letters+space': re.sub(r' +', ' ', re.sub(r'[^A-Z ]', ' ', y.upper().replace('’', ''))).strip(),
      'raw': y.replace('\n', ' ').strip()}
def iso_score(seq, T, n=150):
    m = {}; inv = {}; bad = 0
    for a, t in zip(seq[:n], T[:n]):
        if m.setdefault(a, t) != t: bad += 1
        if inv.setdefault(t, a) != a: bad += 1
    return bad
for first in '01':
    B = stream(vals, first)
    for name, (seq, rest) in (('fibonacci', fib_decode(B)), ('unary stop=1', unary(B, '1')), ('unary stop=0', unary(B, '0'))):
        print(f'first={first} {name:13s} n={len(seq):5d} leftover={len(rest)} max={max(seq)} distinct={len(set(seq))} top={Counter(seq).most_common(5)}')
        for tn, T in TT.items():
            for skip in range(0, 3):
                print(f'      vs {tn:13s} skip={skip} conflicts in first 150: {iso_score(seq[skip:], T)}')
