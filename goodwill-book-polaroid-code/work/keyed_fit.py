"""Keyed 6x6 squares: keyword (repeats removed) then the rest of A-Z (+0-9 or +digits first), filled
row-major or column-major; rows/columns may be labelled by the glyphs in any order.  Checks every
word in a word list as keyword against the recovered pair table.
Usage: python3.11 -I keyed_fit.py <count_1w.txt>"""
import sys
KNOWN = {'AB': 'W', 'BC': 'H', 'DE': 'E', 'AE': 'R', 'AC': 'D', 'CF': 'I', 'AA': 'S', 'DD': 'A', 'CB': 'P'}
words = [l.split('\t')[0].upper() for l in open(sys.argv[1])][:50000]
words = [w for w in words if w.isalpha()] + ['']
hits = 0
for wt in ('W', 'T'):
    known = dict(KNOWN); known['AB'] = wt
    for kw in words:
        key = ''.join(dict.fromkeys(kw))
        for tail in ('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'):
            seq = key + ''.join(c for c in tail if c not in key)
            for fill in ('row', 'col'):
                pos = {}
                for i, ch in enumerate(seq[:36]):
                    r, c = divmod(i, 6)
                    pos[ch] = (r, c) if fill == 'row' else (c, r)
                rowreq, colreq, ok = {}, {}, True
                for tok, L in known.items():
                    if L not in pos: ok = False; break
                    r, c = pos[L]
                    for d, g, v in ((rowreq, tok[0], r), (colreq, tok[1], c)):
                        if d.get(g, v) != v: ok = False
                        d[g] = v
                if ok and len(set(rowreq.values())) == len(rowreq) and len(set(colreq.values())) == len(colreq):
                    hits += 1
                    if hits <= 30: print('FIT', wt, kw, fill, len(tail), rowreq, colreq)
print('keyed squares consistent:', hits)
