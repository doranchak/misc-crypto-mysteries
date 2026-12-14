# Assemble the self-contained report index.html (all images inlined as data URIs).
import base64, json, collections, html, os

BASE = '/Users/doranchak/projects/github/misc-crypto-mysteries/friend-journal-ligature-script/'


def data_uri(path):
    ext = os.path.splitext(path)[1].lower()
    mime = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg'}[ext]
    return 'data:%s;base64,%s' % (mime, base64.b64encode(open(path, 'rb').read()).decode())


# ---------- transcription ----------
tr = {}
cur = None
for l in open(BASE + 'results/transcription.txt'):
    l = l.strip()
    if not l or l.startswith('#'):
        continue
    if l.startswith('['):
        cur = l[1:-1]
        tr[cur] = []
        continue
    tr[cur].append(l.split())

ORDER = [('kvc6qjwd157i1', 'Entry one', 2), ('8attcdwd157i1', 'Entry two', 1)]

DIG = ['th', 'er', 'or', 'ee', 'ar', 'ch', 'sh', 'ing', 'oi']
LETTERS = list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')

SHAPE = {
    'A': 'small open circle on a thin stem',
    'B': 'circle / pentagon (no dot) on a stem with a heavy tick at the foot',
    'C': 'thin stem with a spiral curl at the top',
    'D': 'circle with a centre dot on a plain stem',
    'E': 'P-like loop at the top right of a thin tapering stem',
    'F': 'circle on a stem with an L-shaped foot to the right',
    'G': 'X under a top bar, with a small dot / stub above the bar',
    'H': 'thin stem with a small &gt; notch (like &#x296;)',
    'I': 'large reversed C (&#x2183;) with an inner horizontal stroke',
    'J': 'gallows shape: top bar on stems (&#x2293;-like)',
    'K': 'arched hook over a short bar, dot below',
    'L': 'stem with a cross-bar and a hook sweeping right from the top (&#x3ef;-like)',
    'M': 'circle with a centre dot on a stem with a heavy tick part-way down',
    'N': 'pointed loop (&#x2302; / &#x251;-like)',
    'O': 'tall P-like loop with a small arch on top',
    'P': 'D-shaped box with a little cross on top',
    'Q': 'striped oval with a small cap (&#x229c;-like)',
    'R': 'small circle with a centre dot, no stem (&#x2299;)',
    'S': 'X under a top bar, nothing above the bar',
    'T': 'hourglass (&#x29d7;)',
    'U': '7-shaped / reversed-J stroke',
    'V': 'figure-8 / hourglass crossed by a diagonal',
    'W': 'V-cup with two horns (like the Taurus sign) on a stem with a heavy tick',
    'Y': 'shallow cup with a small loop at the left (&#x25e1;)',
    'th': 'three horizontal bars joined by a short stem (&#x2261;)',
    'er': 'zigzag with two diagonal ticks (&#x291;-like)',
    'or': '&#x3bb;-like: hook on top, diagonal, curled foot',
    'ee': 'wedge pointing right on a base (&#x22b5; / &#x22bf;-like)',
    'ar': 'eye with a lash (lens, pupil, rising stroke)',
    'ch': 'two short bars crossed by a short stem, raised (&#x2251;-like)',
    'sh': 'long low bar, short bar above, dot below',
    'ing': 'bow-tie (&#x22c8;)',
    'oi': 'two facing curves over bars with dots (&#x225a;-like)',
    '_': 'thick bar on the baseline = word space',
}

# counts and sample words
cnt = {n: collections.Counter() for n, _, _ in ORDER}
samples = collections.defaultdict(list)
for n, _, _ in ORDER:
    for toks in tr[n]:
        words, cw = [], []
        for t in toks + ['_']:
            if t == '_':
                if cw:
                    words.append(cw)
                cw = []
            else:
                cw.append(t)
                cnt[n][t] += 1
        for w in words:
            pw = ''.join(x.upper() for x in w)
            for t in set(w):
                if pw not in samples[t]:
                    samples[t].append(pw)

ex = {}
for t in LETTERS + DIG + ['_']:
    fn = BASE + 'results/exemplars/%s.png' % (t if t != '_' else 'space')
    if os.path.exists(fn):
        ex[t] = data_uri(fn)
exmeta = json.load(open(BASE + 'results/exemplars/meta.json'))


def glyph_img(t, h=40, cls='g'):
    return '<img class="%s" data-t="%s" style="height:%dpx" alt="glyph %s" title="%s">' % (cls, html.escape(t), h, html.escape(t), html.escape(t))


