"""Build ../index.html (self-contained report) from the solver results.
Run from anywhere: /opt/homebrew/bin/python3.11 work/build_report.py"""
import os, sys, json, html, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kryptos_ctf import (KA, ct, solve_all, q3_dec, col_dec, spiral_dec, spiral_path, hill_dec, hill_matrix,
                         mat_inv3, key_order, encrypt, DEC)
from spaced import SPACED

ROOT = os.path.join(HERE, '..')
pt, S, chain = solve_all()
CT = {i: ct(i) for i in range(1, 11)}
for i in range(1, 11):
    assert encrypt(pt[i], S[i] if i < 10 else chain) == CT[i]

def ic(s):
    c = collections.Counter(s); n = len(s)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))
def per_ic(s, p): return sum(ic(s[k::p]) for k in range(p) if len(s[k::p]) > 1) / p * 26

PERIODS = {i: [round(per_ic(CT[i], p), 3) for p in range(1, 61)] for i in range(1, 11)}
MARK = {1: [10], 3: [40], 4: [45], 6: [6]}

first = json.load(open(os.path.join(ROOT, 'data', 'first-solves.json')))['firstSolves']
attempts = {i: json.load(open(os.path.join(ROOT, 'data', f'leaderboard_pk{i}.json'))).get('totalAttempts') for i in range(1, 11)}

# layer specs for JS (PK5's running key is the PK4 plaintext)
def jslayers(layers):
    return [[t, k] for t, k in layers]
SYS = {i: jslayers(S[i]) for i in range(1, 10)}

# PK10 chain steps (decryption direction)
steps = []; s = CT[10]
for t, k in reversed(chain):
    s = DEC[t](s, k)
    steps.append({'t': t, 'k': ('PK4 plaintext (running key)' if (t == 'Q' and len(k) > 30) else str(k)), 'ic': round(ic(s) * 26, 3), 'head': s[:48]})

# PK9 spiral order grid (which ciphertext-of-the-spiral index sits in each cell)
path = spiral_path(12, 12)
spiral_grid = [[0] * 12 for _ in range(12)]
for n_, (r, c) in enumerate(path): spiral_grid[r][c] = n_ + 1

# PK6 blind alignment evidence
portal_rel = [(KA.index(k) - KA.index('P')) % 26 for k in 'PORTAL']

# Hill matrices
K7 = hill_matrix('ALCHEMIST'); K7i = mat_inv3(K7)

DATA = {
    'KA': KA, 'CT': {str(i): CT[i] for i in CT}, 'PT': {str(i): pt[i] for i in pt}, 'SP': {str(i): SPACED[i] for i in SPACED},
    'SYS': {str(i): SYS[i] for i in SYS}, 'PER': {str(i): PERIODS[i] for i in PERIODS}, 'MARK': {str(i): MARK.get(i, []) for i in range(1, 11)},
}

def esc(x): return html.escape(str(x))
def grp(s, n=5):
    return ' '.join(s[i:i + n] for i in range(0, len(s), n))

LAYER_TXT = {
    1: 'Quagmire III, key <b>PROVENANCE</b>',
    2: 'Columnar transposition, 7 columns, key <b>MARGINS</b> (read order 1 3 4 0 5 2 6)',
    3: 'Quagmire III <b>ORDINATE</b> + Quagmire III <b>PENTIMENTO</b> (together: period 40)',
    4: 'Columnar <b>UNDERLAY</b> (8) &rarr; Quagmire III <b>OCHRE</b> + <b>VERDIGRIS</b> (together: period 45)',
    5: 'Columnar <b>TWOYEARS</b> (8) &rarr; Quagmire III with a running key: <b>the PK4 plaintext</b>',
    6: 'Columnar <b>HANDIWORK</b> (9) &rarr; columnar <b>SMITHWORK</b> (9) &rarr; Quagmire III <b>PORTAL</b>',
    7: 'Quagmire III <b>ANNEAL</b> &rarr; 3&times;3 Hill cipher, matrix <b>ALCHEMIST</b>',
    8: 'Quagmire III four times: <b>METE</b>, <b>METER</b>, <b>METIER</b>, <b>MASTERY</b> (together: period 420)',
    9: 'Quagmire III <b>CLEPSYDRA</b> &rarr; 12&times;12 spiral route &rarr; columnar 8 columns, order 2 3 1 5 8 6 7 4 (<b>BEAMWORK</b>)',
    10: 'All 21 layers of PK1, PK2, &hellip;, PK9 applied in that order',
}
WHO = {
    1: ('blind', 'Derived myself, blind: period 10 from the periodic IC, then a quadgram fit of the 10 shifts in the KRYPTOS alphabet gave PROVENANCE.'),
    2: ('blind', 'Derived myself, blind: simulated annealing over column orders found width 7, order 1 3 4 0 5 2 6. The keyword MARGINS comes from saul-g&rsquo;s write-up (my word list had no plurals).'),
    3: ('write-up', 'Keys from the write-ups (Sovi11, saul-g). My period scan had stopped at 30, so I missed the period-40 peak. Afterwards, a plain period-40 solver of mine gets 38 of the 40 shifts blind.'),
    4: ('write-up', 'Keys from the write-ups (Sovi11, saul-g); checked by re-encryption.'),
    5: ('write-up', 'Method (running key = PK4 plaintext) and key from the write-ups; checked by re-encryption.'),
    6: ('partly blind', 'Outer layer derived myself, blind: period 6, and aligning the columns in the KRYPTOS alphabet gave shifts 0 2 24 1 4 14, which is PORTAL. I did not solve the double transposition underneath; HANDIWORK and SMITHWORK come from the write-ups.'),
    7: ('write-up', 'Keys from the write-ups (Sovi11, saul-g); checked by re-encryption.'),
    8: ('write-up', 'Keys from saul-g&rsquo;s write-up; checked by re-encryption.'),
    9: ('write-up', 'Layer order, spiral route and keys from saul-g&rsquo;s write-up; checked by re-encryption.'),
    10: ('write-up', 'Chain construction from saul-g&rsquo;s write-up (the PK9 plaintext itself announces it); checked by re-encryption.'),
}

