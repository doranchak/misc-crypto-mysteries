"""Is the recovered pair table a regular 6x6 (or 5x5-like) square under some glyph order?
Tests every glyph order for rows and columns independently (720 x 720), several fill orders
(row-major, column-major, boustrophedon, diagonal, spiral), alphabets (A-Z, A-Z without J,
A-Z then 0-9, 0-9 then A-Z) and start offsets.  Prints the number of consistent layouts.
"""
import itertools
KNOWN = {'AB': 'W', 'BC': 'H', 'DE': 'E', 'AE': 'R', 'AC': 'D', 'CF': 'I', 'AA': 'S', 'DD': 'A', 'CB': 'P'}
G = 'ABCDEF'

def fills():
    n = 6
    cells = [(r, c) for r in range(n) for c in range(n)]
    yield 'row-major', cells
    yield 'col-major', [(r, c) for c in range(n) for r in range(n)]
    yield 'boustro-rows', [(r, c if r % 2 == 0 else n - 1 - c) for r in range(n) for c in range(n)]
    yield 'boustro-cols', [(r if c % 2 == 0 else n - 1 - r, c) for c in range(n) for r in range(n)]
    yield 'diagonal', sorted(cells, key=lambda x: (x[0] + x[1], x[0]))
    yield 'diagonal2', sorted(cells, key=lambda x: (x[0] + x[1], x[1]))
    sp, seen = [], set(); r, c, dr, dc = 0, 0, 0, 1
    for _ in range(36):
        sp.append((r, c)); seen.add((r, c))
        nr, nc = r + dr, c + dc
        if not (0 <= nr < n and 0 <= nc < n) or (nr, nc) in seen:
            dr, dc = dc, -dr; nr, nc = r + dr, c + dc
        r, c = nr, nc
    yield 'spiral', sp

ALPHS = {'A-Z': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'A-Z no J': 'ABCDEFGHIKLMNOPQRSTUVWXYZ',
         'A-Z0-9': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', '0-9A-Z': '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'}
hits = 0; tested = 0
for wt in ('W', 'T'):
    known = dict(KNOWN); known['AB'] = wt
    for fname, order in fills():
        for aname, alph in ALPHS.items():
            for off in range(0, 36 - len(alph) + 1 if len(alph) < 36 else 1):
                pos = {}
                for i, ch in enumerate(alph):
                    pos[ch] = order[i + off]
                # required: rowidx(first glyph) = pos[letter][0], colidx(second glyph) = pos[letter][1]
                rowreq, colreq, ok = {}, {}, True
                for tok, L in known.items():
                    r, c = pos[L]
                    for d, g, v in ((rowreq, tok[0], r), (colreq, tok[1], c)):
                        if d.get(g, v) != v: ok = False
                        d[g] = v
                tested += 1
                # glyph -> index must be injective for rows and for columns
                if ok and len(set(rowreq.values())) == len(rowreq) and len(set(colreq.values())) == len(colreq):
                    hits += 1
                    print('FIT', wt, fname, aname, off, rowreq, colreq)
print('layouts tested:', tested, 'consistent:', hits)
