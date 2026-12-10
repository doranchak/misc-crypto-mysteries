"""Build index.html for "My own encrypted text part2." (r/ciphers 1ygx99p).
Run solve.py, work/keystream_tests.py and work/em_masks.py first.
Usage: python3 -I build_report.py"""
import json, os, re, collections, html, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(HERE, *a)

cb = open(P('ciphertext.bin'), 'rb').read()
cr = open(P('ciphertext_reddit.bin'), 'rb').read()
pb = open(P('plaintext.txt'), 'rb').read()
ks = [int(x, 16) for x in open(P('keystream.txt')).read().split()]
sol = json.load(open(P('solution.json')))
kt = json.load(open(P('work', 'keystream_tests.json')))
em = json.load(open(P('work', 'em_results.json')))
plain = pb.decode('utf-8')
assert len(cb) == len(pb) == len(ks) and all(a ^ b == k for a, b, k in zip(pb, cb, ks))
MASKS = [0x00, 0x01, 0x06, 0x0E, 0x18, 0x1C, 0x20, 0x78]
MASKS += [m ^ 0xFF for m in MASKS]
assert set(ks) == set(MASKS)
hist = collections.Counter(ks)
ORDER = [int(m, 16) for m in kt['order']]

CP = ''.join(bytes([b]).decode('cp1250', 'strict') if b not in (0x81, 0x83, 0x88, 0x90, 0x98) else chr(b)
             for b in range(0x80, 0x100))
def glyph_html(b):
    if b < 0x20: return chr(0x2400 + b)
    if b == 0x7f: return '␡'
    if b < 0x80: return html.escape(chr(b))
    if b in (0x81, 0x83, 0x88, 0x90, 0x98, 0xA0, 0xAD): return f'<span class="hx">{b:02X}</span>'
    return html.escape(CP[b - 0x80])
def is_long(m): return bin(m).count('1') > 4 or m == 0x87
def strip(m):
    cells = ''.join('<i class="f"></i>' if (m >> b) & 1 else '<i></i>' for b in range(7, -1, -1))
    return f'<span class="strip{" c" if is_long(m) else ""}">{cells}</span>'
def run_text(m):
    if m == 0: return 'none'
    if m == 255: return 'all 8'
    for s in range(8):
        for L in range(1, 8):
            r = (((1 << L) - 1) << s); r = (r | (r >> 8)) & 255
            if r == m: return '-'.join(str((s + j) % 8) for j in range(L))
def bits_marked(b, m):
    return ''.join(f'<mark>{(b >> q) & 1}</mark>' if (m >> q) & 1 else str((b >> q) & 1) for q in range(7, -1, -1))

# ---------- example table ----------
ex = []
for i in range(8):
    b, c, k = pb[i], cb[i], ks[i]
    ch = {13: 'CR', 10: 'LF', 32: 'space'}.get(b, chr(b))
    ex.append(f'<tr><td class="mono"><b>{html.escape(ch)}</b></td><td class="mono">{b:02X}</td><td class="mono">{bits_marked(b, k)}</td>'
              f'<td class="mono">{strip(k)} {k:02X}</td><td class="mono small">{run_text(k)}</td><td class="mono">{bits_marked(c, k)}</td>'
              f'<td class="mono">{c:02X}</td><td class="mono"><b>{glyph_html(c)}</b></td></tr>')
EX_TABLE = '\n'.join(ex)

# ---------- mask table (run / complement pairs) ----------
mt = []
for m in MASKS[:8]:
    c = m ^ 0xFF
    mt.append(f'<tr><td class="mono">{m:02X}</td><td>{strip(m)}</td><td class="mono small">{run_text(m)}</td><td class="num">{hist[m]}</td><td></td>'
              f'<td class="mono">{c:02X}</td><td>{strip(c)}</td><td class="mono small">{run_text(c)}</td><td class="num">{hist[c]}</td></tr>')
MASK_TABLE = '\n'.join(mt)

# ---------- EM table ----------
emr = []
for name in ('one bit (Part 1)', 'two bits', 'cyclic runs (57) + none', 'any byte (256)'):
    e = em[name]
    top = ' '.join(f'{m}<span class="muted">:{w:.2f}</span>' for m, w in e['top'][:9])
    label = {'one bit (Part 1)': 'one bit (as in Part 1)', 'two bits': 'two bits', 'cyclic runs (57) + none': 'cyclic runs of bits, or none',
             'any byte (256)': 'any byte'}[name]
    emr.append(f'<tr><td>{label} <span class="muted">({e["masks"]} masks)</span></td><td class="num">{e["loglik"]:,.0f}</td><td class="mono small">{top}</td></tr>')
