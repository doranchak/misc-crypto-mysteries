#!/usr/bin/env python3
"""Write ../transcription.json: every glyph cell of the photo with its box
(source/gbs9f7cc1ofh1.jpg pixels), transcription code, word number and reading.

Grid: the writer put one glyph in each major square of the graph paper
(~186 px).  Ruled lines (y) were measured on the photo; the column period and
offset per row were fitted to the faint vertical grid lines (see cells.py)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from parse import parts
from key import VOWEL, TR, BR

L = [280, 466, 654, 841, 1029, 1215, 1402, 1589, 1773, 1957]
G = {1: (187, 8), 2: (186.5, 13), 3: (186, 18), 4: (185.5, 24), 5: (185, 29),
     6: (185, 30), 7: (185.5, 26), 8: (184.5, 36), 9: (184, 41)}

def box(r, c):
    per, off = G[r]
    x0 = off + (c - 1) * per
    return [round(x0), L[r - 1], round(x0 + per), L[r]]

codes = [l.split(':', 1)[1] for l in open(os.path.join(HERE, 'trans.txt')) if l[0].isdigit()]
cells = [l.split(':', 1)[1] for l in open(os.path.join(HERE, 'cellmap.txt')) if l[0].isdigit()]
out = []
wordno = 0
for r, (cl, ml) in enumerate(zip(codes, cells), 1):
    cw = [w.split() for w in cl.split('|')]
    mw = [w.split() for w in ml.split('|')]
    for w1, w2 in zip(cw, mw):
        w1 = [g for g in w1]
        wordno += 1
        ids = iter(w2)
        for g in w1:
            if g == '[X]':
                cid = {1: '1.17', 9: '9.10'}[r]
                rr, cc = map(int, cid.split('.'))
                out.append(dict(id=cid, row=rr, col=cc, box=box(rr, cc), code=None, crossed=True, word=wordno))
                continue
            cid = next(ids); rr, cc = map(int, cid.split('.'))
            TL, T, BL, B = parts(g)
            read = TR[T] + BR[B] + VOWEL[(TL, BL)]
            out.append(dict(id=cid, row=rr, col=cc, box=box(rr, cc), code=g, TL=TL, TR=T, BL=BL, BR=B,
                            read=read, word=wordno))
out.sort(key=lambda d: (d['row'], d['col']))
json.dump(out, open(os.path.join(HERE, '..', 'transcription.json'), 'w'), indent=0)
print(len(out), 'cells,', sum(1 for d in out if d.get('code')), 'glyphs,', wordno, 'words')
