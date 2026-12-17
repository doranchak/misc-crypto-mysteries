"""Build ../index.html from report_template.html and the JSON/text results.

Usage: python3.11 build_report.py
"""
import html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
J = lambda *p: json.load(open(os.path.join(ROOT, *p), encoding='utf-8'))
T = J('src', 'transcription.json')
CI = J('results', 'crop_index.json')
LT = J('results', 'lang_tests.json')
WT = J('results', 'word_tests.json')
HM = J('results', 'homography.json')
css = open(os.path.join(HERE, 'base_style.css'), encoding='utf-8').read()
tpl = open(os.path.join(HERE, 'report_template.html'), encoding='utf-8').read()
esc = html.escape

def form_html(t):
    if t == '⅂': return '<span class="fx">Γ</span>'
    if t == '⅃': return '<span class="fx">L</span>'
    if t == '∀': return '<span class="r180">A</span>'
    return esc(t)

types = T['types']; glyphs = T['glyphs']

# glyph table
rows = []
for g in glyphs:
    rows.append(f'<tr><td class="mono">{g["id"]}</td><td><img src="src/crops/{g["id"]}_r.jpg" alt="" loading="lazy"></td>'
                f'<td><img src="src/crops/{g["id"]}_b.jpg" alt="" loading="lazy"></td><td class="f">{form_html(g["type"])}</td>'
                f'<td class="cert-{g["certainty"]}">{g["certainty"]}</td><td class="small">{esc(types[g["type"]]["name"])}'
                f'{(": " + esc(g["note"])) if g["note"] else ""}</td></tr>')
glyph_table = '\n'.join(rows)

# key table: order by first appearance
order = []
for g in glyphs:
    if g['type'] not in order: order.append(g['type'])
krows = []
for t in order:
    info = types[t]
    ids = [g['id'] for g in glyphs if g['type'] == t]
    ex = next(g['id'] for g in glyphs if g['type'] == t and g['certainty'] == 'sure') if any(
        g['type'] == t and g['certainty'] == 'sure' for g in glyphs) else ids[0]
    krows.append(f'<tr><td class="f">{form_html(t)}</td><td><img src="src/crops/{ex}_b.jpg" alt="" loading="lazy"></td>'
                 f'<td><b>{esc(info["name"])}</b><br><span class="small">{esc(info["shape"])}; at {", ".join(ids)}</span></td>'
                 f'<td class="num">{len(ids)}</td><td>{esc(info["lat"])}</td><td>{esc(info["grc"])}</td><td>{esc(info["cyr"])}</td>'
                 f'<td class="small">{esc(info["flip"])}</td></tr>')
key_table = '\n'.join(krows)

# language-model table
lrows = []
for m in LT['models']:
    lrows.append(f'<tr><td>{esc(m["model"])}</td><td class="num">{m["genuine_mean"]:.2f}</td><td class="num">{m["genuine_ambiguous_mean"]:.2f}</td>'
                 f'<td class="num"><b>{m["plaque_best"]:.2f}</b></td><td class="num">{100*m["genuine_amb_le_plaque"]:.1f}%</td>'
                 f'<td class="num">{100*m["share_shuffles_ge"]:.1f}%</td></tr>')
lm_table = '\n'.join(lrows)

# word table
wrows = []
for k, v in WT.items():
    wrows.append(f'<tr><td>{esc(k)}</td><td class="num">{v["nwords"]:,}</td><td class="num"><b>{v["plaque_len"]}</b> <span class="small">({esc(v["plaque_word"])})</span></td>'
                 f'<td class="num">{v["shuffle_mean"]:.1f}</td><td class="num">{v["real_mean"]:.1f}</td><td class="num">{100*v["real_share_le"]:.1f}%</td></tr>')
word_table = '\n'.join(wrows)

# formula table: the 8 closest (smallest share), sorted
fs = sorted(LT['formulas'], key=lambda f: f['share_ge'])[:8]
frows = []
for f in fs:
    frows.append(f'<tr><td style="font-family:Georgia,serif">{esc(f["formula"])}</td><td class="small">{esc(f["desc"])}</td>'
                 f'<td class="num">{f["plaque"]}</td><td class="num">{f["shuffle_mean"]:.1f}</td><td class="num">{f["share_ge"]:.3f}</td></tr>')
formula_table = '\n'.join(frows)

# annotation markers on barnes_A206_1600.jpg (1600 x 1392)
marks = [(1, 820, 320), (2, 492, 618), (2, 1086, 625), (3, 453, 880), (4, 1100, 950), (5, 637, 531), (5, 883, 539),
         (6, 762, 800), (7, 617, 1016), (7, 906, 1016), (8, 469, 500), (8, 1063, 508)]
anno = ''.join(f'<circle cx="{x}" cy="{y}" r="24"/><text x="{x}" y="{y + 9}" text-anchor="middle">{n}</text>' for n, x, y in marks)

# match numbers
mt = open(os.path.join(ROOT, 'results', 'match_photos.txt')).read()
n_match = re.search(r'ratio-test matches=(\d+)', mt).group(1)
n_inl = re.search(r'RANSAC inliers=(\d+)', mt).group(1)
ctrl = re.search(r'max inliers=(\d+)', mt).group(1)

data = dict(glyphs=[{k: g[k] for k in ('id', 'group', 'pos', 'type', 'certainty', 'note')} for g in glyphs],
            types=types, groups=T['groups'],
            crops={k: dict(band_r=v['band_r'], band_b=v['band_b']) for k, v in CI['glyphs'].items()})

out = tpl
for k, v in {'CSS': css, 'GLYPH_TABLE': glyph_table, 'KEY_TABLE': key_table, 'LM_TABLE': lm_table,
             'WORD_TABLE': word_table, 'FORMULA_TABLE': formula_table, 'ANNO_SVG': anno,
             'N_MATCHES': n_match, 'N_INLIERS': n_inl, 'CTRL_MAX': ctrl,
             'DATA': json.dumps(data, ensure_ascii=False)}.items():
    out = out.replace('{{' + k + '}}', v)
left = re.findall(r'\{\{[A-Z_]+\}\}', out)
assert not left, left
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(out)
print('wrote index.html', len(out), 'bytes')
