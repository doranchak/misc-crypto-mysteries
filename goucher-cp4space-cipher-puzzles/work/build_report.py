"""Build index.html for the 71 cp4space cipher puzzles from results/*.json, src/ and img/."""
import json, os, re, html, glob
B = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
J = lambda p: json.load(open(os.path.join(B, p)))
inv = {e['n']: e for e in J('results/inventory.json')}
st = {int(k): v for k, v in J('results/status.json').items()}
hon = {int(k): v for k, v in J('results/honor_roll.json').items()}
E = html.escape

# ---- notes for puzzles that are not solved here (what is known / what was tried) ----
NOTES = {
 8: "Aaronsonian honeycomb: two layers are solved (see Method): the decoy cycle, and the border message THE RED AND THE GREEN BEES FOLLOW, which turns the 51 ants into bees that each look at a bee of another colour. The third layer is open. The 9 blue bees that lead follower chains match the 9 letters of <code>_____fera</code> (cipher 30), which may be a coincidence. Tried and failed: blue bees&rsquo; line-of-sight letters in several orders, letters crossed by the follow rays, waggle-dance vectors (heading &times; follower count), shifts by follower count or by colour (all 26<sup>3</sup>), colour+heading as 36 symbols, lines along the three axes, spirals, keys BRG/BEES/REDGREEN. No decryption has produced <i>mellifera</i>, so it was not tested.",
 46: "Hellenic Angler Leviathan: a 53-digit number with a leading +. n = 2&middot;11&middot;73&middot;151&middot;4363&middot;1740035328799&middot;21322827661011818839128418894793. The title reads well as the Fischer&ndash;Griess Monster (Hellenic &asymp; Greece/Griess, angler = Fischer, Leviathan = Monster), and Goucher posted about the Leech lattice and Mathieu groups in September 2013; HAL &rarr; IBM (+1) is the other reading. Tried and failed: base conversions 20&ndash;40 (with offsets, digit shifts, reversal), n &plusmn; |M|, |M| mod n, n + k|M| for k &lt; 200&nbsp;000 in base 26/27, digit-wise sums with |M|, j-function coefficients, factoradic, bases 24, 153, 744, 2001, 9000, 196883, 196884, T9 and IBM zoned decimal, EBCDIC, phone codes, and the digit string in the first 200&nbsp;000 digits of 13 constants.",
 47: "Plughole: 398 nine-bit values (0&ndash;509; 510 and 511 never occur; 211 distinct; IoC 1.90 on 512 symbols) plus a photo of a basin whose overflow hole is labelled (10<sup>6</sup>&minus;1)/7 = 142857. Values cluster near multiples of 32. The photo was taken 2013-09-30, the day of Kevin Buzzard&rsquo;s Royal Society lecture &ldquo;Solving equations using geometry&rdquo;. Tried and failed: multiply/divide/XOR by 7, 9, 142857, 999999 and others mod 2<sup>N</sup> and 2<sup>N</sup>&minus;1, chaining (difference, XOR, lags), affine homophonic maps, elliptic-curve fits on consecutive pairs, necklace classes, 3&times;3 Life and sandpile readings, 2-D plots for widths 2&ndash;128, bit images.",
 51: "Wild bee chase: the chain is solved to its third step (see Method). The next file, <code>lamina.png</code>, is 404 on the blog and on cp4space.files.wordpress.com and was never captured by the Wayback Machine, so the chain stops there.",
 60: "Book cipher with an unknown source. The repeats fix the plaintext as WELL DONE FOR DECIPHERING THIS MESSAGE. THE PASSWORD IS ??RSI??, and give 33 letter constraints on the first 43 source words (w1 THE, w2 ?E?ED, w3 ??E????N, w4 O, w5 H, w6 M, w7 WO, w8 A, w9 ?????C, w10 ???L, w12 PA??S, w13 ?SP?????G, w16 S??SI &hellip;; <code>work/c60_bookcipher.py</code>). Words 1&ndash;3 are most likely THE VEXED QUESTION, and words 4&ndash;10 fit only OF HER/HIS MAJESTY&rsquo;S WORKS AND PUBLIC BUILDINGS in all of Project Gutenberg and English Wikipedia, which would make the password ?ARSI?? with a doubled last letter. Scanned without success, including near misses with 17 or more of the 33 constraints: the 61k-book Gutenberg dump, Wikipedia 2023, all cp4space posts and comments, about 50 Wikipedia articles as of March 2014, the KJV. Next lead: a Victorian parliamentary or Office of Works text, e.g. Hansard.",
 63: "Sudoku III: the post was removed. It was never captured: the solved-cipher-63 page dates from 2014-04-01, but the Recent Posts widget in Wayback captures of 04-02, 04-05 and 04-08 and the site feeds of 04-09 and 04-13 never list it, and REST post IDs 3098&ndash;3110 return 404. On 2014-04-03 Scott Walker asked on the Season III page whether it had been posted, as the link did not work. Its solvers are still on the honor roll.",
 68: "Conjugation: the QR code points to <code>http://pentadecathlon.com/lifeNews/2014/05/cipher68/summerhouse.jpg</code>, which returns HTTP 500 and was never captured by the Wayback Machine (CDX searched 2026-12-26). The last stage (a 7-letter password: 26<sup>7</sup> = 8&nbsp;031&nbsp;810&nbsp;176) needs that image.",
}
SHORT = {  # one-line method for the overview table
 1: 'jigsaw assembly + JIGCYPHER-keyed Greek alphabet', 2: 'maze shortest path + affine cipher', 3: 'boustrophedon chess pieces, 6&times;6 biliteral',
 4: 'shifts = decimal digits of &pi;', 5: 'period-2 Vigen&egrave;re JZ + Hilbert curve', 7: 'RSA mod F10, G&ouml;del number',
 9: 'E-less lipogram, simple substitution', 10: 'Fredkin parity rule, 63 more generations', 11: 'MIDI notes DEFACED CABBAGE, variant Beaufort',
 12: 'knot types as homophones', 13: 'Noah John Rondeau&rsquo;s stroke cipher', 14: 'Morse XOR Thue&ndash;Morse',
 15: 'cards, inverse faro, ROT13', 16: 'turtle-path turns in ternary', 17: 'LSB stego, Symbol font, Atbash', 18: 'gear machine, 1729 positions',
 19: 'ternary Golay code', 20: 'Ulam spiral bits, UTF-8',
 21: 'Sudoku digits + Hamiltonian cycle', 22: 'base (i&minus;1) twindragon order', 23: 'over/under at prime crossings', 24: 'ADFGVX, key CAMBRIDGE, row-wise column reorder', 25: 'atomic numbers &rarr; element symbols',
 26: 'shift = spaces before the letter', 27: 'golden-angle seed spiral as ASCII bits', 28: 'shifts = continued fraction of &pi;', 29: 'i&sup3; mod 257 transposition',
 30: 'letters of earlier passwords', 31: 'mod-10 Vigen&egrave;re + straddling checkerboard',
 32: 'block reversal + ciphertext autokey', 33: 'sliding-block solution, empty-cell sums', 34: 'ISBN product &rarr; KJV Genesis book cipher',
 35: 'adjacency-matrix band = 45&deg; pixel text', 36: 'Brainfuck', 37: 'hex-cluster colour counts, homophonic', 38: 'constellation word search + Vigen&egrave;re', 39: 'Mandelbrot zoom centres spell e',
 40: 'triangle centres as letters', 41: 'Life oscillator phases + Caesar', 42: 'cube-face Sudoku, distance-mark cycle',
 43: 'palindromic spectrum, FFT &rarr; ASCII', 44: 'Huffman code words', 45: 'Petersen-graph orbits, substitution', 48: 'ring gap angles', 49: 'undo Arnold cat map (shears mod 257)',
 50: 'ROT13 + alt/az &rarr; star', 52: 'Babylonian numerals &rarr; The Pentagon', 53: 'blue channel at even pixels', 54: 'Rock/Paper/Scissors &rarr; xkcd 167',
 55: 'substitution; key = alphabet keyword', 56: 'Langton&rsquo;s ant run backwards', 58: 'substitution (question)', 59: '&plusmn;1 shifts by the Fibonacci word',
 61: 'XOR Erd&#337;s discrepancy sequence', 62: 'running-sum autokey written backwards (first solution)', 64: "Beverley's knight's tour", 65: 'QR code hidden in the magic square', 66: 'MD5 lookup',
 67: 'compass letters through a digit grid, 4th power', 69: 'Platonic solids, base 5', 70: '35-step Scrabble-board chain', 71: "Rubik's cube moves",
 6: 'Rickard&rsquo;s tree-projection cycle on the cube = Vigen&egrave;re key', 8: 'decoy (BEE) + border message; bee layer open', 51: 'Linear B &rarr; Wikipedia; next file lost',
 57: 'flag initials, decimation by 9 (an involution mod 40)', 68: 'QR code from odd shades (last stage offline)',
}

