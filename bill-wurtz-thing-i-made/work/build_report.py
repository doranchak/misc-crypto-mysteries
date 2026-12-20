"""Build index.html from results/transcription.json, results/layout.json and
results/solve_wordpattern.json. Run from the report folder:
python3.11 work/build_images.py && python3.11 work/build_report.py"""
import json, html
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
T = json.load(open(ROOT / 'results/transcription.json'))
LAY = json.load(open(ROOT / 'results/layout.json'))
SOL = json.load(open(ROOT / 'results/solve_wordpattern.json'))
CL = T['classes']

KEY = {'L': 'L', 'plus': 'E', 'gam': 'T', 'del': 'S', 'three': 'I', 'zero': 'N', 'F': 'V',
       'odot': 'A', 'two': 'H', 'four': 'G', 'N': 'O', 'pi': 'R', 'phi': 'D'}
HOW = {  # how the glyph is drawn on the sheet
    'L': 'an L; in the bubble with an extra stroke under it, at the right edge a plain L (turned)',
    'plus': 'plus sign (given on the sheet: “+ = E”)',
    'gam': 'Γ, like a T with no left arm (a few have a stub of one)',
    'del': '∂, a round backwards-6',
    'three': 'digit 3',
    'zero': 'ring / digit 0',
    'F': 'capital F',
    'odot': 'circle with a dot in it',
    'two': 'digit 2',
    'four': 'digit 4 in the bubble; elsewhere an A with a long crossbar',
    'N': 'capital N',
    'pi': 'Π, a table shape',
    'phi': 'circle with a wavy vertical stroke (Φ)',
}
DISP = {k: v[0] for k, v in CL.items()}
DISP.update({'dash': '-', 'latin_a': 'a', 'blackout': '■■■'})

# writer's own visual spacing for the spoiler-free transcription
VISUAL = {
    'B1': 'L+Γ∂ 30F+0Γ', 'B2': '⊙Γ23 04 30F+', 'B3': '0ΓNΠ', 'L1': '- ∂⊙3Φ', 'L2': 'Γ2+ Γ2304',
    'L3': '30F+0ΓNΠ', 'R1': 'a Γ2304', 'R2': '30F+0ΓNΠ', 'U1': 'Γ2304 30F+0ΓNΠ',
    'U2': '■■■ 30F+0ΓNΠ', 'E1': 'L+Γ∂',
}
PLAIN_EXTRA = {'dash': '–', 'latin_a': 'a', 'blackout': '[blacked out]'}

def plain_line(L):
    ws = []
    for w in L['words']:
        ws.append(''.join(KEY.get(g['cls'], PLAIN_EXTRA.get(g['cls'], '?')) for g in w))
    return ' '.join(ws)

# sanity: every glyph string in VISUAL matches the transcription
for L in T['lines']:
    s = ''.join(DISP[g['cls']] for w in L['words'] for g in w)
    assert s == VISUAL[L['id']].replace(' ', ''), (L['id'], s)

PLAIN = {L['id']: plain_line(L) for L in T['lines']}
PLAIN['B2'] = 'A THING INVE–'
PLAIN['B3'] = 'NTOR'
PLAIN['L1'] = '– SAID'
PLAIN['R1'] = '(Created by) a THING'
for k in PLAIN: print(k, PLAIN[k])

cnt = Counter(g['cls'] for L in T['lines'] for w in L['words'] for g in w if g['cls'] in KEY)
NG = sum(cnt.values())
INV = {v: k for k, v in KEY.items()}

def gimg(cls, h=40, extra=''):
    g = LAY['glyphs'][cls]
    w = round(g['w'] * h / g['h'])
    base = cls.replace('_2', '')
    return f'<img src="img/g_{cls}.png" width="{w}" height="{h}" alt="glyph {html.escape(DISP[base])}"{extra}>'

