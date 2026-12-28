"""Group original items into mark columns and words; print spacing statistics."""
import sys, json, collections
D = json.load(open(sys.argv[1])); S = D['S']
rows = []
for li, items in D['lines'].items():
    # mark columns: marks with |dx| < 8 merge; dashes are attached to glyph above
    seq = []
    for d in items:
        if d['kind'] == 'glyph': seq.append(['G', d['x'], d['x'] + S, d['name'], []]); continue
        if d['kind'] == 'hdash':
            continue
        if seq and seq[-1][0] == 'M' and abs(seq[-1][1] - d['x']) < 8:
            seq[-1][3].append(d); continue
        seq.append(['M', d['x'], d['x'], [d], None])
    for d in items:
        if d['kind'] == 'hdash':
            g = min((s for s in seq if s[0] == 'G'), key=lambda s: abs((s[1] + s[2]) / 2 - d['x']) if s[1] - 5 <= d['x'] <= s[2] + 5 else 1e9)
            g[4].append(d)
    prev_end = None
    for s in seq:
        gap = None if prev_end is None else s[1] - prev_end
        rows.append((li, s[0], round(s[1], 1), gap))
        prev_end = s[2]
    D['lines'][li] = seq
gaps = collections.Counter()
for li, k, x, g in rows:
    if g is not None: gaps[(k, round(g / 2) * 2)] += 1
print(sorted(gaps.items()))
json.dump(D, open(sys.argv[2], 'w'), indent=0)