def summary_rows():
    out = []
    for i in range(1, 11):
        f = first[f'pk{i}']
        tag, _ = WHO[i]
        words = SPACED[i].split()
        opening = ' '.join(words[:7]) + ' &hellip;'
        out.append(f'<tr><td><a href="#pk{i}"><b>PK{i}</b></a></td><td class="num">{len(CT[i])}</td><td>{LAYER_TXT[i]}</td>'
                   f'<td class="ptc">{esc(" ".join(words[:7]))} &hellip;</td>'
                   f'<td><span class="ok" id="sum-ok-{i}">checking&hellip;</span></td>'
                   f'<td><span class="tag t-{tag.replace(" ", "-")}">{tag}</span></td>'
                   f'<td class="small">@{esc(f["handle"])}<br><span class="muted">{f["solvedAt"][:10]}</span></td></tr>')
    return '\n'.join(out)

def keytable(word, label='key'):
    cells = ''.join(f'<td>{c}</td>' for c in word)
    nums = ''.join(f'<td class="muted">{KA.index(c)}</td>' for c in word)
    return f'<table class="ktab"><tr><th>{label}</th>{cells}</tr><tr><th>KA index</th>{nums}</tr></table>'

def ordertable(word):
    o = key_order(word); rank = [0] * len(word)
    for r, col in enumerate(o): rank[col] = r + 1
    cells = ''.join(f'<td>{c}</td>' for c in word)
    rk = ''.join(f'<td class="muted">{r}</td>' for r in rank)
    return f'<table class="ktab"><tr><th>keyword</th>{cells}</tr><tr><th>alphabetical rank</th>{rk}</tr></table>'

def matrix_html(M, name):
    rows = ''.join('<tr>' + ''.join(f'<td>{v}</td>' for v in r) + '</tr>' for r in M)
    return f'<table class="mat"><caption>{name}</caption>{rows}</table>'

def spiral_html():
    rows = []
    for r in range(12):
        cells = []
        for c in range(12):
            n_ = spiral_grid[r][c]
            ch = pt[9][r * 12 + c]
            cls = ' class="sp-start"' if n_ == 1 else ''
            cells.append(f'<td{cls} title="plaintext cell row {r+1}, col {c+1}: letter {ch} is spiral position {n_}"><span class="spn">{n_}</span>{ch}</td>')
        rows.append('<tr>' + ''.join(cells) + '</tr>')
    return '<table class="spiral">' + ''.join(rows) + '</table>'

def chain_rows():
    out = []
    for n_, st in enumerate(steps, 1):
        src = {1: 'PK9', 2: 'PK9', 3: 'PK9', 4: 'PK8', 5: 'PK8', 6: 'PK8', 7: 'PK8', 8: 'PK7', 9: 'PK7', 10: 'PK6', 11: 'PK6', 12: 'PK6',
               13: 'PK5', 14: 'PK5', 15: 'PK4', 16: 'PK4', 17: 'PK4', 18: 'PK3', 19: 'PK3', 20: 'PK2', 21: 'PK1'}[n_]
        name = {'Q': 'undo Quagmire III', 'T': 'undo columnar', 'S': 'undo spiral (12 wide)', 'H': 'undo Hill 3&times;3'}[st['t']]
        out.append(f'<tr><td class="num">{n_}</td><td>{src}</td><td>{name}</td><td class="mono">{esc(st["k"])}</td>'
                   f'<td class="num">{st["ic"]:.3f}</td><td class="mono small">{esc(st["head"])}&hellip;</td></tr>')
    return '\n'.join(out)

