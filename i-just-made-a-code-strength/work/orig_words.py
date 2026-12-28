"""Turn the original-image items into word token lists.
Glyph token: stroke name (+ '_1'/'_2' for one or two underline dashes).
Mark-column token: '[' + slots + ']' with slots t (top), m (middle), l (low, period height), b (bottom);
each slot marked 'o' ring, '*' dot, '|' tick, '.' empty.  e.g. [o**] = ring top, dot middle, dot bottom."""
import sys, json
D = json.load(open(sys.argv[1])); S = D['S']
def slot(v):
    return min({'t': -0.07, 'm': 0.5, 'l': 0.84, 'b': 1.07}.items(), key=lambda kv: abs(kv[1] - v))[0]
def coltoken(marks):
    sl = {'t': '.', 'm': '.', 'l': '.', 'b': '.'}
    for d in marks:
        sl[slot(d['v'])] = {'ring': 'o', 'dot': '*', 'vtick': '|'}[d['kind']]
    s = sl['t'] + sl['m'] + (sl['l'] if sl['l'] != '.' else '') + sl['b']
    return '[' + (sl['t'] + sl['m'] + sl['l'] + sl['b']) + ']'
LINES = []
for li in sorted(D['lines'], key=int):
    items = D['lines'][li]
    seq = []
    for d in items:
        if d['kind'] == 'hdash': continue
        if d['kind'] == 'glyph':
            seq.append({'k': 'G', 'x0': d['x'], 'x1': d['x'] + S, 'name': d['name'], 'dash': 0}); continue
        if seq and seq[-1]['k'] == 'M' and abs(seq[-1]['x0'] - d['x']) < 8:
            seq[-1]['marks'].append(d); continue
        seq.append({'k': 'M', 'x0': d['x'], 'x1': d['x'], 'marks': [d]})
    for d in items:
        if d['kind'] == 'hdash':
            g = [s for s in seq if s['k'] == 'G' and s['x0'] - 5 <= d['x'] <= s['x1'] + 5]
            g[0]['dash'] += 1
    words = []; cur = []; prev = None
    for s in seq:
        if prev is not None and s['x0'] - prev > 45: words.append(cur); cur = []
        cur.append(s); prev = s['x1']
    words.append(cur)
    toks = []
    for w in words:
        toks.append([(s['name'] + ('_' + str(s['dash']) if s['dash'] else '')) if s['k'] == 'G' else coltoken(s['marks']) for s in w])
    LINES.append(toks)
json.dump(LINES, open(sys.argv[2], 'w'), indent=1)
for i, L in enumerate(LINES, 1):
    print(f'L{i}: ' + ' | '.join(' '.join(w) for w in L))
