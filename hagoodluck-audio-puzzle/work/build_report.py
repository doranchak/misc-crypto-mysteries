# Build index.html for the HaGoodLuck report from results/*.json (run from the report folder:
#   /opt/homebrew/bin/python3.11 -I work/build_report.py )
import json

tr = json.load(open('results/transcription.json'))
runs = json.load(open('results/overlay_runs.json'))
probe = json.load(open('results/hidden_line_probe.json'))

# audio time span of each text line (display orientation -> BMP file rows -> sample index)
for l in tr['lines']:
    g = l['glyphs']
    y0 = min(x['y'] for x in g); y1 = max(x['y'] + x['h'] for x in g)
    r_hi = 2149 - 5*y0; r_lo = 2149 - (5*y1 - 1)
    l['t0'] = round((62 + 400*r_lo)/44100, 3); l['t1'] = round((62 + 400*(r_hi + 1))/44100, 3)
    l['y0'] = y0; l['y1'] = y1

data = json.dumps({'lines': tr['lines'], 'glyphs': tr['glyphs']}, separators=(',', ':'))

obs = [r[1] for r in runs['observed_runs']]
pdisp = [r[1] for r in runs['pred_display']]
pfile = [r[1] for r in runs['pred_fileorder']]

def runs_row(name, vals, cls=''):
    return f'<tr class="{cls}"><th>{name}</th>' + ''.join(f'<td>{v}</td>' for v in vals) + '</tr>'

runs_table = ('<table class="runs">' + runs_row('JPEG overlay (observed)', obs, 'obs') +
              runs_row('picture as displayed (predicted)', pdisp, 'good') +
              runs_row('picture upside-down (predicted)', pfile, 'bad') + '</table>')

plain_lines = '\n'.join(
    (f'<span class="red">{l["plain"]}</span>' if l['plain'] == 'REDACTED' else f'<b>{l["plain"]}</b>') +
    (' <span class="sic">(lower half of this line restored, see below)</span>' if i == len(tr['lines']) - 1 else '')
    for i, l in enumerate(tr['lines']))

html = open('work/report_template.html').read()
html = (html.replace('__DATA__', data).replace('__RUNS_TABLE__', runs_table)
            .replace('__PLAIN__', plain_lines)
            .replace('__PROBE_WHITE__', str(probe['all white (no glyph bottoms)']))
            .replace('__PROBE_HYP__', str(probe['HUMBLE DEEP SILVER BUNDLE'])))
open('index.html', 'w').write(html)
print('index.html written', len(html))
