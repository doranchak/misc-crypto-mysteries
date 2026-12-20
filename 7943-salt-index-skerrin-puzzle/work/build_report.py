# Fills work/report_template.html with the packet texts, the PNG record, the alternative-reading table
# and the shared JS core, and writes index.html.  Run from anywhere: python3 -I build_report.py <report dir>
import sys, json, html, struct
R = sys.argv[1]
t = open(R + '/work/report_template.html', encoding='utf-8').read()
esc = lambda s: html.escape(s, quote=False)
for name in ['Register.txt', 'Convention.txt', 'B-Rain.txt', 'C-Spindles.txt', 'Credits.txt']:
    t = t.replace('{{FILE:%s}}' % name, esc(open(R + '/src/downloads/' + name, encoding='utf-8').read().rstrip('\n')))
post = json.load(open(R + '/src/post.json'))['data'][0]['selftext']
t = t.replace('{{POST}}', esc(post))
f = open(R + '/src/downloads/soundings.png', 'rb').read(); p = 8; transit = None
while p < len(f):
    n, = struct.unpack('>I', f[p:p+4]); typ = f[p+4:p+8]; d = f[p+8:p+8+n]
    if typ == b'tEXt' and d.startswith(b'Transit\0'): transit = d.split(b'\0', 1)[1].decode('latin1')
    p += 12 + n
t = t.replace('{{TRANSIT}}', esc(transit))
a = json.load(open(R + '/results/impression_a.json'))['alternatives']
bc = json.load(open(R + '/results/surveys_bc.json'))
rows = []
for entry, alts, margin in [('A', a, 'E2A9AC'), ('B', bc['B_alts'], '0F2D0E'), ('C', bc['C_alts'], 'E7B50A')]:
    for k, v in alts.items():
        hit = v.startswith(margin)
        rows.append('<tr%s><td>%s</td><td>%s</td><td class="m">%s</td><td>%s</td></tr>' % (
            ' class="hit"' if hit else '', entry, esc(k), v, '<span class="ok">yes</span>' if hit else 'no'))
t = t.replace('{{ALTS}}', '\n'.join(rows))
t = t.replace('{{CORE}}', open(R + '/work/report_core.js', encoding='utf-8').read())
assert '{{' not in t, t[t.index('{{'):t.index('{{')+40]
open(R + '/index.html', 'w', encoding='utf-8').write(t)
print('index.html', len(t))
