"""Build ../index.html for the 12-year-old's cipher (r/codes 1gbani7).
Copyright note: the three plaintexts are (or may be) copyrighted, so this page only quotes their
first and last few words. The in-page decoder works from the ciphertext when the reader asks it to."""
import os, sys, json, html
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cipher
ROOT = os.path.join(HERE, '..')
T = json.load(open(os.path.join(ROOT, 'results', 'transcription.json')))
AN = json.load(open(os.path.join(ROOT, 'results', 'analysis.json')))
IMGCHK = json.load(open(os.path.join(ROOT, 'results', 'image_check.json')))
CORE = open(os.path.join(HERE, 'core.js')).read()
K = {'1': 9, '2': 12, '3': 12}
PAD = {'1': 'nauru', '2': 'elsalvadorvanuatu', '3': 'elsalvadorvanuatu'}
IMG = {'1': 'src/luq5jbjy1rwd1.png', '2': 'src/yru7nbjy1rwd1.png', '3': 'src/2ql23cjy1rwd1.png'}
E = html.escape
AL = 'abcdefghijklmnopqrstuvwxyz'

def grid_html(rows, cls=None, small=False):
    """rows: list of strings; cls: dict (r,c)->class"""
    cls = cls or {}
    out = ['<table class="grid%s">' % (' sm' if small else '')]
    for r, row in enumerate(rows):
        out.append('<tr>' + ''.join('<td class="%s">%s</td>' % (cls.get((r, c), ''), E(ch)) for c, ch in enumerate(row)) + '</tr>')
    out.append('</table>')
    return ''.join(out)

# ---------- worked example ----------
EX_TEXT = 'I followed the rules'
EX_K, EX_R, EX_C, EX_PAD = 12, 4, 6, 'nauru'
ex_letters = ''.join(ch for ch in EX_TEXT.lower() if ch.isalpha())
ex_coll = ''.join(ch for i, ch in enumerate(ex_letters) if i == 0 or ex_letters[i - 1] != ch)
ex_stream = cipher.prep(EX_TEXT)
ex_padded = ex_stream + EX_PAD
ex_shift = cipher.caesar(ex_padded, EX_K)
R, C = EX_R, EX_C
filled = [[None] * C for _ in range(R)]
idx = {}
i = 0
for c in range(C - 1, -1, -1):
    for r in range(R - 1, -1, -1):
        filled[r][c] = ex_shift[i]; idx[(r, c)] = i; i += 1
