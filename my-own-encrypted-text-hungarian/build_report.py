"""Build index.html for the "My own encrypted text" (r/ciphers 1yatt4j) solution.
Run solve.py and work/keystream_tests.py first.  Usage: /opt/homebrew/bin/python3.11 -I build_report.py"""
import json, os, re, collections, html
HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(HERE, *a)

cb = open(P('ciphertext.bin'), 'rb').read()
pb = open(P('plaintext.txt'), 'rb').read()
key = open(P('keystream.txt')).read().strip()
sol = json.load(open(P('solution.json')))
kt = json.load(open(P('work', 'keystream_tests.json')))
plain = pb.decode('utf-8')
assert len(cb) == len(pb) == len(key)
assert all((a ^ b) == 1 << int(k) for a, b, k in zip(pb, cb, key))

# Windows-1250 glyphs for 0x80-0xFF (undefined bytes stay C1 controls, as in the post)
CP = ''.join(bytes([b]).decode('cp1250', 'strict') if b not in (0x81, 0x83, 0x88, 0x90, 0x98) else chr(b)
             for b in range(0x80, 0x100))

# training text for the in-page blind decoder: prologue + cantos II-XII (canto I excluded)
def clean(raw):
    body = raw[raw.index('<poem>') + 6: raw.index('</poem>')]
    body = re.sub(r'<ref>.*?</ref>', '', body, flags=re.S).replace("'''", '')
    body = re.sub(r'^:+', '', body, flags=re.M); body = re.sub(r'^ +', '', body, flags=re.M)
    body = re.sub(r'^(\d+)$', r'\1.', body, flags=re.M)
    return body.strip('\n')
train = '\n\n'.join([clean(open(P('sources', 'toldi_00_elohang.wiki'), encoding='utf-8').read())] +
                    [clean(open(P('sources', 'toldi_%02d.wiki' % i), encoding='utf-8').read()) for i in range(2, 13)])

def glyph(b):
    if b < 0x20: return chr(0x2400 + b)
    if b == 0x7f: return '␡'
    if b < 0x80: return chr(b)
    return CP[b - 0x80]

# ---------- static tables ----------
def bits8(b, hi=None):
    s = format(b, '08b')
    if hi is None: return s
    j = 7 - hi
    return s[:j] + '<mark>' + s[j] + '</mark>' + s[j + 1:]

ex_rows = []
for i in range(7):
    b, c, k = pb[i], cb[i], int(key[i])
    ch = {13: 'CR', 10: 'LF'}.get(b, chr(b))
    ex_rows.append(f'<tr><td class="mono"><b>{html.escape(ch)}</b></td><td class="mono">{b:02X}</td>'
                   f'<td class="mono">{bits8(b, k)}</td><td class="mono">bit {k} <span class="muted">(XOR {1 << k:02X})</span></td>'
                   f'<td class="mono">{bits8(c, k)}</td><td class="mono">{c:02X}</td>'
                   f'<td class="mono"><b>{html.escape(glyph(c))}</b></td></tr>')
EX_TABLE = '\n'.join(ex_rows)

# commonest ciphertext bytes and what they hide
cc = collections.Counter(cb)
top_rows = []
for c, n in cc.most_common(9):
    src = collections.Counter((pb[i], int(key[i])) for i in range(len(cb)) if cb[i] == c)
    (pbyte, k), m = src.most_common(1)[0]
    pch = {0x20: 'space', 0xC3: 'C3 (lead byte of á é í ó ö ú ü)', 0x0A: 'LF'}.get(pbyte, chr(pbyte) if pbyte < 0x80 else '%02X' % pbyte)
    shown = 'space in the post' if c == 0 else html.escape(glyph(c))
    top_rows.append(f'<tr><td class="mono">{c:02X}</td><td class="mono"><b>{shown}</b></td><td class="num">{n}</td>'
                    f'<td>{html.escape(pch)} with bit {k} flipped</td><td class="num">{m} of {n}</td></tr>')
TOP_TABLE = '\n'.join(top_rows)

# edition differences (Wikisource -> this edition); byte offset of each in the plaintext
DIFFS = [
    ('ELSŐ ÉNEK', 'ELSŐ ÉNEK.', 'heading ends with a full stop'),
    ('‚Nyomó', ',Nyomó', 'opening low quote typed as an ASCII comma'),
    ('utat mutatja', 'utát mutatja', 'motto spelling'),
    ('vala.’', 'vala.”', 'closing mark: ” „ ‘ and — all fit this byte; ’ does not'),
    ('Ilosvai', 'Ilosvai.', 'full stop after the attribution'),
    ('kútágas', 'kutágas', 'short u'),
    ('Szörnyű', 'Szörnyü', 'older ü for ű'),
    ('‚általútnál’', ',általútnál’', 'comma again for the low quote'),
    ('jóéjszakát', 'jóéjtszakát', 'older spelling of éjszaka'),
    ('lekét', 'lelkét', 'typo in Wikisource'),
    ('apja: György is álnok', 'apja; György is, álnok', 'punctuation'),
    ('szívébe', 'szivébe', 'short i'),
    ('„Én paraszt', 'Én paraszt', 'no opening quote in stanza 10'),
    ('én?” – Amit', 'én?” - Amit', 'ASCII hyphen for the dash'),
    ('könnyedén', 'könnyeden', 'short e'),
    ('Elvonúl a hadnép', 'Elvonul a hadnép', 'short u (stanza 13 only; stanza 14 keeps ú)'),
    ('mért ne jősz', 'mért nem jősz', 'nem for ne'),
]
diff_rows = []
for a, b, why in DIFFS:
    off = pb.index(b.encode('utf-8'))
    diff_rows.append(f'<tr><td class="mono">{html.escape(a)}</td><td class="mono"><b>{html.escape(b)}</b></td>'
                     f'<td class="num">{off}</td><td class="small">{html.escape(why)}</td></tr>')
