"""Compare u/YefimShifrin's alphabetic transcript (comment t1_ms2jvut) with this report's transcription."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import transcription as T
d = json.load(open(sys.argv[1]))
body = [c for c in d['comments'] if c['id'] == 't1_ms2jvut'][0]['body']
ylines = [l.strip() for l in body.split('\n') if l.strip() and not l.startswith('Alphabetic') and not l.startswith('Is it')]
m = {}; bad = 0
for yl, ml in zip(ylines, T.LINES):
    for yw, mw in zip(yl.split(), ml.split()):
        assert len(yw) == len(mw), (yw, mw)
        for a, b in zip(yw, mw.replace('L', 'c')):
            if m.setdefault(a, b) != b: bad += 1; print('conflict', a, m[a], b)
inv = {}
for a, b in m.items(): inv.setdefault(b, []).append(a)
print(len(ylines), 'lines;', len(m), 'YefimShifrin symbols ->', len(inv), 'of my sign ids; conflicts:', bad, '; one-to-one:', all(len(v) == 1 for v in inv.values()))
json.dump(m, open('results/yefimshifrin_map.json', 'w'), indent=1)
print(' '.join(f'{a}={T.pretty(b)}' for a, b in sorted(m.items())))