ex_filled = [''.join(x) for x in filled]
ex_snake = [ex_filled[r] if r % 2 == 0 else ex_filled[r][::-1] for r in range(R)]
ex_zip = cipher.zip_rows(ex_snake)
assert ex_zip == cipher.encrypt_stream(ex_padded, EX_K, R, C)
fill_cls = {(r, c): ('pad' if idx[(r, c)] >= len(ex_stream) else ('dbl' if ex_padded[idx[(r, c)]] in 'hiuy' else '')) for r in range(R) for c in range(C)}
zip_cls = {}
for g in range(R // 2):
    for j in range(0, C, 2):
        zip_cls[(g, j)] = 'sw'; zip_cls[(R - 1 - g, j)] = 'sw'
num_rows = [[str(idx[(r, c)] + 1) for c in range(C)] for r in range(R)]

def num_grid(R, C):
    out = ['<table class="grid num">']
    for r in range(R):
        out.append('<tr>' + ''.join('<td>%d</td>' % (idx[(r, c)] + 1) for c in range(C)) + '</tr>')
    out.append('</table>')
    return ''.join(out)

# ---------- key tables ----------
def caesar_table(k):
    return ('<table class="keyt"><tr><th>plain</th>' + ''.join('<td>%s</td>' % ch for ch in AL) + '</tr>'
            '<tr><th>cipher</th>' + ''.join('<td><b>%s</b></td>' % cipher.caesar(ch, k) for ch in AL) + '</tr></table>')

def caesar_table_inv(k):
    return ('<table class="keyt"><tr><th>cipher</th>' + ''.join('<td><b>%s</b></td>' % ch for ch in AL) + '</tr>'
            '<tr><th>plain</th>' + ''.join('<td>%s</td>' % cipher.caesar(ch, -k) for ch in AL) + '</tr></table>')

def posmap_table(key):
    rows = T[key]; R, C = len(rows), len(rows[0])
    # stream index of each posted cell
    s = list(range(R * C))
    M = [[None] * C for _ in range(R)]
    grid = [[None] * C for _ in range(R)]
    i = 0
    for c in range(C - 1, -1, -1):
        for r in range(R - 1, -1, -1):
            grid[r][c] = i; i += 1
    F = [grid[r][:] if r % 2 == 0 else grid[r][::-1] for r in range(R)]
    for g in range(R // 2):
        for j in range(0, C, 2):
            F[g][j], F[R - 1 - g][j] = F[R - 1 - g][j], F[g][j]
    # sanity: matches cipher.encrypt_stream
    test = cipher.encrypt_stream(''.join(AL[(x * 7) % 26] for x in range(R * C)), 0, R, C)
    assert all(test[r][c] == AL[(F[r][c] * 7) % 26] for r in range(R) for c in range(C))
    out = ['<table class="grid num pm"><tr><th></th>' + ''.join('<th>%d</th>' % (c + 1) for c in range(C)) + '</tr>']
    for r in range(R):
        out.append('<tr><th>%d</th>' % (r + 1) + ''.join('<td>%d</td>' % (F[r][c] + 1) for c in range(C)) + '</tr>')
    out.append('</table>')
    return ''.join(out)

params_rows = ''
for key, name in (('1', 'book'), ('2', 'lyrics'), ('3', 'quote')):
    a = AN[key]
    params_rows += ('<tr><td>%s (%s)</td><td class="num">%d &times; %d</td><td class="num">%d</td><td class="num">+%d</td>'
                    '<td class="num">%d</td><td class="num">%d</td><td><code>%s</code> (%d)</td><td class="num">%.3f</td></tr>') % (
        key, name, a['R'], a['C'], a['n'], a['k'], a['plain_letters'], a['doubled_letters_added'],
        {'nauru': 'NAURU', 'elsalvadorvanuatu': 'ELSALVADOR VANUATU'}[a['pad']], len(a['pad']), a['coverage_undoubled'])

stats_rows = ''
for key in '123':
    a = AN[key]
    stats_rows += ('<tr><td>%s</td><td class="num">%.4f</td><td class="num">%d (&chi;&sup2; %.1f)</td><td class="num">%d (&chi;&sup2; %.1f)</td>'
                   '<td class="num">%s</td><td class="num">%.1f</td><td class="num">%.1f</td><td class="num">%.1f</td><td class="num">%.1f</td><td class="num">%.1f</td></tr>') % (
        key, a['ic_ct'], a['chi_top3'][0][1], a['chi_top3'][0][0], a['chi_top3'][1][1], a['chi_top3'][1][0],
        ' '.join('%s %.1f' % (L.upper(), a['pct_hiuy_after_shift'][L]) for L in 'hiuy'),
        a['score_random_mean'], a['score_shift_rows'], a['score_route_no_unzip'], a['score_full_raw'], a['score_full_undoubled'])

trans_blocks = ''
for key, name in (('1', 'book'), ('2', 'lyrics'), ('3', 'quote')):
    rows = T[key]
    trans_blocks += '''<div class="card"><div class="row" style="justify-content:space-between"><b>Cipher %s (%s): %d rows &times; %d letters = %d</b>
<button class="btn" data-copy="%s">Copy</button></div>
<div class="tgrid"><div><img src="%s" alt="Cipher %s as posted: a %d by %d grid of lowercase letters" loading="lazy"></div>
<pre class="ct" id="ct%s">%s</pre></div></div>''' % (key, name, len(rows), len(rows[0]), len(rows) * len(rows[0]), key, IMG[key], key, len(rows), len(rows[0]), key, '\n'.join(rows))

posmaps = ''
for key in '123':
    posmaps += '<details><summary>Cipher %s: %d &times; %d position map</summary>%s</details>' % (key, len(T[key]), len(T[key][0]), posmap_table(key))

imgchk = '; '.join('cipher %s: %d cells, %d rows found, %s' % (
    k, v['cells'], v['rows_found'], ('disagreements only at the singletons ' + ', '.join('row %d col %d' % (d[0], d[1]) for d in v['disagreements'])) if v['disagreements'] else 'no disagreements') for k, v in IMGCHK.items())

DATA = json.dumps({'T': T, 'K': K, 'PAD': PAD})

page = open(os.path.join(HERE, 'template.html')).read()
rep = {
    '{{CORE}}': CORE, '{{DATA}}': DATA, '{{PARAMS}}': params_rows, '{{STATS}}': stats_rows, '{{TRANS}}': trans_blocks,
    '{{POSMAPS}}': posmaps, '{{CAESAR9}}': caesar_table(9), '{{CAESAR12}}': caesar_table(12),
    '{{CAESAR9I}}': caesar_table_inv(9), '{{CAESAR12I}}': caesar_table_inv(12), '{{IMGCHK}}': E(imgchk),
    '{{EX_LETTERS}}': ex_letters, '{{EX_COLL}}': ex_coll, '{{EX_STREAM}}': ex_stream, '{{EX_PADDED}}': ex_padded,
    '{{EX_SHIFT}}': ex_shift, '{{EX_NUM}}': num_grid(R, C), '{{EX_FILLED}}': grid_html(ex_filled, fill_cls),
    '{{EX_SNAKE}}': grid_html(ex_snake), '{{EX_ZIPPRE}}': grid_html(ex_snake, zip_cls), '{{EX_ZIP}}': grid_html(ex_zip, zip_cls),
    '{{EX_CT}}': ' '.join(ex_zip),
}
for a, b in rep.items():
    assert a in page, a
    page = page.replace(a, b)
open(os.path.join(ROOT, 'index.html'), 'w').write(page)
print('wrote index.html', len(page))
