"""Challenge 9: Aztec tokens -> clock-hand digits -> tap code -> shift by the first 100 digits of phi.

Run: /opt/homebrew/bin/python3.11 -I work/ch09_tap_phi.py
Phases from the LSB hint "CLUES IN PHASES: 1 TICK-TOCK 2 TAP 3 PHI":
  1 tick-tock: each token is a clock hand,  /=1  //=2  -=3  -/=4  \\=5
  2 tap: consecutive digit pairs (row, column) in the 5x5 tap square (no K; C stands for K)
  3 phi: add digit i mod 100 of phi = 1.6180339887... (the key is the first 100 digits, repeated)
Because the tap square has no K, an intermediate letter K was tapped as C; such letters come out 8 too
low.  Each C is re-read as K where that gives English (quadgram score), and a C that decodes to I at a
sentence end is re-read as K too (giving Q, which the OP uses as a full stop)."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from common import qscore
PHI100 = ('16180339887498948482045868343656381177203091798057'
          '62862135448622705260462818902449707207204189391137')
CLOCK = {'/': 1, '//': 2, '-': 3, '-/': 4, '\\': 5}
TAP = 'ABCDEFGHIJLMNOPQRSTUVWXYZ'
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def decode(text):
    toks = text.split('CLUE')[0].split()
    d = [CLOCK[t] for t in toks]
    tap = [TAP[(d[i] - 1) * 5 + d[i + 1] - 1] for i in range(0, len(d) - 1, 2)]
    out = lambda inter: ''.join(A[(A.index(c) + int(PHI100[i % 100])) % 26] for i, c in enumerate(inter))
    raw = out(tap)
    inter = list(tap)
    for i, c in enumerate(tap):
        if c != 'C': continue
        best = None
        for ch in 'CK':
            inter[i] = ch
            s = qscore(out(inter)[max(0, i - 6):i + 7])
            if best is None or s > best[0]: best = (s, ch)
        inter[i] = best[1]
    o = out(inter)
    # a C that came out as 'I' before a new sentence (or at the very end) is a K -> 'Q' (full stop)
    for i, c in enumerate(tap):
        if c == 'C' and o[i] == 'I' and (i == len(o) - 1 or o[i + 1:i + 4] == 'THE'):
            inter[i] = 'K'
    o = out(inter)
    return dict(tokens=len(toks), digits=''.join(map(str, d)), tap=''.join(tap), raw=raw, plain=o,
                k_positions=[i for i, c in enumerate(inter) if c == 'K'])
if __name__ == '__main__':
    r = decode(open(os.path.join(ROOT, 'results', 'ch09_aztec_text.txt'), encoding='utf-8').read())
    print(r['tokens'], 'tokens ->', len(r['tap']), 'tap letters')
    print('tap :', r['tap']); print('raw :', r['raw']); print('plain:', r['plain'])
    print('K positions:', r['k_positions'])