# key table rows (sorted A-Z then digraphs)
key_rows = []
for t in LETTERS + DIG:
    c1 = cnt['kvc6qjwd157i1'][t]
    c2 = cnt['8attcdwd157i1'][t]
    if t in ex:
        m = exmeta[t]
        src = '%s line %d, x %d&ndash;%d' % ('img&nbsp;2' if m['img'].startswith('kvc6') else 'img&nbsp;1', m['line'], m['x0'], m['x1'])
        sw = ', '.join(samples[t][:6])
        key_rows.append('<tr><td class="gl">%s</td><td class="val">%s</td><td>%s</td><td class="num">%d</td><td class="num">%d</td><td class="num">%d</td><td class="sw">%s</td><td class="src">%s</td></tr>'
                        % (glyph_img(t, 44), t.upper() if len(t) == 1 else t.upper(), SHAPE[t], c1, c2, c1 + c2, html.escape(sw), src))
    else:
        key_rows.append('<tr class="unseen"><td class="gl">&mdash;</td><td class="val">%s</td><td>not attested in the two images</td><td class="num">0</td><td class="num">0</td><td class="num">0</td><td></td><td></td></tr>' % t)
key_rows.append('<tr><td class="gl">%s</td><td class="val">space</td><td>%s</td><td class="num">%d</td><td class="num">%d</td><td class="num">%d</td><td></td><td>img&nbsp;2 line 3, x 72&ndash;85</td></tr>'
                % (glyph_img('_', 44), SHAPE['_'], sum(l.count('_') for l in tr['kvc6qjwd157i1']), sum(l.count('_') for l in tr['8attcdwd157i1']),
                   sum(l.count('_') for n in tr for l in tr[n])))

# reverse lookup grid
rev_cells = []
for t in LETTERS + DIG:
    if t in ex:
        rev_cells.append('<div class="rc"><div class="rl">%s</div>%s</div>' % (t.upper(), glyph_img(t, 40)))
    else:
        rev_cells.append('<div class="rc none"><div class="rl">%s</div><div class="na">not seen</div></div>' % t.upper())

# line-by-line transcription section
line_blocks = []
for n, title, gpos in ORDER:
    line_blocks.append('<h3>%s &mdash; gallery image %d (<code>%s.jpeg</code>)</h3>' % (title, gpos, n))
    for i, toks in enumerate(tr[n]):
        img = data_uri(BASE + 'results/lines/%s_%02d.png' % (n, i + 1))
        cards = []
        for t in toks:
            if t == '_':
                cards.append('<span class="sp"></span>')
            else:
                cards.append('<span class="card">%s<span class="cl">%s</span></span>' % (glyph_img(t, 30), t.upper() if len(t) == 1 else t))
        words, cw = [], []
        for t in toks + ['_']:
            if t == '_':
                if cw:
                    words.append(''.join(x.upper() for x in cw))
                cw = []
            else:
                cw.append(t)
        line_blocks.append(
            '<div class="line"><div class="lno">%d</div><div class="lbody"><img class="lineimg" src="%s" alt="%s line %d">'
            '<div class="cards">%s</div><div class="tok"><code>%s</code></div><div class="pt">%s</div></div></div>'
            % (i + 1, img, title, i + 1, ''.join(cards), html.escape(' '.join(toks)), ' '.join(words)))

shots = {n: data_uri(BASE + 'results/%s_strip.png' % n) for n, _, _ in ORDER}
cmp_circle = data_uri(BASE + 'results/compare_circle_family.png')
cmp_eror = data_uri(BASE + 'results/compare_er_or.png')
cmp_misc = data_uri(BASE + 'results/compare_c_j_k_sh_ch_s_g.png')
dotlines = open(BASE + 'results/s_vs_g_dot_measurement.txt').read()

js_data = {
    'ex': ex,
    'dig': DIG,
    'tr': {n: tr[n] for n, _, _ in ORDER},
}

plain1 = open(BASE + 'results/plaintext.txt').read()

TEMPLATE = open(BASE + 'work/report_template.html').read()
out = (TEMPLATE
       .replace('%%KEYROWS%%', '\n'.join(key_rows))
       .replace('%%REVGRID%%', '\n'.join(rev_cells))
       .replace('%%LINES%%', '\n'.join(line_blocks))
       .replace('%%SHOT2%%', shots['kvc6qjwd157i1'])
       .replace('%%SHOT1%%', shots['8attcdwd157i1'])
       .replace('%%CMP_CIRCLE%%', cmp_circle)
       .replace('%%CMP_EROR%%', cmp_eror)
       .replace('%%CMP_MISC%%', cmp_misc)
       .replace('%%DOTLINES%%', html.escape(dotlines))
       .replace('%%JSDATA%%', json.dumps(js_data)))
open(BASE + 'index.html', 'w').write(out)
print('index.html', os.path.getsize(BASE + 'index.html') // 1024, 'KB')
