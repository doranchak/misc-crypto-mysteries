# Group LASSO atoms into glyph cells and dots; print per-line sequences.
import sys, json
res = json.load(open(sys.argv[1])); thr = float(sys.argv[2]) if len(sys.argv) > 2 else 0.45
s = 5.4
NORM = {'T':0.5,'B':0.45,'M':0.45,'V':0.55,'D':1.0,'U':1.0,'Pb+':0.75,'Pb':0.75,'Pt':0.95,'Pt-':0.6,'Pm':0.95}
DOTN = {'Pt-': 't', 'Pt': 't', 'Pm': 'm', 'Pb': 'b', 'Pb+': 'b'}
out = {}
for li, atoms in res.items():
    A = [dict(a, n=a['c']/NORM.get(a['t'], 1)) for a in atoms]
    A = [a for a in A if a['n'] >= thr]
    anchors = sorted([a for a in A if a['t'] in 'TMBDU'], key=lambda a: a['x'])
    cells = []
    for a in anchors:
        if cells and abs(a['x'] - cells[-1]['x']) <= 1.1:
            cells[-1]['el'].append(a); cells[-1]['x'] = sum(e['x'] for e in cells[-1]['el'] if e['t'] in 'TMBDU')/len([e for e in cells[-1]['el'] if e['t'] in 'TMBDU'])
        else:
            cells.append({'x': a['x'], 'el': [a]})
    dots = []
    for v in [a for a in A if a['t'] == 'V']:
        best = None
        for c in cells:
            for role, off in (('L', 0), ('R', s), ('C', s/2)):
                d = abs(v['x'] - (c['x'] + off))
                if best is None or d < best[0]: best = (d, c, role)
        if best and best[0] <= 1.0:
            best[1]['el'].append(dict(v, t=best[2]))
        else:   # lone vertical -> own cell
            cells.append({'x': v['x'], 'el': [dict(v, t='L')]})
    cells.sort(key=lambda c: c['x'])
    items = []
    for c in cells:
        names = sorted(set(e['t'] for e in c['el']), key='TLRMCBDU'.index)
        items.append({'kind': 'g', 'x': round(c['x'], 2), 'x1': round(c['x']+s, 2), 'el': ''.join(names),
                      'strength': {e['t']: round(e['n'], 2) for e in c['el']}})
    for d in [a for a in A if a['t'].startswith('P')]:
        items.append({'kind': 'd', 'x': round(d['x'], 2), 'x1': round(d['x'], 2), 'el': DOTN[d['t']], 'strength': round(d['n'], 2)})
    items.sort(key=lambda it: it['x'])
    out[li] = items
    line = []
    prev = None
    for it in items:
        gap = '' if prev is None else ('  |  ' if it['x'] - prev > 3.2 else ' ')
        line.append(gap + (f"[{it['el']}]@{it['x']:.1f}" if it['kind'] == 'g' else f"({it['el']})@{it['x']:.1f}"))
        prev = max(prev or 0, it['x1'])
    print(f'L{li}:', ''.join(line))
json.dump(out, open(sys.argv[3], 'w'), indent=0)
