"""Word coverage of candidate decodings (fraction of letters covered by dictionary words >=3 letters,
best segmentation).  Usage: coverage.py <count_1w.txt> <cand_file> <text_col> [n]"""
import sys
words = set()
for i, line in enumerate(open(sys.argv[1])):
    if i >= 20000: break
    w = line.split('\t')[0].upper()
    if len(w) >= 3 or w in ('A', 'I', 'AN', 'AT', 'BE', 'BY', 'DO', 'GO', 'HE', 'IF', 'IN', 'IS', 'IT', 'ME', 'MY', 'NO', 'OF', 'ON', 'OR', 'SO', 'TO', 'UP', 'US', 'WE'):
        words.add(w)
def cov(s):
    s = ''.join(c for c in s.upper() if c.isalpha())
    n = len(s); best = [0] * (n + 1)
    for i in range(1, n + 1):
        best[i] = best[i - 1]
        for L in range(1, min(12, i) + 1):
            if s[i - L:i] in words: best[i] = max(best[i], best[i - L] + L)
    return best[n] / max(1, n)
col = int(sys.argv[3]); N = int(sys.argv[4]) if len(sys.argv) > 4 else 20
rows = [l.rstrip('\n').split('\t') for l in open(sys.argv[2])][:N]
for r in rows:
    print('%.2f' % cov(r[col]), '\t'.join(x for i, x in enumerate(r) if i != col))