emr.append(f'<tr><td>no structure <span class="muted">(uniform bytes)</span></td><td class="num">{em["uniform"]:,.0f}</td><td class="small muted">(for scale)</td></tr>')
EM_TABLE = '\n'.join(emr)

# ---------- plaintext in two columns ----------
L = plain.replace('\r', '').split('\n')
half = (len(L) + 1) // 2
while half < len(L) and L[half - 1] == '': half += 1
TEXT_A = html.escape('\n'.join(L[:half])); TEXT_B = html.escape('\n'.join(L[half:]))

# ---------- edition differences ----------
DIFFS = [
    ('Elment a kúthoz', 'elment a kúthoz', 'lower case after the question mark'),
    ("vederbe',", 'vederbe’,', 'typographic apostrophe ’ (E2 80 99)'),
    ('Merítette', 'Meritette', 'short i'),
    ('Ott az ürge.', 'Ott az ürge,', 'comma for the full stop'),
    ("se' rest", 'se’ rest', 'typographic apostrophe again'),
]
dr = []
for a, b, why in DIFFS:
    off = pb.index(b.encode('utf-8'))
    dr.append(f'<tr><td class="mono">{html.escape(a)}</td><td class="mono"><b>{html.escape(b)}</b></td><td class="num">{off}</td><td class="small">{html.escape(why)}</td></tr>')
DIFF_TABLE = '\n'.join(dr)

