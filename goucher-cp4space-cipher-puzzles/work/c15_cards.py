"""Cipher 15: 52 cards (hearts/clubs only) -> 26 letters; undo faro out-shuffles."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import qscore
cards = """H10 C5 C5 H5 CQ H7 CQ C8 C4 C5 H2 H3 HA CA C5 H6 C6 H6 H2 H10 C5 H2 H6 H5 H2
C4 CQ C9 H9 H6 C9 H6 HA C5 C7 H9 H7 C5 C8 HA C9 H6 H6 H3 C3 CA C9 C4 H3 C5 C8 H6""".split()
assert len(cards) == 52
open(os.path.dirname(os.path.abspath(__file__))+'/../src/ct/15.txt', 'w').write(' '.join(cards)+'\n')
R = {'A': 1, 'J': 11, 'Q': 12, 'K': 13}
def letter(c):
    r = R.get(c[1:], None) or int(c[1:]); return chr(64 + r + (13 if c[0] == 'C' else 0))
def out_shuffle(d): h = len(d)//2; return [x for p in zip(d[:h], d[h:]) for x in p]
def inv_out(d): return d[0::2] + d[1::2]
s = [letter(c) for c in cards]
for k in range(8):
    a = s[:]
    for _ in range(k): a = inv_out(a)
    b = s[:]
    for _ in range(k): b = out_shuffle(b)
    print(k, ''.join(a), round(qscore(''.join(a)), 2), ''.join(b), round(qscore(''.join(b)), 2))
