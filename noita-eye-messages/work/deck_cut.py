"""Swap-then-cut deck (lead 3, second family). Swap top with position k(p), show the new
top, then cut the deck by a fixed c. A shown card drifts by -c per step, so it is shown
again exactly when k(p_j) == -(j-i)c: the look-back gap to the previous occurrence of C[j]
is a function of the plaintext symbol at j only. Prediction: in copies of identical
plaintext, aligned positions have equal look-back gaps even when the earlier occurrence
lies outside the copy. Test only those 'long-range' positions (inside-window repeats
match by construction)."""
import sys, os, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from noita import load, NAMES
import chain_clean as C
HERE = os.path.dirname(os.path.abspath(__file__))

def gaps(c):
    last = {}; g = []
    for t, v in enumerate(c):
        g.append(t - last[v] if v in last and last[v] >= 1 else None); last[v] = t
    return g

def test(M, wins):
    G = {n: gaps(M[n]) for n in NAMES}
    agree = tot = 0; rows = []
    for w in wins:
        u, v = w['span']
        for k in w['cov']:
            j = k + w['shift']; ga, gb = G[w['a']][k], G[w['b']][j]
            if ga is None or gb is None: continue
            if k - ga >= u and j - gb >= u + w['shift']: continue   # both inside: trivial
            tot += 1; agree += ga == gb
            rows.append((w['a'], k, ga, w['b'], j, gb))
    return agree, tot, rows

if __name__ == '__main__':
    M = load()
    wins = C.windows_for(json.load(open(os.path.join(HERE, 'alignments.json')))['isomorph'], M)
    a, t, rows = test(M, wins)
    # null: chance two independent gaps agree, from the eyes' own gap distribution
    allg = [g for n in NAMES for g in gaps(M[n]) if g]
    from collections import Counter
    c = Counter(allg); n = len(allg); p_same = sum((v / n) ** 2 for v in c.values())
    print('EYES long-range aligned positions:', t, 'equal gaps:', a, 'expected by chance %.1f' % (t * p_same))
    for r in rows[:12]: print('   ', r)
    json.dump(dict(agree=a, total=t, expected=t * p_same), open(os.path.join(HERE, 'deck_cut.json'), 'w'), indent=1)
