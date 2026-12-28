"""Compare the thumbnail transcription (results/transcription_v1.txt + fit_v1.json) with the original-image
items (results/orig_items.json).  Glyphs matched by line and x (thumb x * 1920/140); marks matched per
column and slot."""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
R = lambda p: os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), p)
K = 1920 / 140
fit = json.load(open(R('results/fit_v1.json'))); O = json.load(open(R('results/orig_items.json')))
canon = lambda n: ''.join(sorted(n))
out = {'glyphs': [], 'marks': []}
for li in range(1, 8):
    names = [t.split('@')[0] for t in open(R('results/transcription_v1.txt')).read().split(f'L{li}:')[1].split('\n')[0].split() if '@' in t]
    xs = fit[str(li)]['xs']
    th_g = [(n, x * K) for n, x in zip(names, xs) if not n.startswith('.')]
    th_d = [(n, x * K) for n, x in zip(names, xs) if n.startswith('.')]
    og = [d for d in O['lines'][str(li)] if d['kind'] == 'glyph']
    om = [d for d in O['lines'][str(li)] if d['kind'] in ('dot', 'ring', 'vtick')]
    # per-line x offset from nearest-glyph matches (the thumbnail fit can drift by a pixel or two)
    import statistics
    off = statistics.median(min((th[1] - d['x'] for th in th_g), key=abs) for d in og)
    th_g = [(n, x - off) for n, x in th_g]; th_d = [(n, x - off) for n, x in th_d]
    out.setdefault('offsets', {})[li] = round(off, 1)
    used = set()
    for d in og:
        j = min(range(len(th_g)), key=lambda j: abs(th_g[j][1] - d['x']))
        dx = th_g[j][1] - d['x']; used.add(j)
        out['glyphs'].append({'line': li, 'x': d['x'], 'orig': d['name'], 'thumb': th_g[j][0] if abs(dx) < 40 else None,
                              'ok': abs(dx) < 40 and canon(th_g[j][0]) == canon(d['name'])})
    # marks: thumbnail slot t/m/b/p vs original slot by v
    def oslot(v): return min({'t': -0.07, 'm': 0.5, 'p': 0.84, 'b': 1.07}.items(), key=lambda kv: abs(kv[1] - v))[0]
    th_marks = []
    for n, x in th_d:
        for c in n[1:]: th_marks.append((c, x))
    matched = set()
    for d in om:
        s = oslot(d['v']); cand = [i for i, (c, x) in enumerate(th_marks) if c == s and abs(x - d['x']) < 25 and i not in matched]
        if cand: matched.add(cand[0])
        out['marks'].append({'line': li, 'x': d['x'], 'kind': d['kind'], 'slot': s, 'found': bool(cand)})
    for i, (c, x) in enumerate(th_marks):
        if i not in matched: out['marks'].append({'line': li, 'x': x, 'kind': 'false', 'slot': c, 'found': False})
g = out['glyphs']; m = out['marks']
print('glyphs', len(g), 'exact', sum(x['ok'] for x in g))
for x in g:
    if not x['ok']: print('  L%d x=%.0f orig %s thumb %s' % (x['line'], x['x'], x['orig'], x['thumb']))
import collections
c = collections.Counter((x['kind'], x['found']) for x in m)
print('marks', c)
json.dump(out, open(R('results/thumb_vs_orig.json'), 'w'), indent=1)
