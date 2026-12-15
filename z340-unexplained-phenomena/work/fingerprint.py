"""Fingerprint statistics of a Z340-like encipherment (plaintext, transposition and key fixed)."""
import numpy as np, os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
from cyclestats import letter_seqs, stats_from_seqs
from pivots import find_pivots
R = np.arange(340) // 17
LET = list(z.P)
PTI = z.PT_INDEX
ROWORDER = list(range(340))
SAME_ROW = [(a, b) for a in range(340) for b in range(a + 1, 340) if LET[a] == LET[b] and a // 17 == b // 17]
ADJ_ROW = [(a, b) for a in range(340) for b in range(a + 1, 340) if LET[a] == LET[b] and b // 17 - a // 17 == 1]
PT5 = [(a, b) for a in range(340) for b in range(340) if PTI[b] - PTI[a] == 5 and LET[a] == LET[b]]
HOMS = dict(z.HOMS)

def ngram_repeats(s, period=1, n=2):
    seen = {}; rep = 0
    for i in range(len(s) - (n - 1) * period):
        g = tuple(s[i + k * period] for k in range(n))
        seen[g] = seen.get(g, 0) + 1
    return sum(v - 1 for v in seen.values() if v > 1)

def evenness(sym):
    t = 0.0
    for l, hs in HOMS.items():
        if len(hs) < 2: continue
        cnt = {}
        for s, ll in zip(sym, LET):
            if ll == l: cnt[s] = cnt.get(s, 0) + 1
        c = [cnt.get(h, 0) for h in hs]; N = sum(c); e = N / len(hs)
        t += sum((x - e) ** 2 / e for x in c)
    return t

def fingerprint(sym, pivots=True):
    sym = list(sym)
    f = {}
    f['same_row_pairs'] = sum(sym[a] == sym[b] for a, b in SAME_ROW)
    f['adj_row_pairs'] = sum(sym[a] == sym[b] for a, b in ADJ_ROW)
    f['rows_no_repeat'] = sum(len(set(sym[r * 17:(r + 1) * 17])) == 17 for r in range(20))
    f['windows17_no_repeat'] = sum(len(set(sym[i:i + 17])) == 17 for i in range(340 - 16))
    cs = stats_from_seqs(letter_seqs(sym, LET, ROWORDER), HOMS)
    cr = stats_from_seqs(letter_seqs(sym, LET, ROWORDER[::-1]), HOMS)
    cp = stats_from_seqs(letter_seqs(sym, LET, z.PT_ORDER), HOMS)
    f['lru_cipher'] = cs['lru']; f['lru_cipher_rev'] = cr['lru']; f['alt_cipher'] = cs['alt']; f['rep_cipher'] = cs['rep']
    f['p2c_cipher'] = cs['p2c']; f['lru_plain'] = cp['lru']; f['alt_plain'] = cp['alt']
    f['bigram_rep_p1'] = ngram_repeats(sym, 1); f['bigram_rep_p19'] = ngram_repeats(sym, 19)
    f['pt5_pairs'] = sum(sym[a] == sym[b] for a, b in PT5)
    f['evenness_chi2'] = evenness(sym)
    if pivots:
        f['pivots'] = len(find_pivots(sym))
    return f

ACTUAL = fingerprint(z.C)
if __name__ == '__main__':
    print(ACTUAL)
