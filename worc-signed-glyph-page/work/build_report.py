"""Generate index.html from the transcription, key, sign inventory, glyph sprite and solver results."""
import sys, json, html, re
sys.path.insert(0, 'work')
from collections import Counter
from stats import load
from key import KEY
from signs import SIGNS

LINES = load('work/transcription.txt')
SP = json.load(open('results/glyph_sprite.json'))
G = SP['glyphs']
seq = [t for l in LINES for t in l]
cnt = Counter(seq)

# representative occurrence per code: width closest to that code's median width
rep = {}
for code in cnt:
    occ = [k for k, g in enumerate(G) if g['code'] == code]
    ws = sorted(G[k]['w'] for k in occ)
    med = ws[len(ws) // 2]
    rep[code] = min(occ, key=lambda k: (abs(G[k]['w'] - med), k))


def sprite(k, h=44, cls='g'):
    g = G[k]; s = h / g['h']
    return (f'<span class="{cls}" title="line {g["line"]}, sign {g["i"] + 1}" style="width:{g["w"] * s:.0f}px;height:{h}px;'
            f'background-position:-{g["x"] * s:.1f}px -{g["y"] * s:.1f}px;background-size:{SP["w"] * s:.1f}px {SP["h"] * s:.1f}px"></span>')


def val_label(v):
    return '<i>word divider</i>' if v == ' ' else html.escape(v)


# ---------- key tables ----------
rows = []
for code, desc, v in SIGNS:
    occ = [k for k, g in enumerate(G) if g['code'] == code]
    ex = ''.join(sprite(k, 40) for k in occ[:6])
    vv = v.rstrip('?')
    lab = '␣' if vv == ' ' else vv
    note = ' <span class="muted small">(from context)</span>' if v in ('1', '5', '0', '0?') else ''
    if v == '0?': note = ' <span class="muted small">(probable, from context: “over 50 kills”)</span>'
    rows.append(f'<tr data-code="{html.escape(code)}"><td class="rep">{sprite(rep[code], 48)}</td><td class="mono">{html.escape(code)}</td>'
                f'<td class="desc">{html.escape(desc)}</td><td class="L{" div" if vv == " " else ""}">{html.escape(lab)}</td><td class="n">{cnt[code]}</td>'
                f'<td class="ex">{ex}</td></tr>')
    if note:
        rows[-1] = rows[-1].replace('</td><td class="n">', note + '</td><td class="n">', 1)
key_rows = '\n'.join(rows)

inv = {}
for code, desc, v in SIGNS:
    inv.setdefault(v.rstrip('?'), []).append(code)
order = [chr(c) for c in range(65, 91)] + ['0', '1', '5', ' ']
inv_rows = []
for v in order:
    codes = inv.get(v, [])
    imgs = ' '.join(f'<span class="pair">{sprite(rep[c], 40)}<code>{html.escape(c)}</code></span>' for c in codes)
    if not codes:
        imgs = '<span class="muted">— (letter does not occur in the message)</span>'
    total = sum(cnt[c] for c in codes)
    lab = 'word divider' if v == ' ' else v
    inv_rows.append(f'<tr><td class="L{" div" if v == " " else ""}">{html.escape(lab)}</td><td>{imgs}</td><td class="n">{total or ""}</td></tr>')
inv_rows = '\n'.join(inv_rows)

# ---------- transcription block ----------
tr_lines = []
for i, l in enumerate(LINES):
    tr_lines.append(f'<div class="trl"><span class="ln">{i + 1:2d}</span> {html.escape(" ".join(l))}</div>')
tr_block = '\n'.join(tr_lines)
lit_lines = '\n'.join(f'<div class="trl"><span class="ln">{i + 1:2d}</span> {html.escape("".join(KEY[t] if KEY[t] != " " else "·" for t in l))}</div>'
                      for i, l in enumerate(LINES))

# ---------- stats ----------
N = len(seq)
ic = sum(v * (v - 1) for v in cnt.values()) / (N * (N - 1))
rep_ngrams = []
for n in range(8, 4, -1):
    g = Counter(tuple(seq[i:i + n]) for i in range(N - n + 1))
    for k, v in g.items():
        if v > 1 and not any(' '.join(k) in r[0] for r in rep_ngrams):
            rep_ngrams.append((' '.join(k), v, ''.join(KEY[t] if KEY[t] != ' ' else '·' for t in k)))
ngram_rows = '\n'.join(f'<tr><td class="mono">{html.escape(a)}</td><td class="n">{b}</td><td class="mono">{html.escape(c)}</td></tr>' for a, b, c in rep_ngrams)

nulls = dict(l.split() for l in open('results/null_scores.txt') if l.strip())
null_rows = '\n'.join(f'<tr><td>{html.escape(k)}</td><td class="n">{float(v):,.0f}</td></tr>' for k, v in nulls.items())
shuf = [float(v) for k, v in nulls.items() if k.startswith('shuffle')]

data = {
    'lines': LINES, 'key': KEY,
    'sprite': {'w': SP['w'], 'h': SP['h'], 'g': [[g['x'], g['y'], g['w'], g['h']] for g in G]},
    'rep': rep,
    'desc': {c: d for c, d, v in SIGNS},
}

tpl = open('work/report_template.html').read()
out = (tpl.replace('%%KEY_ROWS%%', key_rows).replace('%%INV_ROWS%%', inv_rows)
       .replace('%%TR_BLOCK%%', tr_block).replace('%%LIT_BLOCK%%', lit_lines)
       .replace('%%N%%', str(N)).replace('%%TYPES%%', str(len(cnt))).replace('%%IC%%', f'{ic:.4f}').replace('%%IC26%%', f'{ic*26:.2f}')
       .replace('%%NGRAM_ROWS%%', ngram_rows).replace('%%NULL_ROWS%%', null_rows)
       .replace('%%SHUF_MIN%%', f'{min(shuf):,.0f}').replace('%%SHUF_MAX%%', f'{max(shuf):,.0f}')
       .replace('%%REAL%%', f'{float(nulls["real"]):,.0f}').replace('%%REV%%', f'{float(nulls["reversed"]):,.0f}')
       .replace('/*%%DATA%%*/', 'const DATA = ' + json.dumps(data, separators=(',', ':')) + ';'))
assert '%%' not in out, re.findall(r'%%\w+%%', out)
open('index.html', 'w').write(out)
print('index.html', len(out))