# --- spoiler-free transcription rows
trows = []
for L in T['lines']:
    li = LAY['lines'][L['id']]
    trows.append(f'''<tr><td class="lid">{L['id']}</td><td>{html.escape(L['where'])}</td>
<td><img class="lineimg" src="img/line_{L['id']}.jpg" width="{li['w']}" height="{li['h']}" alt="photo of line {L['id']}"></td>
<td class="gl">{html.escape(VISUAL[L['id']])}</td></tr>''')

# --- glyph inventory (no letters)
inv_rows = []
for cls in sorted(cnt, key=lambda c: -cnt[c]):
    inv_rows.append(f'<tr><td class="gimg">{gimg(cls)}</td><td class="gn">{html.escape(DISP[cls])}</td>'
                    f'<td>{html.escape(HOW[cls])}</td><td class="n">{cnt[cls]}</td></tr>')

# --- decoded line table (spoiler)
drows = []
for L in T['lines']:
    li = LAY['lines'][L['id']]
    drows.append(f'''<tr><td class="lid">{L['id']}</td>
<td><img class="lineimg" src="img/line_{L['id']}.jpg" width="{li['w']}" height="{li['h']}" alt="photo of line {L['id']}"></td>
<td class="gl">{html.escape(VISUAL[L['id']])}</td><td class="pt">{html.escape(PLAIN[L['id']])}</td></tr>''')

# --- key tables (spoiler)
krows = []
for cls in sorted(KEY, key=lambda c: KEY[c]):
    extra = ''
    if cls + '_2' in LAY['glyphs']:
        extra = ' ' + gimg(cls + '_2')
    krows.append(f'<tr><td class="gimg">{gimg(cls)}{extra}</td><td class="gn">{html.escape(DISP[cls])}</td>'
                 f'<td class="L">{KEY[cls]}</td><td>{html.escape(HOW[cls])}</td><td class="n">{cnt[cls]}</td></tr>')
lrows = []
for ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
    if ch in INV:
        c = INV[ch]
        lrows.append(f'<tr><td class="L">{ch}</td><td class="gimg">{gimg(c, 30)}</td><td class="gn">{html.escape(DISP[c])}</td><td class="n">{cnt[c]}</td></tr>')
    else:
        lrows.append(f'<tr class="unk"><td class="L">{ch}</td><td colspan="2" class="muted small">not on the sheet</td><td class="n">0</td></tr>')

top = SOL['top'][0]
ncand = SOL['n_candidates']
nc = {len(k.split()): v for k, v in ncand.items()}

DATA = {
    'key': KEY, 'disp': {k: DISP[k] for k in KEY}, 'boxes': LAY['boxes'],
    'glyphs': {k: LAY['glyphs'][k] for k in KEY}, 'count': cnt,
    'extra': {'dash': '–', 'latin_a': 'a (plain writing)', 'blackout': 'blacked-out box'},
}

page = open(ROOT / 'work/template.html', encoding='utf-8').read()
rep = {
    '%%TRANS_ROWS%%': '\n'.join(trows), '%%INV_ROWS%%': '\n'.join(inv_rows),
    '%%DEC_ROWS%%': '\n'.join(drows), '%%KEY_ROWS%%': '\n'.join(krows), '%%LET_ROWS%%': '\n'.join(lrows),
    '%%NG%%': str(NG), '%%NTYPES%%': str(len(cnt)), '%%NSOL%%': str(SOL['n_solutions']),
    '%%NC8%%': str(nc[8]), '%%NC5%%': str(nc[5]), '%%NC4%%': str(nc[4]), '%%NC3%%': str(nc[3]),
    '%%DATA%%': json.dumps(DATA, ensure_ascii=False),
    '%%SHEET_W%%': str(LAY['sheet']['w']), '%%SHEET_H%%': str(LAY['sheet']['h']),
}
for k, v in rep.items():
    assert k in page, k
    page = page.replace(k, v)
assert '%%' not in page
(ROOT / 'index.html').write_text(page, encoding='utf-8')
print('index.html written,', len(page), 'bytes;', NG, 'cipher glyphs,', len(cnt), 'types')
