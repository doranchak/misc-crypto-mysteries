# Builds ../index.html from results/*.json and the template below.
import json, os, html
D = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(D, '..', 'results')
sol = json.load(open(os.path.join(R, 'part1_solution.json')))
dec = json.load(open(os.path.join(R, 'decoy_test.json')))
tpl = open(os.path.join(D, 'report_template.html'), encoding='utf-8').read()

A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
key = sol['key']
used = {}  # (keyletter, cipherletter) -> positions
for r in sol['rows']:
    used.setdefault((r['k'], r['c']), []).append(r['i'])

# full key table: rows = the 8 key letters, columns = cipher letters, cell = plain letter
t = ['<table class="tab"><tr><th>key \\ cipher</th>' + ''.join('<th>%s</th>' % a for a in A) + '</tr>']
seen = set()
for k in key:
    if k in seen:
        continue
    seen.add(k)
    cells = []
    for c in A:
        p = A[(A.index(c) - A.index(k)) % 26]
        pos = used.get((k, c))
        if pos:
            cells.append('<td class="x" title="cipher %s with key %s = %s; used at position %s">%s</td>' % (c, k, p, ', '.join(map(str, pos)), p))
        else:
            cells.append('<td>%s</td>' % p)
    t.append('<tr><th>%s <span class="small">(+%d)</span></th>%s</tr>' % (k, A.index(k), ''.join(cells)))
t.append('</table>')
keytable = '\n'.join(t)

# inverse table: rows = key letters, columns = plain letters, cell = cipher letter
t = ['<table class="tab"><tr><th>key \\ plain</th>' + ''.join('<th>%s</th>' % a for a in A) + '</tr>']
seen = set()
usedp = {}
for r in sol['rows']:
    usedp.setdefault((r['k'], r['p']), []).append(r['i'])
for k in key:
    if k in seen:
        continue
    seen.add(k)
    cells = []
    for p in A:
        c = A[(A.index(p) + A.index(k)) % 26]
        if (k, p) in usedp:
            cells.append('<td class="x">%s</td>' % c)
        else:
            cells.append('<td>%s</td>' % c)
    t.append('<tr><th>%s</th>%s</tr>' % (k, ''.join(cells)))
t.append('</table>')
invtable = '\n'.join(t)

# per-position table
rows = ['<table class="pos"><tr><th>#</th><th>word in list 1</th><th>initial (cipher)</th><th>key</th><th>plain</th></tr>']
for r in sol['rows']:
    rows.append('<tr><td class="num">%d</td><td>%s</td><td class="mono"><b>%s</b></td><td class="mono k">%s</td><td class="mono p">%s</td></tr>'
                % (r['i'], html.escape(r['word']), r['c'], r['k'], r['p']))
rows.append('</table>')
postable = '\n'.join(rows)

# decoy stats table
drows = []
for name, label in (('part1', 'List 1'), ('part2', 'List 2'), ('part3', 'List 3')):
    d = dec[name]
    drows.append('<tr><td>%s</td><td class="num">%d</td><td class="num">%d</td><td class="num">%.4f</td><td class="num">%s</td><td class="num">%+.1f</td><td class="num">%s</td><td class="num">%s</td></tr>' % (
        label, d['n'], d['distinct'], d['ic'], ('%.4f' % d['p_ic_if_uniform']) if d['p_ic_if_uniform'] >= 1e-4 else '&lt; 0.0001',
        d['llr'], ('%.3f' % d['p_if_uniform']) if d['p_if_uniform'] >= 1e-4 else '&lt; 0.0001',
        ('%.3f' % d['p_if_words']) if d['p_if_words'] >= 1e-4 else '&lt; 0.0001'))
decoytable = '\n'.join(drows)

data = dict(rows=sol['rows'], key=key, initials=sol['initials'], words=sol['words'])
out = (tpl.replace('@@KEYTABLE@@', keytable)
          .replace('@@INVTABLE@@', invtable)
          .replace('@@POSTABLE@@', postable)
          .replace('@@DECOYTABLE@@', decoytable)
          .replace('@@DATA@@', json.dumps(data)))
open(os.path.join(D, '..', 'index.html'), 'w', encoding='utf-8').write(out)
print('wrote index.html', len(out))