def pk_section(i, method_html, extra_html=''):
    tag, who = WHO[i]
    f = first[f'pk{i}']
    return f'''
<section id="pk{i}">
<h2>PK{i} <span class="tag t-{tag.replace(" ", "-")}">{tag}</span></h2>
<p class="sub">{len(CT[i])} letters &middot; {attempts[i]} attempts on the site &middot; first solved by @{esc(f["handle"])} ({esc(f["displayName"])}), {f["solvedAt"][:16].replace("T", " ")} UTC</p>
<div class="two">
<div class="card"><div class="label">Ciphertext (as posted)</div><div class="ctline">{grp(CT[i])}</div></div>
<div class="card answer"><div class="label">Plaintext</div><div class="pt">{esc(SPACED[i])}</div></div>
</div>
<p><b>System (encryption order):</b> {LAYER_TXT[i]}.</p>
{method_html}
{extra_html}
<p class="verify" id="ver-{i}">Checking in your browser&hellip;</p>
<details><summary>Layer by layer (decryption, computed in your browser)</summary><div class="steps" id="steps-{i}"></div></details>
<p class="who"><b>Who found it:</b> {who}</p>
</section>'''

M = {}
M[1] = f'''<p>The ciphertext is flat (IC 1.04), but the periodic IC jumps to 1.98 at period 10. Each of the 10 columns is a
Caesar shift <i>inside the KRYPTOS alphabet</i> <code>{KA}</code>, which is the Quagmire III of Kryptos K1/K2. Fitting the 10 shifts
with English quadgrams gives the key directly:</p>{keytable("PROVENANCE")}
<p>Decryption: <code>p = KA[(KA.index(c) &minus; KA.index(k)) mod 26]</code>. The same rule, with the K1 key PALIMPSEST, gives K1&rsquo;s
&ldquo;BETWEEN SUBTLE SHADING&hellip;&rdquo;. That was my test case.</p>'''

M[2] = f'''<p>IC 1.845 and English letter frequencies (E T N O A I S R, no Z) mean pure transposition. A columnar-transposition
annealer (widths 2&ndash;20, quadgram score) locks at width 7. Its score of &minus;4.33 per quadgram is English level; every other
width scores &minus;5.7 or worse. Read order 1 3 4 0 5 2 6 = alphabetical order of the letters of <b>MARGINS</b> (the text mentions
&ldquo;marginalia&rdquo;):</p>{ordertable("MARGINS")}
<p>The Italian line is Pellegrin&rsquo;s: <i>un ago tanto sottile da leggere qualunque nodo</i>, &ldquo;a needle so fine it can read any knot&rdquo;.</p>'''

M[3] = f'''<p>Flat ciphertext, and no period up to 30. The periodic IC peaks only at <b>40</b> (1.80). There are 19 letter coincidences at distance 40, against 9.2
expected. 40 = lcm(8, 10): two Quagmire III keys of lengths 8 and 10 are applied on top of each other, and their shifts simply add.
The keys pair up with Kryptos&rsquo;s own ABSCISSA and PALIMPSEST:</p>{keytable("ORDINATE")}{keytable("PENTIMENTO")}
<p>Splitting the period-40 key into 8 + 10 is only fixed up to a constant (add <i>s</i> to one key, subtract it from the other). The
two themed words are what pin it down.</p>'''

M[4] = f'''<p>The raw ciphertext has period <b>45</b> (periodic IC 1.96; 12 coincidences at distance 45, against 6.9 expected) = lcm(9, 5): two
Quagmire III keys sit on the <i>outside</i>. Peeling them (<b>VERDIGRIS</b> + <b>OCHRE</b>, two pigments) leaves IC 1.92 English
letters in scrambled order. Quadgrams can&rsquo;t score keys at this stage, but single-letter frequencies can, because a
transposition does not change them. The scrambled text is a width-8 columnar transposition with key <b>UNDERLAY</b>.</p>
{keytable("VERDIGRIS")}{keytable("OCHRE")}{ordertable("UNDERLAY")}'''

M[5] = f'''<p>Flat ciphertext with no period: the key is a <b>running key</b>. It is the PK4 plaintext (&ldquo;TWO YEARS IN THE NEEDLES
TRAIL&hellip;&rdquo;, 224 letters, wrapped round for the last 48 positions), used as a Quagmire III key. Taking it off leaves English
letters (IC 1.79) in transposed order. The transposition is columnar, width 8, order 5 4 2 6 7 0 1 3. That is the alphabetical order of
<b>TWOYEARS</b>, the first words of the running-key text:</p>{ordertable("TWOYEARS")}'''

