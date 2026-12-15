"""Build zodiac-2-geocache-gc9gxtt/index.html (self-contained; images referenced from img/)."""
import os, sys, json, html
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
from mkstreams import V
from solve import KEYS, tail_true_order

R = os.path.join(H, '..', 'results')
G = json.load(open(os.path.join(R, 'glyphs_b64.json')))
SOL = json.load(open(os.path.join(R, 'solution.json')))
CHARS = sorted(G)
CID = {ch: 'g%d' % i for i, ch in enumerate(CHARS)}
esc = html.escape

# glyph names (Z340 transcription coding used by the cache author's hidden base64)
GNAME = {'#': 'filled square', '%': 'half-filled square (variant 1)', '&': 'bold P', '(': 'phi', ')': 'theta (circle on a line)',
         '*': 'half-filled square (variant 2)', '+': 'plus', '-': 'dash', '.': 'dot', '/': 'slash', '1': 'circle, top half filled',
         '2': 'circle, bottom half filled', '3': 'circle, right half filled', '4': 'circle, left half filled', '5': 'filled circle',
         '6': 'circle with dot', '7': 'triangle with dot', '8': 'filled triangle', '9': 'open triangle', ':': 'I-beam, dots right',
         ';': 'I-beam, dots left', '<': 'less-than', '>': 'greater-than', '@': 'square with dot', '^': 'lambda (inverted V)',
         '_': 'open square', 'b': 'mirrored B', 'c': 'mirrored C', 'd': 'mirrored D', 'f': 'mirrored F', 'j': 'mirrored T-hook',
         'k': 'mirrored K', 'l': 'mirrored L', 'p': 'mirrored P', 'q': 'mirrored Q', 't': 'inverted T', 'y': 'mirrored Y (lambda-tail)',
         'z': 'crosshair circle', '|': 'vertical bar'}

def gl(ch, cls=''):
    return '<span class="gl %s %s" title="%s"></span>' % (CID[ch], cls, esc(ch))

def grid_html(which):
    rows = [V[which][i:i + 17] for i in range(0, 340, 17)]
    out = ['<table class="cg">']
    for r, row in enumerate(rows):
        cls = ' class="slip"' if r == 14 else ''
        out.append('<tr%s><th>%d</th>%s</tr>' % (cls, r + 1, ''.join(
            '<td%s>%s<i>%s</i></td>' % (' class="life"' if (r == 9 and c >= 11) else '', gl(ch), esc(ch)) for c, ch in enumerate(row))))
    out.append('</table>')
    return '\n'.join(out)

def key_tables(which):
    k = KEYS[which]
    t1 = ['<table class="kt"><tr><th>letter</th><th>#</th><th>homophones in rotation order</th><th>ASCII</th><th>uses</th></tr>']
    pt = SOL[which]['plaintext']
    for l in sorted(k):
        t1.append('<tr><td><b>%s</b></td><td>%d</td><td>%s</td><td><code>%s</code></td><td>%d</td></tr>' % (
            l, len(k[l]), ''.join(gl(c) for c in k[l]), esc(' '.join(k[l])), pt.count(l)))
    t1.append('</table>')
    inv = {c: l for l, s in k.items() for c in s}
    cnt = {c: V[which].count(c) for c in inv}
    t2 = ['<table class="kt sym">']
    cells = ['<td>%s<code>%s</code> = <b>%s</b> <small>(%d)</small></td>' % (gl(c), esc(c), inv[c], cnt[c]) for c in CHARS]
    for i in range(0, len(cells), 7):
        t2.append('<tr>' + ''.join(cells[i:i + 7]) + '</tr>')
    t2.append('</table>')
    lines = '\n'.join('%s: %s' % (l, ' '.join(k[l])) for l in sorted(k))
    return '\n'.join(t1), '\n'.join(t2), lines

def glyph_table():
    cells = ['<td>%s<code>%s</code><small>%s</small></td>' % (gl(c), esc(c), esc(GNAME.get(c, 'letter ' + c))) for c in CHARS]
    out = ['<table class="kt glt">']
    for i in range(0, len(cells), 7):
        out.append('<tr>' + ''.join(cells[i:i + 7]) + '</tr>')
    out.append('</table>')
    return '\n'.join(out)

css_glyphs = '\n'.join('.%s{background-image:url(data:image/png;base64,%s)}' % (CID[c], G[c]) for c in CHARS)
data = {
    'glyphId': CID,
    'versions': {w: {'rows': [V[w][i:i + 17] for i in range(0, 340, 17)], 'key': KEYS[w],
                     'plain': SOL[w]['plaintext'], 'spaced': SOL[w]['plaintext_spaced']} for w in ('v2', 'v1')},
    'tailOrder': tail_true_order(),
}
kt2a, kt2b, kl2 = key_tables('v2')
kt1a, kt1b, kl1 = key_tables('v1')
tpl = open(os.path.join(H, 'template.html'), encoding='utf-8').read()
rep = {
    '{{CSS_GLYPHS}}': css_glyphs,
    '{{DATA}}': json.dumps(data, separators=(',', ':')),
    '{{GRID_V2}}': grid_html('v2'), '{{GRID_V1}}': grid_html('v1'),
    '{{ASCII_V2}}': esc('\n'.join(data['versions']['v2']['rows'])),
    '{{ASCII_V1}}': esc('\n'.join(data['versions']['v1']['rows'])),
    '{{KT2A}}': kt2a, '{{KT2B}}': kt2b, '{{KL2}}': esc(kl2),
    '{{KT1A}}': kt1a, '{{KT1B}}': kt1b, '{{KL1}}': esc(kl1),
    '{{GLYPHS}}': glyph_table(),
    '{{PT2}}': esc(SOL['v2']['plaintext_spaced']), '{{PT1}}': esc(SOL['v1']['plaintext_spaced']),
}
for a, b in rep.items():
    assert a in tpl, a
    tpl = tpl.replace(a, b)
open(os.path.join(H, '..', 'index.html'), 'w', encoding='utf-8').write(tpl)
print('index.html', len(tpl))
