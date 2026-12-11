"""Content-merge the r/Weird per-frame lines; low-confidence lines are wildcards."""
import json, sys, collections
F = json.load(open(sys.argv[1])); out = sys.argv[2]
M = []; off = None; used = 0; skipped = []; offs = []
def mode(c): return c.most_common(1)[0][0] if c else None
for fr in F:
    toks = [it['d'] if it['ms'] >= 0.8 else None for it in fr['items']]
    if sum(t is not None for t in toks) < 10: skipped.append(fr['i']); continue
    if off is None:
        M = [collections.Counter([t] if t else []) for t in toks]; off = 0; used += 1; offs.append((fr['i'], 0)); continue
    best = None
    for o in range(max(0, off - 12), min(len(M), off + 20) + 1):
        match = mis = 0
        for j, t in enumerate(toks):
            if o + j >= len(M) or t is None: continue
            m = mode(M[o + j])
            if m is None: continue
            if t == m: match += 1
            else: mis += 1
        sc = match - 3 * mis
        if best is None or sc > best[0]: best = (sc, o, match, mis)
    sc, o, match, mis = best
    if match < 8 or mis > 3: skipped.append(fr['i']); continue
    for j, t in enumerate(toks):
        while o + j >= len(M): M.append(collections.Counter())
        if t: M[o + j][t] += 1
    off = o; used += 1; offs.append((fr['i'], o))
lines = []
for c in M:
    if not c: lines.append(dict(text=None, votes=0, total=0)); continue
    VALID = {'1', '13', '17', '20', '22', '24', '26'}
    cand = [(t, n) for t, n in c.most_common() if set(t.split()) <= VALID] or c.most_common(1)
    t, n = cand[0]; lines.append(dict(text=t, votes=n, total=sum(c.values()), alts=c.most_common(3)))
json.dump(dict(lines=lines, used=used, skipped=skipped, offs=offs), open(out, 'w'))
print('used', used, 'skipped', len(skipped), 'lines', len(lines), 'empty', sum(l['text'] is None for l in lines))
weak = [(i, l['votes'], l['total']) for i, l in enumerate(lines) if l['text'] and l['votes'] < 0.8 * l['total']]
print('weak lines', len(weak), weak[:15])
# offset monotonic?
back = [(a, b) for (a, b), (c, d) in zip(offs, offs[1:]) if d < b]
print('backward steps', len(back), back[:10])