DIFF_TABLE = '\n'.join(diff_rows)

# bar chart of flipped-bit counts (single series, static SVG with hover titles)
hist = kt['hist']; N = sum(hist)
W, H, pad, bw = 520, 210, 34, 44
mx = max(hist)
bars = []
for b in range(8):
    h = hist[b] / mx * (H - 60)
    x = pad + 14 + b * (bw + 14); y = H - 30 - h
    bars.append(f'<g class="bar"><title>bit {b} (XOR {1 << b:02X}): {hist[b]} bytes, {100 * hist[b] / N:.1f}%</title>'
                f'<rect x="{x - 7}" y="{20}" width="{bw + 14}" height="{H - 50}" fill="transparent"/>'
                f'<path d="M{x},{H - 30} V{y + 4} q0,-4 4,-4 H{x + bw - 4} q4,0 4,4 V{H - 30} Z" class="fill"/>'
                f'<text x="{x + bw / 2}" y="{y - 6}" class="val">{100 * hist[b] / N:.1f}%</text>'
                f'<text x="{x + bw / 2}" y="{H - 12}" class="tick">bit {b}</text></g>')
BARS = (f'<svg viewBox="0 0 {W} {H}" width="{W}" class="chart" role="img" aria-label="Share of bytes by flipped bit">'
        f'<line x1="{pad}" x2="{W - 8}" y1="{H - 30}" y2="{H - 30}" class="axis"/>' + ''.join(bars) + '</svg>')
HIST_TABLE = ''.join(f'<td class="num">{hist[b]}</td>' for b in range(8))

# Markov ratio table (diverging tint around 1.0)
def tint(r):
    if r >= 1: a = min(1, (r - 1) / 0.9); return f'background:rgba(36,125,224,{0.08 + 0.5 * a:.2f})'
    a = min(1, (1 - r) / 0.75); return f'background:rgba(236,70,71,{0.08 + 0.5 * a:.2f})'
mk_rows = []
for a in range(8):
    cells = ''.join(f'<td class="num" style="{tint(r)}" title="bit {a} then bit {b}: {kt["markov_counts"][a][b]} times, {r:.2f}× the rate expected if independent">{r:.2f}</td>'
                    for b, r in enumerate(kt['markov_ratio'][a]))
    mk_rows.append(f'<tr><th>bit {a} →</th>{cells}</tr>')
MARKOV = '\n'.join(mk_rows)

dep = kt['dependence']
dep_plain0 = dep['plain lag 0']

DATA = {
    'cipher': cb.hex(), 'plain': plain, 'key': key, 'cp': CP, 'train': train,
    'hist': hist, 'post': 'https://www.reddit.com/r/ciphers/comments/1yatt4j/my_own_encrypted_text/',
}
data_js = json.dumps(DATA, ensure_ascii=False).replace('</', '<\\/')

beam_excerpt = ''
bf = P('work', 'beam_full.txt')
if os.path.exists(bf):
    lines = open(bf, 'rb').read().decode('utf-8', 'replace').replace('\r', '').split('\n')
    beam_excerpt = html.escape('\n'.join(lines[:24]))

T = open(P('report_template.html'), encoding='utf-8').read()
for k, v in {
    '__EX_TABLE__': EX_TABLE, '__TOP_TABLE__': TOP_TABLE, '__DIFF_TABLE__': DIFF_TABLE, '__BARS__': BARS,
    '__HIST_TABLE__': HIST_TABLE, '__MARKOV__': MARKOV, '__BEAM__': beam_excerpt,
    '__NBYTES__': f'{len(cb):,}', '__NLINES__': str(plain.count('\n') + 1),
    '__NCHARS__': f'{len(plain.replace(chr(13), "").replace(chr(10), "")):,}',
    '__ESC__': str(sum(sol['escapes_removed'].values())), '__NUL__': str(sol['nul_shown_as_space']),
    '__LONGREP__': str(kt['longest_repeat']), '__LONGREP_SIM__': str(max(kt['longest_repeat_sims'])),
    '__LONGREP_WHERE__': f'{kt["longest_repeat_where"][0]} and {kt["longest_repeat_where"][1]}',
    '__XENT0__': f'{kt["xent_by_order"][0]:.2f}', '__XENT1__': f'{kt["xent_by_order"][1]:.2f}',
    '__PER__': f'{kt["period_best"][0][0]:.2f}', '__DEP0__': f'{dep_plain0[0]:.3f}', '__DEP0S__': f'{dep_plain0[1]:.3f}',
    '__DATA__': data_js,
}.items():
    T = T.replace(k, v)
assert '__' not in re.sub(r'__proto__', '', T.split('<script>')[0]), re.findall(r'__[A-Z0-9_]+__', T)
open(P('index.html'), 'w', encoding='utf-8').write(T)
print('index.html', len(T))
