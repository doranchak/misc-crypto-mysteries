"""Per-cell data for the report's visualizer -> cells.json (no lyrics: only agree/disagree flags).
  python3 make_cells.py <song_raw.txt>"""
import re, sys, json
import ct, key13, reconstruct_check as rc, verify_song as vs

words = [vs.fold_text('Einheitslied')] + [vs.fold_text(w) for w in rc.reconstructed(rc.W)]
text, ends = '', set()
for w in words:
    text += w; ends.add(len(text) - 1)

squares, cur = [], []
for lab, w in ct.words():
    dotted = w.count('.') >= 2
    toks = []
    for ch in w:
        if ch.isalpha():
            toks.append({'ch': ch, 't': 0, 'd': dotted, 'u': 0, 'line': lab})
        elif ch == "'" and toks: toks[-1]['t'] += 1
        elif ch == '"' and toks: toks[-1]['t'] += 2
        elif ch == '_' and toks: toks[-1]['u'] = 1
        elif ch == '=' and toks: toks[-1]['u'] = 2
        elif ch == '°' and toks: toks[-1]['loop'] = 1
    cur += toks
    if re.search(r'[_=]\.?$', w):
        squares.append(cur); cur = []
tail = cur
order = key13.order(True)
rank = {c: i for i, c in enumerate(order)}
out = []
for k, sq in enumerate(squares[:6]):
    gaps = rc.GAPS.get(k + 1, set())
    cells, it = [], iter(sq)
    for r in range(13):
        for c in range(13):
            if (r, c) in gaps:
                cells.append({'gap': 1}); continue
            s = dict(next(it))
            i = 169 * k + rank[(r, c)]
            if k == 5 and rank[(r, c)] >= 124: i -= 1
            if k == 5 and rank[(r, c)] == 124:
                s['agree'] = None
            else:
                s['agree'] = vs.fold_text(s['ch']) == text[i]
            s['wordEnd'] = i in ends
            cells.append(s)
    out.append(cells)
json.dump({'squares': out, 'tail': [t['ch'] for t in tail]}, open('cells.json', 'w'), ensure_ascii=False)
print([sum(1 for c in sq if c.get('agree')) for sq in out], [sum(1 for c in sq if c.get('gap')) for sq in out])
