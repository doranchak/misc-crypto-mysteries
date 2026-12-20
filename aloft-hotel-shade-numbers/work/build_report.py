"""Build index.html for the Aloft shade-numbers report from the results/ files.
Run from the report folder:  python3 -I work/build_report.py"""
import json, os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda *p: os.path.join(HERE, *p)

cycle = open(R('results', 'cycle_454.txt')).read().strip()
ana = json.load(open(R('results', 'analysis.json')))


def rows_of(fn):
    out = []
    for r in json.load(open(fn)):
        out.append(dict(s=r['start'], n=r['n'], a=r['a'], b=r['b'], x0=r['x0'], x1=r['x1'],
                        sh=r.get('shift_to_next')))
    return out


rows1 = rows_of(R('results', 'transcription_op_photo.json'))
rows2 = rows_of(R('results', 'transcription_photo2.json'))
# best integer estimates of the three irregular steps in photo 1 (see work/line_shifts.py output)
for i, v in ((11, 356), (12, 228), (23, 23)):
    rows1[i]['sh'] = v
for rows, w in ((rows1, 329), (rows2, 251)):
    for r in rows:
        if r['sh'] is not None and abs(r['sh'] - w) <= 3:
            r['sh'] = w

DATA = dict(cycle=cycle, rows1=rows1, rows2=rows2, ana=ana)

tpl = open(R('work', 'template.html')).read()
groups = '\n'.join(f'{r:3d}  ' + ' '.join(cycle[k:k + 10] for k in range(r, min(len(cycle), r + 50), 10))
                   for r in range(0, len(cycle), 50))
html = tpl.replace('__DATA__', json.dumps(DATA, separators=(',', ':'))).replace('__CYCLE__', groups)
open(R('index.html'), 'w').write(html)
print('wrote index.html', len(html))