def body_excerpt(n, maxlen=260):
    p = os.path.join(B, f'src/puzzles/{n:02d}.txt')
    if not os.path.exists(p):
        return ''
    t = open(p).read().split('=== COMMENTS', 1)[0].split('\n')[4:]
    t = ' '.join(x for x in t if x.strip() and not x.startswith('[IMG'))
    t = re.sub(r'\[https?://[^\]]*\]', '', t)
    t = re.sub(r'\s+', ' ', t).strip()
    return t if len(t) <= maxlen else t[:maxlen].rsplit(' ', 1)[0] + ' &hellip;'

def first_names(s, k=3):
    s = re.sub(r'^\s*Solved\s+(independently\s+)?by\s+', '', s)
    names = re.split(r',\s*|\s+and\s+', s)
    names = [re.sub(r'^(collaboratively|independently|then later|later|eventually|\(dubiously\)|legitimately)\s+(by\s+)?', '', x).strip(" ‘’'`") for x in names]
    names = [x for x in names if x and len(x) < 40]
    return ', '.join(names[:k]) + (' &hellip;' if len(names) > k else '')

def read_plain(n, v):
    p = v.get('plain')
    if not p or not os.path.exists(os.path.join(B, p)):
        return ''
    return open(os.path.join(B, p), errors='replace').read().strip()

