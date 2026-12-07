"""Shared data for the Z408 last-18 study."""
import os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
ROWS = open(os.path.join(D, 'z408.txt')).read().split()
C = ''.join(ROWS)                       # 408 symbols (font codes)
P = ''.join(open(os.path.join(D, 'z408-pt.txt')).read().split())  # as enciphered
assert len(C) == 408 and len(P) == 408
N_BODY = 390
BODY_C, BODY_P = C[:N_BODY], P[:N_BODY]
LAST = C[N_BODY:]                       # 18 symbols
LASTP = P[N_BODY:]                      # EBEORIETEMETHHPITI
KEY = {}
for s, l in zip(BODY_C, BODY_P):
    KEY.setdefault(s, l)
    assert KEY[s] == l, (s, l)
HOMS = collections.defaultdict(list)
for s in sorted(KEY): HOMS[KEY[s]].append(s)
SYMS = sorted(KEY)
assert ''.join(KEY[s] for s in LAST) == LASTP == 'EBEORIETEMETHHPITI'
Z340 = ''.join(open(os.path.join(D, 'z340.txt')).read().split())
Z340P = ''.join(open(os.path.join(D, 'z340-pt.txt')).read().split())
def rc(i):  # 0-based index -> (row, col) 1-based
    return i // 17 + 1, i % 17 + 1
