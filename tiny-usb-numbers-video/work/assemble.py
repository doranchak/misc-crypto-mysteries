"""Merge per-frame OCR line lists into one document by content alignment + per-line voting."""
import json, sys, collections
sys.path.insert(0, 'work')
from ocr_lib import parse
frames = json.load(open(sys.argv[1])); out = sys.argv[2]
M = []            # list of Counters
off = None; used = 0; skipped = []
def mode(c): return c.most_common(1)[0][0]
for fr in frames:
    toks = []
    ok = True
    for it in fr['items']:
        if it['t'] == 'S': toks.append('SEP')
        else:
            if it['ms'] < 0.7: ok = False
            toks.append(it['d'])
    if not ok or len(toks) < 8:
        skipped.append(fr['i']); continue
    if off is None:
        M = [collections.Counter([t]) for t in toks]; off = 0; used += 1; continue
    best = None
    for o in range(max(0, off - 3), min(len(M), off + 15) + 1):
        match = mis = 0
        for j, t in enumerate(toks):
            if o + j >= len(M): break
            if t == mode(M[o + j]): match += 1
            else: mis += 1
        sc = match - 2 * mis
        if best is None or sc > best[0]: best = (sc, o, match, mis)
    sc, o, match, mis = best
    if match < 4 or mis > 2:
        skipped.append(fr['i']); continue
    for j, t in enumerate(toks):
        if o + j < len(M): M[o + j][t] += 1
        else: M.append(collections.Counter([t]))
    off = o; used += 1
lines = []
for c in M:
    t, n = c.most_common(1)[0]; tot = sum(c.values())
    lines.append(dict(text=t, votes=n, total=tot, alts=[(k, v) for k, v in c.most_common()[1:3]]))
json.dump(dict(lines=lines, used=used, skipped=skipped), open(out, 'w'), indent=0)
print('used frames', used, 'skipped', len(skipped), 'lines', len(lines), 'separators', sum(l['text'] == 'SEP' for l in lines))
print('lines with <90% agreement:', [(i, l['votes'], l['total']) for i, l in enumerate(lines) if l['votes'] < 0.9 * l['total']][:30])