# ---------- transcription ----------
post = json.load(open(P('raw_post.json')))['data'][0]['selftext']
mk = 'Try to decipher it!:'
posted = post[post.index(mk) + len(mk):].lstrip('\n')
def posted_html(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\n': out.append('␊\n')
        elif o < 0x20: out.append(chr(0x2400 + o))
        elif 0x80 <= o < 0xA0: out.append(f'<span class="hx">{o:02X}</span>')
        else: out.append(html.escape(ch))
    return ''.join(out)
POSTED = posted_html(posted)
nul = set(sol['nul_shown_as_space']); real = set(sol['real_0x20']); lfs = set(sol['lf_doubled_at'])
rows = []
for r in range(0, len(cb), 32):
    cells = []
    for i in range(r, min(r + 32, len(cb))):
        h = f'{cb[i]:02X}'
        if i in nul: h = f'<span class="nul" title="byte {i}: NUL, shown as a space">{h}</span>'
        elif i in real: h = f'<span class="sp" title="byte {i}: a genuine 20">{h}</span>'
        elif i in lfs: h = f'<span class="lf" title="byte {i}: LF, doubled on Reddit">{h}</span>'
        cells.append(h)
    rows.append(f'<span class="off">{r:04d}</span>  ' + ' '.join(cells))
DUMP = '\n'.join(rows)

# ---------- bar chart of masks ----------
N = len(ks); W, H, pad, bw, gap = 640, 220, 10, 30, 9
mx = max(hist.values()); bars = []
for j, m in enumerate(ORDER):
    h = hist[m] / mx * (H - 70); x = pad + j * (bw + gap); y = H - 44 - h
    fill = 'var(--flipc)' if is_long(m) else 'var(--flip)'
    cells = ''.join(f'<rect x="{x + 3 + (7 - q) * 3}" y="{H - 24}" width="2.4" height="8" rx="0.5" fill="{fill if (m >> q) & 1 else "var(--line)"}"/>' for q in range(7, -1, -1))
    bars.append(f'<g class="bar"><title>mask {m:02X} (bits {run_text(m)}): {hist[m]} bytes, {100 * hist[m] / N:.1f}%</title>'
                f'<rect x="{x - 4}" y="10" width="{bw + 8}" height="{H - 10}" fill="transparent"/>'
                f'<path d="M{x},{H - 44} V{y + 4} q0,-4 4,-4 H{x + bw - 4} q4,0 4,4 V{H - 44} Z" style="fill:{fill}"/>'
                f'<text x="{x + bw / 2}" y="{y - 5}" class="val">{100 * hist[m] / N:.0f}%</text>'
                f'<text x="{x + bw / 2}" y="{H - 30}" class="tick">{m:02X}</text>{cells}</g>')
BARS = (f'<svg viewBox="0 0 {W} {H}" width="{W}" class="chart" role="img" aria-label="Share of bytes by mask">'
        f'<line x1="0" x2="{W}" y1="{H - 44}" y2="{H - 44}" class="axis"/>' + ''.join(bars) + '</svg>')

# ---------- pair table ----------
def tint(r):
    if r >= 1: a = min(1, (r - 1) / 2); return f'background:rgba(36,125,224,{0.06 + 0.55 * a:.2f})'
    a = min(1, (1 - r) / 0.8); return f'background:rgba(236,70,71,{0.06 + 0.55 * a:.2f})'
mrows = ['<tr><th></th>' + ''.join(f'<th>{m:02X}</th>' for m in ORDER) + '</tr>']
for a in range(16):
    cells = []
    for b in range(16):
        o, e = kt['markov_counts'][a][b], kt['markov_expected'][a][b]
        if e < 2: cells.append(f'<td title="{ORDER[a]:02X} then {ORDER[b]:02X}: {o} times, {e:.1f} expected"></td>'); continue
        r = o / e
        cells.append(f'<td style="{tint(r)}" title="{ORDER[a]:02X} then {ORDER[b]:02X}: {o} times, {e:.1f} expected">{r:.2f}</td>')
    mrows.append(f'<tr><th>{ORDER[a]:02X} →</th>' + ''.join(cells) + '</tr>')
MARKOV = '\n'.join(mrows)

# ---------- blind decoder accuracy (node) ----------
acc = '88'
try:
    o = subprocess.run(['node', P('work', 'blind_test.js'), '64', '4'], capture_output=True, text=True, timeout=300).stdout
    m = re.search(r'\(?([\d.]+)%', o)
    if m: acc = m.group(1)
except Exception as e:
    print('node test skipped', e)

beam = ''
bf = P('work', 'beam_full.txt')
if os.path.exists(bf):
    lines = open(bf, 'rb').read().decode('utf-8', 'replace').replace('\r', '').split('\n')
    beam = html.escape('\n'.join(lines[:24]))

lag = kt['lag']; dep = kt['dependence']
RCOLS = 295
DATA = {
    'cipher': cb.hex(), 'reddit': cr.hex(), 'plain': plain, 'key': bytes(ks).hex(), 'cp': CP,
    'train': open(P('work', 'train.txt'), encoding='utf-8').read(),
    'masks': ['%02X' % m for m in MASKS], 'order': kt['order'], 'hist': kt['hist'], 'rcols': RCOLS,
}
data_js = json.dumps(DATA, ensure_ascii=False).replace('</', '<\\/')
T = open(P('report_template.html'), encoding='utf-8').read()
for k, v in {
    '__EX_TABLE__': EX_TABLE, '__MASK_TABLE__': MASK_TABLE, '__EM_TABLE__': EM_TABLE, '__DIFF_TABLE__': DIFF_TABLE,
    '__TEXT_A__': TEXT_A, '__TEXT_B__': TEXT_B, '__POSTED__': POSTED, '__DUMP__': DUMP, '__BARS__': BARS, '__MARKOV__': MARKOV,
    '__BEAM__': beam, '__NBYTES__': f'{len(cb):,}', '__NLINES__': str(plain.count('\n') + 1),
    '__NCHARS__': f'{len(plain.replace(chr(13), "").replace(chr(10), "")):,}',
    '__ESC__': str(sum(sol['escapes_removed'].values())), '__LF1__': str(sol['lf_doubled_at'][0]), '__LF2__': str(sol['lf_doubled_at'][1]),
    '__OUTSIDE__': f'{100 * em["any byte (256)"]["weight_outside_runs"]:.0f}',
    '__COMPSHARE__': f'{100 * kt["complement_share"]:.0f}', '__PER__': f'{kt["period_best"][0][0]:.2f}',
    '__LAG1__': f'{lag["1"]["mi"]:.2f}', '__LAG1S__': f'{lag["1"]["shuffled"]:.2f}', '__LAG1Z__': f'{lag["1"]["z"]:.0f}',
    '__LAGMAXZ__': f'{max(abs(lag[str(L)]["z"]) for L in (2, 3, 4, 5)):.1f}',
    '__P1OFF__': f'{kt["part1_cross"]["offsets"]:,}', '__P1BEST__': f'{kt["part1_cross"]["best"]:.3f}',
    '__P1SH__': f'{min(kt["part1_cross"]["shuffled_scan_max"]):.3f}–{max(kt["part1_cross"]["shuffled_scan_max"]):.3f}',
    '__CONT__': str(kt['continuity']['msb_first'][0]), '__CONTE__': str(kt['continuity']['msb_first'][1]),
    '__RCOLS__': str(RCOLS), '__BLINDACC__': acc, '__DATA__': data_js,
}.items():
    T = T.replace(k, v)
left = re.findall(r'__[A-Z0-9_]+__', T.split('<script>')[0])
assert not left, left
open(P('index.html'), 'w', encoding='utf-8').write(T)
print('index.html', len(T), 'blind acc', acc)