def imgs(n):
    out = []
    for f in sorted(glob.glob(os.path.join(B, f'src/cp4space/img/{n:02d}_*'))):
        rel = os.path.relpath(f, B)
        full = os.path.join(B, 'src/cp4space/full', os.path.basename(f))
        link = os.path.relpath(full, B) if os.path.exists(full) else rel
        out.append(f'<a href="{E(link)}"><img loading="lazy" src="{E(rel)}" alt="Cipher {n} image {E(os.path.basename(f))}"></a>')
    return out

# ---- Hilbert-curve visualizer data for cipher 5 ----
def hilbert_data():
    rows = open(os.path.join(B, 'src/ct/05.txt')).read().split()
    A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    sh = {(0, 0): 9, (0, 1): 25, (1, 0): 25, (1, 1): 9}
    def dec(table):
        return [''.join('.' if rows[r][c] == '.' else A[(ord(rows[r][c]) - 65 - table[(r % 2, c % 2)]) % 26] for c in range(16)) for r in range(16)]
    def d2xy(n, d):
        x = y = 0; s = 1; t = d
        while s < n:
            rx = 1 & (t // 2); ry = 1 & (t ^ rx)
            if ry == 0:
                if rx == 1: x, y = s - 1 - x, s - 1 - y
                x, y = y, x
            x += s * rx; y += s * ry; t //= 4; s *= 2
        return x, y
    path = [d2xy(16, d) for d in range(256)]
    target = open(os.path.join(B, 'results/05_plain.txt')).read().strip()
    import itertools
    for a, b in itertools.product(range(26), repeat=2):
        for table in ({(0, 0): a, (1, 1): a, (0, 1): b, (1, 0): b}, {(0, 0): a, (0, 1): a, (1, 0): b, (1, 1): b}, {(0, 0): a, (1, 0): a, (0, 1): b, (1, 1): b}):
            G = dec(table)
            for flip in range(8):
                def tr(x, y):
                    if flip & 1: x = 15 - x
                    if flip & 2: y = 15 - y
                    if flip & 4: x, y = y, x
                    return x, y
                for rev in (0, 1):
                    p = path[::-1] if rev else path
                    pts = [tr(x, y) for x, y in p]
                    s = ''.join(G[y][x] for x, y in pts)
                    if s == target:
                        keymap = {f'{k[0]}{k[1]}': A[v] for k, v in table.items()}
                        return {'ct': rows, 'pt': G, 'path': pts, 'key': keymap}
    raise SystemExit('cipher 5 visualizer: no orientation reproduces results/05_plain.txt')

HV = hilbert_data()

def pi_streams():
    import mpmath
    mpmath.mp.dps = 1100
    dig = mpmath.nstr(mpmath.pi, 1001, strip_zeros=False).replace('.', '')[:1000]
    x = mpmath.pi; cf = []
    for _ in range(300):
        a = int(mpmath.floor(x)); cf.append(a); x = 1 / (x - a)
    return dig, cf
PIDIG, PICF = pi_streams()

# ---- assemble ----
nums = list(range(1, 72))
solved = [n for n in nums if st.get(n, {}).get('status') == 'solved']
partly = [n for n in nums if st.get(n, {}).get('status') == 'partly']
olog = J('results/oracle_log.json')
confirmed = [n for n in solved if any(e[1] for e in olog.get(str(n), []))]
attempted = [n for n in nums if n not in st and NOTES.get(n, '') and 'not attempted' not in NOTES[n].lower() and n != 63]

def status_of(n):
    if n in st:
        return st[n]['status']
    if n in attempted:
        return 'unsolved'
    return 'not attempted' if n != 63 else 'unavailable'

rows_html = []
for n in nums:
    e = inv.get(n, {})
    title = e.get('title', hon.get(n, {}).get('title', ''))
    date = e.get('date', '')[:10] or '2014-04'
    s = status_of(n)
    pw = st.get(n, {}).get('password') or ''
    meth = SHORT.get(n, '')
    rows_html.append(f'<tr class="s-{s.replace(" ", "-")}"><td>{n}</td><td><a href="#c{n}">{E(title)}</a></td><td>{date}</td>'
                     f'<td><span class="tag t-{s.replace(" ", "-")}">{s}</span></td><td><code>{E(pw)}</code></td><td>{meth}</td>'
                     f'<td>{first_names(hon.get(n, {}).get("solvers", ""))}</td></tr>')

secs = []
for n in nums:
    e = inv.get(n, {})
    title = e.get('title', hon.get(n, {}).get('title', ''))
    url = e.get('url', '')
    date = e.get('date', '')[:10]
    s = status_of(n)
    h = [f'<section id="c{n}" class="puz"><h3>Cipher {n}: {E(title)} <span class="tag t-{s.replace(" ", "-")}">{s}</span></h3>']
    meta = []
    if url: meta.append(f'<a href="{E(url)}">original post</a>, {date}')
    else: meta.append('post removed from the blog (404)')
    if n in hon:
        meta.append(f'honor-roll title &ldquo;{E(hon[n]["title"])}&rdquo;')
    meta.append(f'<a href="src/puzzles/{n:02d}.txt">post text + comments</a>' if os.path.exists(os.path.join(B, f'src/puzzles/{n:02d}.txt')) else '')
    if os.path.exists(os.path.join(B, f'src/ct/{n:02d}.txt')):
        meta.append(f'<a href="src/ct/{n:02d}.txt">transcribed ciphertext</a>')
    h.append('<p class="meta">' + ' &middot; '.join(m for m in meta if m) + '</p>')
    ex = body_excerpt(n)
    if ex:
        h.append(f'<blockquote>{ex}</blockquote>')
    im = imgs(n)
    if im:
        h.append('<div class="imgs">' + ''.join(im) + '</div>')
    ctp = os.path.join(B, f'src/ct/{n:02d}.txt')
    if os.path.exists(ctp):
        ct = open(ctp, errors='replace').read().rstrip()
        if len(ct) > 1600:
            ct = ct[:1600] + '\n[... truncated here; full text in src/ct/%02d.txt]' % n
        h.append(f'<details><summary>Ciphertext ({len(open(ctp, errors="replace").read().strip())} chars)</summary><pre>{E(ct)}</pre></details>')
    if n in st:
        v = st[n]
        if v.get('password'):
            h.append(f'<p><b>Password:</b> <code class="pw">{E(v["password"])}</code> (confirmed: the blog accepts it for the solvers\' area of this cipher)</p>')
        elif v.get('status') == 'solved' and n <= 3:
            h.append('<p><b>Password:</b> none: ciphers 1&ndash;3 predate the solvers\' area (the plaintexts of 1 and 3 ask solvers to e-mail Goucher instead).</p>')
        h.append(f'<p><b>Method:</b> {E(v["method"])}</p>')
        if v.get('credit_extra'):
            h.append(f'<p><b>Credit:</b> {E(v["credit_extra"])}</p>')
        pt = read_plain(n, v)
        if pt:
            ptx = pt if len(pt) <= 700 else pt[:700] + ' [...]'
            h.append(f'<p><b>Plaintext</b> (<a href="{E(v["plain"])}">file</a>):</p><pre class="pt">{E(ptx)}</pre>')
        if v.get('image'):
            h.append(f'<div class="imgs"><a href="{E(v["image"])}"><img loading="lazy" src="{E(v["image"])}" alt="Cipher {n} result image"></a></div>')
        if v.get('script'):
            h.append(f'<p class="meta">Script: <code>{E(v["script"])}</code></p>')
    if n in NOTES:
        h.append(f'<p><b>Notes:</b> {NOTES[n]}</p>')
    if n in hon:
        h.append(f'<p class="meta"><b>Solved in 2012&ndash;14 by</b> (Goucher\'s honor roll, in order): {E(re.sub(r"^Solved ", "", hon[n]["solvers"]))}</p>')
    h.append('<p class="top"><a href="#overview">&uarr; overview</a></p></section>')
    secs.append('\n'.join(h))

tpl = open(os.path.join(B, 'work/report_template.html')).read()
out = (tpl.replace('%%ROWS%%', '\n'.join(rows_html))
          .replace('%%SECTIONS%%', '\n'.join(secs))
          .replace('%%NSOLVED%%', str(len(solved)))
          .replace('%%NPARTLY%%', str(len(partly)))
          .replace('%%NATT%%', str(len(attempted)))
          .replace('%%NCONF%%', str(len(confirmed)))
          .replace('%%PARTLYLIST%%', ', '.join(map(str, partly)))
          .replace('%%SOLVEDLIST%%', ', '.join(map(str, solved)))
          .replace('%%NCHECKS%%', str(sum(len(v) for v in olog.values())))
          .replace('%%NOK%%', str(sum(1 for v in olog.values() for e in v if e[1])))
          .replace('%%HV%%', json.dumps(HV))
          .replace('%%PIDIG%%', PIDIG).replace('%%PICF%%', ','.join(map(str, PICF)))
          .replace('%%CT29%%', json.dumps(open(os.path.join(B, 'src/ct/29.txt')).read().rstrip('\n')))
          .replace('%%CT36%%', json.dumps(open(os.path.join(B, 'src/ct/36.txt')).read()))
          .replace('%%CT04%%', json.dumps(open(os.path.join(B, 'src/ct/04.txt')).read()))
          .replace('%%TOCPUZ%%', ' '.join(f'<a href="#c{n}" class="{"ok" if n in solved else ""}">{n}</a>' for n in nums)))
open(os.path.join(B, 'index.html'), 'w').write(out)
print('solved', len(solved), 'partly', len(partly), 'attempted-unsolved', len(attempted), 'bytes', len(out))
