"""Fill template.html with the transcription, frame tables and photo geometry -> index.html.

Usage (from the report folder): python3 work/build_report.py
Needs results/trace_report.json (from work/trace.py).
"""
import html, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
rows = [l.strip() for l in open(os.path.join(ROOT, 'transcription.txt'))
        if l.strip() and not l.startswith('#')]
trace = json.load(open(os.path.join(ROOT, 'results', 'trace_report.json')))
geom = [{'a': t['anchors_cell_x'], 'h': t['high_line_fit'], 'l': t['low_line_fit']} for t in trace]


def byte(cells, u):
    return sum((1 - int(u if c == '?' else c)) << k for k, c in enumerate(cells))


def show(ch):
    return '<span class="sp">␣</span>' if ch == ' ' else html.escape(ch)


# ---- coloured transcription ----
tr = []
for r, row in enumerate(rows):
    parts = [f'<span class="rn">{r + 1}</span> <span class="ci">{row[:3]}</span> ']
    for k in range(5):
        i = 3 + 10 * k
        d = row[i + 1:i + 9].replace('?', '<span class="cg">?</span>')
        parts.append(f'<span class="cs">{row[i]}</span><span class="cd">{d}</span><span class="ct">{row[i + 9]}</span> ')
    parts.append(f'<span class="ci">{row[53:]}</span>')
    tr.append(''.join(parts))
transcription_html = '\n'.join(tr)

# ---- frame table ----
ft, uses = [], {}
n = 0
for r, row in enumerate(rows):
    for k in range(5):
        n += 1
        i = 3 + 10 * k
        d = row[i + 1:i + 9]
        logic = ''.join('?' if c == '?' else str(1 - int(c)) for c in d)
        v1, v0 = byte(d, '1'), byte(d, '0')
        if v1 == v0:
            msb = format(v1, '08b')
            hx, dec, ch = f'{v1:02X}', str(v1), show(chr(v1))
            uses.setdefault(chr(v1), []).append(f'{r + 1}.{k + 1}')
        else:
            msb = logic[::-1].replace('?', '<b class="no">?</b>')
            hx = f'{v1:02X} / {v0:02X}'
            dec = f'{v1} / {v0}'
            ch = f'{show(chr(v1))} / {show(chr(v0))}'
        dcell = d.replace('?', '<b class="no">?</b>')
        lcell = logic.replace('?', '<b class="no">?</b>')
        ft.append(f'<tr data-r="{r}" data-k="{k}"><td class="n">{n}</td><td>{r + 1}.{k + 1}</td>'
                  f'<td class="mono"><span class="cs">{row[i]}</span> {dcell} <span class="ct">{row[i + 9]}</span></td>'
                  f'<td class="mono">{lcell}</td><td class="mono">{msb}</td><td class="mono">{hx}</td>'
                  f'<td class="n">{dec}</td><td class="chr">{ch}</td></tr>')
frame_table = '\n'.join(ft)

# ---- key table: every character used ----
kt = []
for ch in sorted(uses, key=lambda c: ord(c)):
    v = ord(ch)
    logic = ''.join(str((v >> b) & 1) for b in range(8))
    cells = ''.join(str(1 - int(b)) for b in logic)
    kt.append(f'<tr><td class="chr">{show(ch)}</td><td class="mono">{v:02X}</td><td class="n">{v}</td>'
              f'<td class="mono">{format(v, "08b")}</td><td class="mono">{logic}</td><td class="mono">{cells}</td>'
              f'<td class="n">{len(uses[ch])}</td><td class="small">{", ".join(uses[ch])}</td></tr>')
# the blank-cell frame: both candidates
for ch in 'ln':
    v = ord(ch)
    logic = ''.join(str((v >> b) & 1) for b in range(8))
    cells = ''.join(str(1 - int(b)) for b in logic)
    kt.append(f'<tr class="gaprow"><td class="chr">{ch}</td><td class="mono">{v:02X}</td><td class="n">{v}</td>'
              f'<td class="mono">{format(v, "08b")}</td><td class="mono">{logic}</td><td class="mono">{cells}</td>'
              f'<td class="n">(1)</td><td class="small">4.3 if the blank cell is {"high" if ch == "l" else "low"}</td></tr>')
key_table = '\n'.join(kt)

data_json = json.dumps({'rows': rows, 'geom': geom}, separators=(',', ':'))

t = open(os.path.join(ROOT, 'template.html'), encoding='utf-8').read()
for k, v in {'<!--TRANSCRIPTION-->': transcription_html, '<!--FRAME_TABLE-->': frame_table,
             '<!--KEY_TABLE-->': key_table, '/*DATA_JSON*/null': data_json,
             '<!--PLAIN_ROWS-->': '\n'.join(rows)}.items():
    assert k in t, k
    t = t.replace(k, v)
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(t)
print('wrote index.html', len(t), 'bytes;', len(uses), 'distinct characters')