M[6] = f'''<p>A strong period 6 (periodic IC 1.82; also 12 and 24), and the letter <b>P never occurs</b> in 315 letters. Column
frequency profiles line up best as shifts of the KRYPTOS alphabet. Of 175,688 distinct keyword alphabets (dictionary words) that I tested, KRYPTOS ranked 1st.
The all-pairs best relative shifts were <code>0 2 24 1 4 14</code>, which are exactly the KA offsets of <b>P O R T A L</b> from P
({' '.join(map(str, portal_rel))}). Removing PORTAL leaves text with English letter frequencies (IC 1.805) that
still won&rsquo;t solve as a simple substitution. The reason is that it is still transposed, by a <b>double columnar
transposition</b>, 9 columns each time:</p>{keytable("PORTAL")}{ordertable("HANDIWORK")}{ordertable("SMITHWORK")}
<p>(The missing P is a side effect of the key. In the six key columns, the letters that would encrypt to P are K, X, Y, Z, V and F, and none of them happens to occur in its column of the transposed text.)</p>'''

M[7] = f'''<p>Nothing periodic shows in the raw text. A Quagmire III with <b>ANNEAL</b> sits under a 3&times;3 <b>Hill cipher</b> on
KRYPTOS-alphabet numbers. The matrix is the keyword <b>ALCHEMIST</b> written row by row, and <code>c = K&middot;p</code> on blocks of 3. After
undoing the Hill layer, the period-6 IC is 1.79. Both layers are affine on KA numbers, so the whole thing is one matrix plus
one periodic offset. Sovi11&rsquo;s write-up shows the matrix rows can be recovered blind by scoring single letters per key column.</p>
<div class="flow">{matrix_html(K7, "K (ALCHEMIST in KA numbers)")}{matrix_html(K7i, "K<sup>&minus;1</sup> mod 26")}</div>{keytable("ANNEAL")}
<p>The plaintext has a hint for PK8: &ldquo;he has me repeat the same step four times with slight variations&rdquo;.</p>'''

M[8] = f'''<p>PK7&rsquo;s hint taken literally: four Quagmire III layers whose keys are variations on one word. Their lengths 4, 5, 6, 7 give
a combined period of lcm = 420, longer than the 153-letter text, so no periodic statistic survives. The 22 key letters have to explain
all 153 ciphertext letters at once, so the keys are heavily over-determined. Exact re-encryption to English is conclusive.</p>
{keytable("METE")}{keytable("METER")}{keytable("METIER")}{keytable("MASTERY")}'''

M[9] = f'''<p>Substitution <i>first</i>, then two transpositions. That is why PK9 shows neither a period nor English letters.
The order is: Quagmire III <b>CLEPSYDRA</b> (a water clock); write the result into a 12&times;12 square by rows and read it along a
<b>clockwise spiral starting at the top-right corner going down</b>; then a width-8 columnar transposition with order
2 3 1 5 8 6 7 4 (saul-g writes it as <b>BEAMWORK</b>, and any word with that letter order gives the same result). Undoing both transpositions brings
back a periodic IC of 1.93 at period 9.</p>{keytable("CLEPSYDRA")}{ordertable("BEAMWORK")}'''

M[10] = '''<p>The PK9 plaintext says it outright: &ldquo;I will now seal it for you under every cipher I used in this testament.&rdquo; PK10
is the final message encrypted with PK1&rsquo;s system, then PK2&rsquo;s, &hellip;, then PK9&rsquo;s, with the same keys and the
same running key (the PK4 plaintext). That makes 21 layers. Undoing them in reverse order gives English only at the very last step:</p>'''

EXTRA = {
    9: f'<details open><summary>The 12&times;12 spiral (PK9 plaintext after the Quagmire layer is written by rows; small numbers = reading order)</summary><p class="small muted">The letters shown are the final plaintext letters for readability. The route is the same for the Quagmire output.</p>{spiral_html()}</details>',
    10: f'<div class="scroll"><table class="chain"><tr><th>#</th><th>from</th><th>step</th><th>key</th><th>IC&times;26 after</th><th>text after the step (first 48)</th></tr>{chain_rows()}</table></div>',
}

sections = '\n'.join(pk_section(i, M[i], EXTRA.get(i, '')) for i in range(1, 11))

TEMPLATE = open(os.path.join(HERE, 'report_template.html')).read()
page = (TEMPLATE.replace('%%SUMMARY%%', summary_rows())
        .replace('%%SECTIONS%%', sections)
        .replace('%%DATA%%', json.dumps(DATA, separators=(',', ':')))
        .replace('%%STORY%%', '\n'.join(f'<p><b><a href="#pk{i}">PK{i}</a></b> {esc(SPACED[i])}</p>' for i in range(1, 11))))
open(os.path.join(ROOT, 'index.html'), 'w').write(page)
print('wrote index.html', len(page))
