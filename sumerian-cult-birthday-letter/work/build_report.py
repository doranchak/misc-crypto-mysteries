"""Build ../index.html from transcription_final.txt + data.py."""
import os, sys, json, html, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from data import GEOM, LITERAL, LINE_NOTES, READING_RU, READING_EN, KEY

W, H = 2478, 3501
CODE2LET = {c: l for l, c, _ in KEY}
CODE2LET['u'] = 'б/п'
LET2IMG = {l: ('unknown.png' if l == '?' else 'u%04x.png' % ord(l)) for l, _, _ in KEY}
CODE2IMG = {c: LET2IMG[l] for l, c, _ in KEY}

lines = []
for line in open(os.path.join(HERE, 'transcription_final.txt'), encoding='utf-8'):
    if line.startswith('#') or not line.strip():
        continue
    lab, *ws = line.split()
    lines.append((lab, ws))

counts = collections.Counter(c for _, ws in lines for w in ws for c in w if c in CODE2LET)
total = sum(counts.values())
nflag = sum(w.count('!') for _, ws in lines for w in ws)

def e(s):
    return html.escape(s, quote=True)

# key table rows
key_rows = []
for l, c, note in KEY:
    n = counts.get(c, 0)
    if l == 'п':
        ncell = '<td class="num">(in б)</td>'
    elif l == 'б':
        ncell = f'<td class="num">{n} (б+п)</td>'
    else:
        ncell = f'<td class="num">{n}</td>'
    key_rows.append(
        f'<tr><td class="let">{e(l)}</td><td><img class="kg" src="images/key/{LET2IMG[l]}" alt="glyph for {e(l)}"></td>'
        f'<td><img class="kf" src="images/font/{LET2IMG[l]}" alt=""></td><td class="code">{e(c)}</td>{ncell}<td>{e(note)}</td></tr>')

# line table rows
line_rows = []
for lab, ws in lines:
    codes = ' '.join(ws)
    line_rows.append(
        f'<tr id="row-{lab}"><td class="lab">{lab}</td><td class="codes">{e(codes)}</td>'
        f'<td class="ru">{e(LITERAL[lab])}</td><td class="note">{e(LINE_NOTES.get(lab, ""))}</td></tr>')

# overlay bands
bands = []
for lab, _ in lines:
    x0, x1, yc = GEOM[lab]
    hh = 58 if lab != 'L17b' else 66
    bands.append(
        f'<div class="band" data-lab="{lab}" style="left:{x0 / W * 100:.3f}%;width:{(x1 - x0) / W * 100:.3f}%;'
        f'top:{(yc - hh) / H * 100:.3f}%;height:{2 * hh / H * 100:.3f}%"></div>')

jsdata = {
    'lines': {lab: {'codes': ws, 'lit': LITERAL[lab], 'note': LINE_NOTES.get(lab, '')} for lab, ws in lines},
    'code2let': CODE2LET,
    'code2img': CODE2IMG,
    'let2img': {l: LET2IMG[l] for l, _, _ in KEY if l not in ('?',)},
}

ru_html = ''.join(f'<p>{e(p)}</p>' for p in READING_RU)
en_html = ''.join(f'<p>{e(p)}</p>' for p in READING_EN)

TEMPLATE = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
out = (TEMPLATE
       .replace('%%RU%%', ru_html)
       .replace('%%EN%%', en_html)
       .replace('%%KEYROWS%%', '\n'.join(key_rows))
       .replace('%%LINEROWS%%', '\n'.join(line_rows))
       .replace('%%BANDS%%', '\n'.join(bands))
       .replace('%%TOTAL%%', str(total))
       .replace('%%NWORDS%%', str(sum(len(ws) for _, ws in lines)))
       .replace('%%NFLAG%%', str(nflag))
       .replace('%%JSDATA%%', json.dumps(jsdata, ensure_ascii=False)))
open(os.path.join(HERE, '..', 'index.html'), 'w', encoding='utf-8').write(out)
print('glyphs', total, 'flagged', nflag)
