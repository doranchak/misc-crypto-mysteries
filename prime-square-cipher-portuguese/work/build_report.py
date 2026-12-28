"""Build ../index.html from ../results/results.json (run solve.py first)."""
import json, os, html, math
import solve

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
R = json.load(open(os.path.join(ROOT, 'results', 'results.json')))
E = html.escape

POST = 'https://www.reddit.com/r/codes/comments/1yq1pz7/challenge_can_you_break_my_original_mathematical/'
C_SOL = 'https://www.reddit.com/r/codes/comments/1yq1pz7/comment/19ugbvd4tcj9e/'
C_OK1 = 'https://www.reddit.com/r/codes/comments/1yq1pz7/comment/19ugcnszftegx/'
C_FORM = 'https://www.reddit.com/r/codes/comments/1yq1pz7/comment/19uggaz80n539/'
C_OK2 = 'https://www.reddit.com/r/codes/comments/1yq1pz7/comment/19ughy3v0vxxc/'

EN = {
 '1': 'The cat drank all the milk in the house this morning.',
 '2': 'The blue fox jumped over the wall and found a hidden treasure.',
 '3': 'The secret meeting will be at the central station at 22:00 (10 p.m.).',
 '4': 'The final key is kept in safe number 749.',
}
PT_ACC = {
 '1': 'O gato bebeu todo o leite da casa hoje de manhã.',
 '2': 'A raposa azul pulou o muro e achou um tesouro escondido.',
 '3': 'O encontro secreto será na estação central às 22 horas.',
 '4': 'A chave final está guardada no cofre número 749.',
}

msgs = R['messages']

# ---------- result cards ----------
res_rows = ''
for m, d in msgs.items():
    res_rows += (f'<tr><td><b>{m}</b></td><td class="mono">{d["key"]}</td>'
                 f'<td><span class="pt1">{E(d["plaintext"])}</span><br><span class="small">{E(PT_ACC[m])} '
                 f'&mdash; <i>{E(EN[m])}</i></span></td>'
                 f'<td class="ok">{"yes" if d["reencode_exact"] else "NO"}</td></tr>')

# ---------- per-token tables ----------
def token_table(m, d):
    rows = ''
    for r in d['tokens']:
        if r['kind'] == 'separator':
            sk = ', '.join(map(str, r['skipped'])) or '&ndash;'
            rows += (f'<tr class="sep"><td>{r["pos"]}</td><td class="mono"><b>{r["value"]}</b></td><td>separator #{r["sep_no"]}</td>'
                     f'<td class="mono">&#9251;</td><td colspan="6">{r["root"]}&sup2; = {r["value"]}; squares below it skipped as key-{d["key"]} character values: {sk}</td>'
                     f'<td class="ok">&#10003;</td></tr>')
        else:
            chk = r['p_n'] + r['resid']
            rows += (f'<tr class="{r["kind"]}"><td>{r["pos"]}</td><td class="mono"><b>{r["value"]}</b></td><td>{r["kind"]}</td>'
                     f'<td class="mono"><b>{E(r["char"])}</b></td><td class="mono">{r["index"]}</td><td class="mono">{r["n"]}</td>'
                     f'<td class="mono">{r["p_n"]}</td><td class="mono">{r["m"]}</td><td class="mono">{r["sq"]}</td>'
                     f'<td class="mono">{r["resid"]}</td><td class="ok">{"&#10003;" if chk == r["value"] else "&#10007;"}</td></tr>')
    nsep = sum(1 for r in d['tokens'] if r['kind'] == 'separator')
    return (f'<h3 id="t{m}">Message {m} &mdash; key k = {d["key"]} &mdash; {len(d["tokens"])} tokens '
            f'({len(d["tokens"]) - nsep} characters + {nsep} separators), 0 exceptions</h3>'
            f'<p class="pt">{E(d["plaintext"])}</p>'
            '<div class="scroll"><table class="tok"><tr><th>#</th><th>value</th><th>type</th><th>char</th><th>index i</th>'
            '<th>n = i + k</th><th>p<sub>n</sub></th><th>2n&minus;1</th><th>&lfloor;&radic;(2n&minus;1)&rfloor;&sup2;</th>'
            f'<th>residue</th><th>p<sub>n</sub> + residue = value?</th></tr>{rows}</table></div>')

tok_html = ''.join(token_table(m, d) for m, d in msgs.items())

# ---------- key tables ----------
A = solve.ALPHA
keys = [0, 3, 7]
krow = ''
for i, c in enumerate(A, 1):
    krow += f'<tr><td class="mono"><b>{c}</b></td><td class="mono">{i}</td>' + ''.join(
        f'<td class="mono">{solve.f(i + k)}</td>' for k in keys) + '</tr>'
key_html = ('<table class="kt"><tr><th>char</th><th>index i</th><th>k = 0<br><span class="small">(msgs 1, 2)</span></th>'
            '<th>k = 3<br><span class="small">(msg 3)</span></th><th>k = 7<br><span class="small">(msg 4)</span></th></tr>'
            + krow + '</table>')

fn_rows = ''
for n in range(1, 61):
    m_ = 2 * n - 1; s = math.isqrt(m_) ** 2
    cells = []
    for k in keys:
        i = n - k
        cells.append(f'<td class="mono">{A[i-1] if 1 <= i <= 36 else ""}</td>')
    sqmark = ' class="sqv"' if math.isqrt(solve.f(n)) ** 2 == solve.f(n) else ''
    fn_rows += (f'<tr><td class="mono">{n}</td><td class="mono">{solve.P[n-1]}</td><td class="mono">{m_}</td>'
                f'<td class="mono">{s} = {math.isqrt(m_)}&sup2;</td><td class="mono">{m_ - s}</td><td class="mono"{sqmark}><b>{solve.f(n)}</b></td>'
                + ''.join(cells) + '</tr>')
fn_html = ('<table class="kt"><tr><th>n</th><th>p<sub>n</sub></th><th>2n&minus;1</th><th>largest square &le; 2n&minus;1</th>'
           '<th>residue</th><th>f(n)</th><th>char, k = 0</th><th>char, k = 3</th><th>char, k = 7</th></tr>' + fn_rows + '</table>')

inv_html = ''
for k in keys:
    t = solve.table(k)
    items = sorted((v, c) for c, v in t.items())
    inv_html += (f'<p><b>k = {k}</b> (value &rarr; char): <span class="mono">'
                 + ' &nbsp;'.join(f'{v}={c}' for v, c in items) + '</span></p>')
seps0 = solve.separators(0, 20)

# ---------- page ----------
data_js = json.dumps({m: dict(key=d['key'], ct=d['ciphertext'], pt=d['plaintext']) for m, d in msgs.items()})

page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mr_felix99's "original mathematical cipher" (r/codes 1yq1pz7): solved, f(n) = p_n + (2n&minus;1) &minus; &lfloor;&radic;(2n&minus;1)&rfloor;&sup2; with square word separators</title>
<style>
:root{{--bg:#fafaf8;--fg:#1d1d1b;--muted:#666662;--line:#dcdcd4;--card:#fff;--accent:#0b6e4f;--accent-bg:#e3f3ec;
--warn:#a4400f;--warn-bg:#fbeadf;--hl:#e0452b;--s1:#257de0;--s2:#f47230;--s3:#00b894;--mono:Menlo,Consolas,"DejaVu Sans Mono",ui-monospace,monospace}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}}
main{{max-width:1100px;margin:0 auto;padding:32px 20px 80px}}
h1{{font-size:1.6rem;margin:0 0 4px;line-height:1.25}}
h2{{font-size:1.2rem;margin:44px 0 8px;padding-top:10px;border-top:1px solid var(--line)}}
h3{{font-size:1rem;margin:22px 0 6px}}
p{{margin:8px 0}}.sub{{color:var(--muted);margin-bottom:18px}}
code,.mono{{font-family:var(--mono);font-size:.9em}}
a{{color:var(--accent)}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:12px 0}}
.status{{background:var(--accent-bg);border-color:var(--accent)}}
.status .big{{font-size:1.12rem;font-weight:650;line-height:1.45}}
.label{{font-size:.75rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin-bottom:4px}}
.pt{{font-family:var(--mono);font-size:1rem;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px 12px;margin:8px 0;word-break:break-word}}
.pt1{{font-family:var(--mono);font-weight:600}}
.formula{{font-family:var(--mono);font-size:1.25rem;background:#fff;border:1px solid var(--accent);border-radius:8px;padding:10px 14px;margin:10px 0;display:inline-block}}
table{{border-collapse:collapse;font-size:.88rem}}
th,td{{border-bottom:1px solid var(--line);padding:3px 9px;text-align:left;vertical-align:middle}}
th{{color:var(--muted);font-weight:600}}
td.ok{{color:var(--accent);font-weight:600}}
tr.sep td{{background:#f0f7f4}}
tr.digit td{{background:#fff4ec}}
td.sqv{{background:#f9c9b0}}
ul,ol{{margin:6px 0 6px 22px;padding:0}}li{{margin:4px 0}}
.small{{font-size:.86rem;color:var(--muted)}}
details{{margin:8px 0}}summary{{cursor:pointer;color:var(--muted);font-size:.92rem}}
.btn{{font:inherit;font-size:.88rem;padding:4px 12px;border:1px solid var(--line);background:var(--card);color:var(--fg);border-radius:6px;cursor:pointer}}
.btn:hover,.btn.on{{border-color:var(--accent);background:var(--accent-bg)}}
.row{{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:8px 0}}
textarea{{width:100%;min-height:64px;resize:vertical;font-family:var(--mono);font-size:.9rem;background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:6px;padding:6px 8px}}
input[type=number],select{{font:inherit;font-size:.9rem;padding:3px 6px;border:1px solid var(--line);border-radius:6px;background:#fff}}
input[type=number]{{width:70px}}
nav.toc{{font-size:.92rem;columns:2;column-gap:30px}}nav.toc a{{display:block;margin:2px 0}}
@media (max-width:700px){{nav.toc{{columns:1}}}}
.scroll{{overflow-x:auto}}
blockquote{{margin:8px 0;padding:6px 12px;border-left:3px solid var(--line);color:#333;background:#fff}}
.cols{{display:flex;gap:28px;flex-wrap:wrap;align-items:flex-start}}
/* visualizer */
.chips{{display:flex;flex-wrap:wrap;gap:4px;margin:10px 0}}
.chip{{display:inline-flex;flex-direction:column;align-items:center;min-width:38px;padding:3px 5px;border-radius:6px;border:2px solid var(--line);background:#fff;cursor:pointer;font-family:var(--mono);line-height:1.15}}
.chip .v{{font-size:.78rem;color:var(--muted)}}.chip .c{{font-size:1.05rem;font-weight:700}}
.chip.letter{{border-color:var(--s1)}}.chip.digit{{border-color:var(--s2)}}.chip.separator{{border-color:var(--s3);border-style:dashed}}
.chip.on,.chip:hover{{background:#fff3cf;outline:2px solid #1d1d1b}}
.legend{{display:flex;gap:16px;font-size:.86rem;color:var(--muted);flex-wrap:wrap}}
.sw{{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:5px;vertical-align:-1px}}
#detail{{min-height:3.2em}}
#chart{{width:100%;max-width:1060px;display:block;background:#fff;border:1px solid var(--line);border-radius:8px}}
#tip{{position:fixed;pointer-events:none;background:#fff;border:1px solid var(--line);border-radius:6px;padding:5px 9px;font-size:.82rem;box-shadow:0 2px 8px rgba(0,0,0,.12);display:none;z-index:9}}
.okmsg{{color:var(--accent);font-weight:600}}.badmsg{{color:var(--warn);font-weight:600}}
</style>
</head>
<body>
<main>
<h1>&ldquo;Can you break my original mathematical cipher? (4 levels &ndash; Portuguese)&rdquo;</h1>
<p class="sub">r/codes post <a href="{POST}">1yq1pz7</a> by u/Mr_felix99, 21 Dec 2026 &middot; plaintexts and formula first found by
u/Remarkable_Call3360 (confirmed by OP) &middot; this page re-derives and checks every one of the 203 numbers &middot; report written 26 Dec 2026</p>

<nav class="toc card" aria-label="Contents">
<a href="#result">1. Result: the four plaintexts</a>
<a href="#formula">2. The exact formula (all four rules)</a>
<a href="#method">3. How it was found</a>
<a href="#tokens">4. Token-by-token transcription (0 exceptions)</a>
<a href="#t1">&nbsp;&nbsp;&nbsp;4.1 Message 1</a>
<a href="#t2">&nbsp;&nbsp;&nbsp;4.2 Message 2</a>
<a href="#t3">&nbsp;&nbsp;&nbsp;4.3 Message 3</a>
<a href="#t4">&nbsp;&nbsp;&nbsp;4.4 Message 4</a>
<a href="#keytable">5. Full key tables</a>
<a href="#tool">6. Encoder / decoder</a>
<a href="#viz">7. Visualizer</a>
<a href="#notes">8. Notes, ambiguities and checks</a>
<a href="#thread">9. Thread, people and sources</a>
<a href="#files">10. Files</a>
</nav>

<h2 id="result">1. Result</h2>
<div class="card status">
<div class="label">Status: solved (by u/Remarkable_Call3360, confirmed by OP; independently re-verified here)</div>
<div class="big">The cipher sends each character as <span class="mono">f(n) = p<sub>n</sub> + (2n&minus;1) &minus; &lfloor;&radic;(2n&minus;1)&rfloor;&sup2;</span>,
where p<sub>n</sub> is the n-th prime and n is the character&rsquo;s position in A&ndash;Z,0&ndash;9 plus a key; words are separated by the perfect squares 1, 4, 9, 16, &hellip; in order, skipping any square that is itself a character value.</div>
</div>
<div class="scroll"><table>
<tr><th>msg</th><th>key</th><th>plaintext (Portuguese, accented form, English)</th><th>re-encoding = OP&rsquo;s numbers?</th></tr>
{res_rows}
</table></div>
<p>All 203 numbers in the four messages are explained by the formula below, with no exceptions and no OP errors. The four sentences read
together as a little spy story: <i>the cat drank all the milk this morning; the blue fox jumped the wall and found a hidden treasure; the secret meeting
is at the central station at 22:00; the final key is in safe number 749.</i></p>

<h2 id="formula">2. The exact formula</h2>
<div class="formula">f(n) = p<sub>n</sub> + (2n &minus; 1) &minus; &lfloor;&radic;(2n &minus; 1)&rfloor;&sup2;</div>
<ol>
<li><b>Character index.</b> i = 1&hellip;26 for A&hellip;Z, then i = 27&hellip;36 for the digits 0&hellip;9 (so &lsquo;0&rsquo; = 27, &lsquo;2&rsquo; = 29, &lsquo;7&rsquo; = 34, &lsquo;9&rsquo; = 36).
Plaintext is upper case, without accents or punctuation.</li>
<li><b>Key shift.</b> n = i + k. Messages 1 and 2 use k = 0, message 3 uses k = 3, message 4 uses k = 7 (OP called it &ldquo;the unknown key shift (Key = 7)&rdquo;).
There is <b>no wrap-around</b> modulo 36: a larger key just slides the 36-value window further along the sequence f(n). In message 4 the digit 9 becomes n = 43, f(43) = 195.</li>
<li><b>Character value.</b> value = f(n) = p<sub>n</sub> + r(2n&minus;1), where r(m) = m &minus; (largest perfect square &le; m) is how far the odd number 2n&minus;1 sits above the
square just below it. For example O (i = 15, k = 0): p<sub>15</sub> = 47, 2&middot;15&minus;1 = 29, 29 &minus; 25 = 4, so O = 51.
The residue is 0 when 2n&minus;1 is itself an odd square (n = 1, 5, 13, 25 &rarr; A = 2, E = 11, M = 41, Y = 97 equal their primes).</li>
<li><b>Word separators.</b> The j-th space is written as the j-th perfect square that is <i>not</i> one of the 36 character values of the current key&rsquo;s table.
At keys 0, 3 and 7 the squares 25 (= f(8)), 36 (= f(11)) and 100 (= f(24)) are character values, so the separators run
<span class="mono">{", ".join(map(str, seps0[:13]))}, &hellip;</span> The separator sequence does not depend on the message text: 36 (K at key 0) and 100 (X at key 0, Q at key 7) are skipped even though
no message uses K, X or Q. The first word is never preceded by a separator, and there is no end marker.</li>
</ol>
<p>Decoding is unambiguous because f is injective (checked for n &le; 399: no two n share a value) and the separators are by construction never character values.</p>

<h2 id="method">3. How it was found</h2>
<p>The plaintexts and formula were posted on 21 Dec 2026 by u/Remarkable_Call3360 (who did not describe the steps). The following reconstruction shows that every step can be read off the numbers:</p>
<ol>
<li><b>Separators.</b> The second number of all four messages is 1, and 4, 9, 16 follow at word-sized gaps. After 16 the next small square is 49, not 25 or 36; after 81 it is 121, not 100. 25 and 36 also occur
<i>inside</i> words (message 1 &ldquo;121 <b>25</b> 51 32 11&rdquo;, message 3 &ldquo;144 <b>36</b> 71 78 10 86&rdquo;), so the rule must be &ldquo;squares, skipping those that are letter values&rdquo; &mdash; exactly OP&rsquo;s hint that separators &ldquo;automatically skip collisions with character values&rdquo;.</li>
<li><b>Word pattern and cribs.</b> Splitting at the squares gives word lengths 1-4-5-4-1-5-2-4-4-2-5 for message 1; a one-letter first word in Portuguese is the article <b>O</b> or <b>A</b>. Messages 1 and 2 share most numbers (2, 51, 11, 78, 74 &hellip;),
so they use one table; &ldquo;O GATO&rdquo;, &ldquo;A RAPOSA&rdquo;, &ldquo;MANHA&rdquo;, &ldquo;TESOURO&rdquo; fall out quickly as a simple substitution.</li>
<li><b>The math property.</b> Listing the recovered values in alphabet order, A = 2, B = 5, C = 6, D = 10, E = 11, (F = 15), G = 21, H = 25, I = 24, J = 32, &hellip; and subtracting the primes 2, 3, 5, 7, 11, 13, 17, 19, 23, 29 &hellip; leaves
0, 2, 1, 3, 0, 2, 4, 6, 1, 3, 5, 7, 0, 2, &hellip; This residue climbs by 2 and resets just after each perfect square: it is (2n&minus;1) minus the largest square &le; 2n&minus;1.</li>
<li><b>Keys and digits.</b> Messages 3 and 4 begin with 71 and 25 instead of 51 / 2, but they are still values of the same f: O = 71 = f(18) gives k = 3, A = 25 = f(8) gives k = 7. The digit runs (&ldquo;145 145&rdquo;, &ldquo;179 174 195&rdquo;) fit indices 27&ndash;36 for 0&ndash;9 continued past Z:
2 &rarr; f(29+3) = 145, 7 &rarr; f(34+7) = 179, 4 &rarr; f(31+7) = 174, 9 &rarr; f(36+7) = 195.</li>
<li><b>Verification.</b> <code>work/solve.py</code> re-encodes each plaintext with its key and reproduces OP&rsquo;s numbers token for token; it also decodes each message from the numbers alone, trying keys 0&ndash;60.</li>
</ol>
<p><b>Is the key recoverable from the numbers alone?</b> For message 4, yes: it uses both A (n = 8) and 9 (n = 43), which are 35 apart, so k = 7 is the only 36-wide window that holds both. Message 3 parses cleanly for k = 0, 1, 2 and 3,
because a smaller key just shifts every character back (k = 0 reads &ldquo;R HQFRQWUR VHFUHWR &hellip; DV 55 KRUDV&rdquo;). Only k = 3 gives Portuguese. Messages 1 and 2 contain 2 = f(1), which is in the table only when k = 0.</p>

<h2 id="tokens">4. Token-by-token transcription</h2>
<p class="small">Each character row shows i (alphabet index), n = i + k, the prime p<sub>n</sub>, the odd number 2n&minus;1, the largest square under it and the residue. The last column checks p<sub>n</sub> + residue = the cipher number.
Separator rows are tinted green, digits orange.</p>
{tok_html}

<h2 id="keytable">5. Full key tables</h2>
<div class="cols">
<div><h3>Character &rarr; number (all 36 characters, the three keys used)</h3>{key_html}</div>
<div style="flex:1;min-width:420px"><h3>Number &rarr; character</h3>{inv_html}
<p><b>Separators</b> (keys 0&ndash;7): <span class="mono">{", ".join(map(str, seps0[:16]))}, &hellip;</span><br>
<span class="small">Passed-over squares: 25, 36, 100.</span></p>
<h3>Any other key</h3>
<p>The table for key k is f(1+k), &hellip;, f(36+k): read it off the f(n) table below (the column for k = 0, 3, 7 is filled in), or use the encoder in &sect;6.</p>
</div>
</div>
<h3>The sequence f(n), n = 1&hellip;60</h3>
<p class="small">Cells tinted orange are f values that happen to be perfect squares (25, 36, 100), the squares the separator sequence passes over.</p>
<div class="scroll">{fn_html}</div>

<h2 id="tool">6. Encoder / decoder</h2>
<div class="card">
<div class="row">Load OP&rsquo;s message:
<button class="btn" onclick="loadMsg(1)">1</button><button class="btn" onclick="loadMsg(2)">2</button>
<button class="btn" onclick="loadMsg(3)">3</button><button class="btn" onclick="loadMsg(4)">4</button>
&nbsp; key k <input type="number" id="key" value="0" min="0" max="300">
&nbsp; separator collisions against <select id="rule"><option value="table">the current key&rsquo;s 36 values (default)</option><option value="image">every value of f</option></select></div>
<div class="label">Plaintext (accents and punctuation are stripped)</div>
<textarea id="ptin">O GATO BEBEU TODO O LEITE DA CASA HOJE DE MANHA</textarea>
<div class="row"><button class="btn" onclick="doEncode()">Encode &darr;</button><button class="btn" onclick="doDecode()">Decode &uarr;</button>
<button class="btn" onclick="doAuto()">Decode, try every key 0&ndash;60</button><span id="cmp"></span></div>
<div class="label">Numbers</div>
<textarea id="ctin"></textarea>
<div id="autoout" class="small"></div>
</div>

<h2 id="viz">7. Visualizer</h2>
<div class="row">Message: <button class="btn vb" onclick="viz(1)">1</button><button class="btn vb" onclick="viz(2)">2</button>
<button class="btn vb" onclick="viz(3)">3</button><button class="btn vb" onclick="viz(4)">4</button>
<span class="legend"><span><span class="sw" style="background:var(--s1)"></span>letter</span><span><span class="sw" style="background:var(--s2)"></span>digit</span>
<span><span class="sw" style="background:var(--s3)"></span>separator (perfect square)</span></span></div>
<div id="chips" class="chips"></div>
<div id="detail" class="card small">Click or hover over a number.</div>
<p class="small">Below: f(n) for n = 1&hellip;50 as a stacked bar, the prime p<sub>n</sub> (blue) plus the residue (orange). The shaded band is the current key&rsquo;s 36-value window; bars outlined in black are used by this message. Hover a bar for its numbers.</p>
<svg id="chart" viewBox="0 0 1060 330" role="img" aria-label="Stacked bar chart of f(n) = prime plus residue for n = 1 to 50"></svg>
<div id="tip"></div>

<h2 id="notes">8. Notes, ambiguities and checks</h2>
<ul>
<li><b>No OP errors.</b> Every one of the 47 + 55 + 54 + 47 = 203 numbers matches; the re-encoded plaintexts are identical to the posted strings.</li>
<li><b>Which collisions are skipped?</b> The squares passed over (25, 36, 100) include values of characters that never appear in any message (K, X, Q), so the check is against the whole table, not only the letters used. A rule using
&ldquo;letters actually present&rdquo; fails on all four messages. Two readings fit all the data: (a) the current key&rsquo;s 36 values, (b) any value of f at all. They differ only for keys &ge; 8, where 25 = f(8) drops out of the window,
so OP&rsquo;s messages can&rsquo;t tell them apart. The encoder uses (a), the literal reading of &ldquo;collisions with character values&rdquo;, and offers (b) as an option. Perfect squares that are values of f anywhere below 1600: 25 = f(8), 36 = f(11), 100 = f(24), 784 = f(136), 841 = f(146), 1521 = f(237).</li>
<li><b>&ldquo;No A1Z26&rdquo;.</b> The index under the formula is A1Z26 with digits continued as 27&ndash;36 (plus the key). The formula then scatters it: the values are not in alphabet order (H = 25 &gt; I = 24, L = 44 &gt; M = 41, R = 71 &gt; S = 68, X = 100 &gt; Y = 97, &lsquo;5&rsquo; = 145 &gt; &lsquo;6&rsquo; = 138).</li>
<li><b>Strength.</b> It is a fixed monoalphabetic substitution plus visible word breaks, so it falls to ordinary cribbing. The key changes which numbers are used but not the letter pattern, and a wrong key gives a Caesar-shifted reading of the same text.</li>
<li><b>Thread.</b> The saved page shows AutoModerator plus the four comments quoted in &sect;9. Nobody else posted a method.</li>
</ul>

<h2 id="thread">9. Thread, people and sources</h2>
<ul>
<li>Original post: <a href="{POST}">{POST}</a> by <b>u/Mr_felix99</b>, 2026-12-21 08:20 UTC (r/codes).</li>
<li><a href="{C_SOL}">u/Remarkable_Call3360</a>, 10:38 UTC, posted the four plaintexts:
<blockquote>O GATO BEBEU TODO O LEITE DA CASA HOJE DE MANHA, A RAPOSA AZUL PULOU O MURO E ACHOU UM TESOURO ESCONDIDO, O ENCONTRO SECRETO SERA NA ESTACAO CENTRAL AS 22 HORAS, A CHAVE FINAL ESTA GUARDADA NO COFRE NUMERO 749</blockquote></li>
<li><a href="{C_OK1}">u/Mr_felix99</a>, 10:55 UTC: <blockquote>Spot on! You nailed all four messages completely&mdash;including the numbers and the unknown key shift (Key = 7) on the last one. Awesome work! Did you also manage to reverse-engineer the exact mathematical formula behind the character values?</blockquote></li>
<li><a href="{C_FORM}">u/Remarkable_Call3360</a>, 12:17 UTC: <blockquote>f(n) = p&#8345; + (2n &minus; 1) &minus; &lfloor;&radic;(2n &minus; 1)&rfloor;&sup2;</blockquote></li>
<li><a href="{C_OK2}">u/Mr_felix99</a>, 12:54 UTC: <blockquote>Exact match! f(n) = p_n + (2n - 1) - floor(sqrt(2n - 1))^2 is the exact formula I designed. Incredible reverse-engineering work!</blockquote></li>
<li>Added here: the full verification of every number; the separator rule (squares that are values in the whole current table, not just the letters used); the A&ndash;Z,0&ndash;9 indexing; that the key adds to n without wrap-around; that message 3&rsquo;s key is 3; and the key-recovery analysis.
The pullpush.io comment archive returned no rows for this thread. Arctic Shift was unavailable.</li>
</ul>

<h2 id="files">10. Files</h2>
<ul>
<li><a href="work/solve.py">work/solve.py</a>: reference encoder/decoder, key search, collision-rule tests, writes results/results.json</li>
<li><a href="work/build_report.py">work/build_report.py</a>: builds this page</li>
<li><a href="results/results.json">results/results.json</a>: per-token decomposition of all four messages, f(n) table, key tables, checks</li>
<li><a href="src/thread_saved_page.html">src/thread_saved_page.html</a>: saved copy of the Reddit thread (21&ndash;26 Dec 2026)</li>
</ul>
</main>

<script>
const MSG = {data_js};
const ALPHA = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';
const P = [];
(function(){{ let c = 2; while (P.length < 700) {{ let ok = true; for (const p of P) {{ if (p*p > c) break; if (c % p === 0) {{ ok = false; break; }} }} if (ok) P.push(c); c++; }} }})();
const isq = m => {{ let r = Math.floor(Math.sqrt(m)); while (r*r > m) r--; while ((r+1)*(r+1) <= m) r++; return r; }};
const resid = m => m - isq(m)**2;
const f = n => P[n-1] + resid(2*n-1);
const IMAGE = new Set(); for (let n = 1; n <= 700; n++) IMAGE.add(f(n));
function table(k) {{ const t = {{}}; for (let i = 0; i < 36; i++) t[ALPHA[i]] = f(i+1+k); return t; }}
function separators(k, count, rule) {{
  const vals = rule === 'image' ? IMAGE : new Set(Object.values(table(k)));
  const out = []; let j = 1; while (out.length < count) {{ if (!vals.has(j*j)) out.push(j*j); j++; }} return out;
}}
function normalize(s) {{ return s.normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').toUpperCase().replace(/[^A-Z0-9]+/g, ' ').trim(); }}
function encode(text, k, rule) {{
  const words = normalize(text).split(' ').filter(Boolean), t = table(k), seps = separators(k, Math.max(0, words.length-1), rule), out = [];
  words.forEach((w, wi) => {{ if (wi) out.push(seps[wi-1]); for (const c of w) out.push(t[c]); }});
  return out;
}}
function decode(nums, k, rule) {{
  const t = table(k), inv = {{}}; for (const c in t) inv[t[c]] = c;
  const seps = separators(k, 300, rule); let si = 0, txt = ''; const rows = [];
  for (let p = 0; p < nums.length; p++) {{
    const v = nums[p];
    if (v in inv) {{ const c = inv[v], i = ALPHA.indexOf(c)+1, n = i+k; txt += c;
      rows.push({{v, kind: /[0-9]/.test(c) ? 'digit' : 'letter', c, i, n, pn: P[n-1], m: 2*n-1, sq: isq(2*n-1)**2, r: resid(2*n-1)}}); }}
    else if (v === seps[si]) {{ txt += ' '; rows.push({{v, kind: 'separator', c: '\\u2423', no: si+1, root: isq(v),
      skipped: [...Array(isq(v)).keys()].map(j => j*j).filter(q => q > 0 && q in inv)}}); si++; }}
    else return {{error: `token ${{p+1}} = ${{v}} is neither a key-${{k}} character value nor the next separator (${{seps[si]}})`, text: txt}};
  }}
  return {{text: txt, rows}};
}}
const $ = id => document.getElementById(id);
const parseNums = s => s.trim().split(/[^0-9]+/).filter(Boolean).map(Number);
let loaded = null;
function loadMsg(m) {{ loaded = m; $('key').value = MSG[m].key; $('ptin').value = MSG[m].pt; $('ctin').value = MSG[m].ct.join(' '); $('autoout').textContent = ''; doCompare(); }}
function doCompare() {{
  if (!loaded) {{ $('cmp').textContent = ''; return; }}
  const enc = encode($('ptin').value, +$('key').value, $('rule').value).join(' ');
  const same = enc === MSG[loaded].ct.join(' ');
  $('cmp').innerHTML = same ? `<span class="okmsg">encoding of the plaintext = OP&rsquo;s message ${{loaded}} exactly (${{MSG[loaded].ct.length}} numbers)</span>`
                            : `<span class="badmsg">differs from OP&rsquo;s message ${{loaded}}</span>`;
}}
function doEncode() {{ $('ctin').value = encode($('ptin').value, +$('key').value, $('rule').value).join(' '); doCompare(); }}
function doDecode() {{
  const r = decode(parseNums($('ctin').value), +$('key').value, $('rule').value);
  if (r.error) {{ $('autoout').innerHTML = '<span class="badmsg">' + r.error + '</span>'; $('ptin').value = r.text; }}
  else {{ $('ptin').value = r.text; $('autoout').textContent = ''; }} doCompare();
}}
function doAuto() {{
  const nums = parseNums($('ctin').value), hits = [];
  for (let k = 0; k <= 60; k++) {{ const r = decode(nums, k, $('rule').value); if (!r.error) hits.push(`k = ${{k}}: ${{r.text}}`); }}
  $('autoout').innerHTML = hits.length ? '<b>Keys that parse cleanly</b> (pick the one in Portuguese):<br>' + hits.join('<br>') : '<span class="badmsg">no key 0&ndash;60 parses these numbers</span>';
}}
$('key').addEventListener('change', doCompare); $('rule').addEventListener('change', doCompare);
$('ptin').addEventListener('input', () => {{ $('cmp').textContent = ''; loaded = null; }});
doEncode();

// ---------- visualizer ----------
const NS = 'http://www.w3.org/2000/svg';
let cur = 1, rowsCur = [];
function el(tag, attrs, parent) {{ const e = document.createElementNS(NS, tag); for (const a in attrs) e.setAttribute(a, attrs[a]); if (parent) parent.appendChild(e); return e; }}
function showDetail(r, k) {{
  if (r.kind === 'separator') $('detail').innerHTML = `<b>${{r.v}}</b> = ${{r.root}}&sup2; &rarr; word separator #${{r.no}}` +
     (r.skipped.length ? ` (squares ${{r.skipped.join(', ')}} passed over: they are character values at key ${{k}})` : '');
  else $('detail').innerHTML = `<b>${{r.v}}</b> &rarr; <b>${{r.c}}</b>: index i = ${{r.i}}, key k = ${{k}}, n = ${{r.n}}; p<sub>${{r.n}}</sub> = ${{r.pn}}; 2n&minus;1 = ${{r.m}}, largest square &le; ${{r.m}} is ${{r.sq}}, residue ${{r.m}} &minus; ${{r.sq}} = ${{r.r}}; f(${{r.n}}) = ${{r.pn}} + ${{r.r}} = <b>${{r.pn + r.r}}</b>`;
  document.querySelectorAll('#chart .bar').forEach(b => b.setAttribute('stroke-width', r.n && +b.dataset.n === r.n ? 3 : (b.dataset.used === '1' ? 1.5 : 0)));
}}
function viz(m) {{
  cur = m; const k = MSG[m].key, r = decode(MSG[m].ct, k, 'table'); rowsCur = r.rows;
  document.querySelectorAll('.vb').forEach((b, i) => b.classList.toggle('on', i+1 === m));
  const box = $('chips'); box.innerHTML = '';
  r.rows.forEach((row, idx) => {{ const d = document.createElement('div'); d.className = 'chip ' + row.kind;
    d.innerHTML = `<span class="c">${{row.c}}</span><span class="v">${{row.v}}</span>`;
    d.onmouseenter = d.onclick = () => {{ document.querySelectorAll('.chip.on').forEach(x => x.classList.remove('on')); d.classList.add('on'); showDetail(row, k); }};
    box.appendChild(d); }});
  $('detail').innerHTML = `Message ${{m}}, key k = ${{k}}: <b>${{MSG[m].pt}}</b>. Click or hover over a number.`;
  drawChart(k, new Set(r.rows.filter(x => x.n).map(x => x.n)));
}}
function drawChart(k, used) {{
  const svg = $('chart'); svg.innerHTML = '';
  const W = 1060, H = 330, L = 46, R = 12, T = 14, B = 44, N = 50, ymax = 240;
  const bw = (W - L - R) / N, y = v => T + (H - T - B) * (1 - v / ymax);
  for (let g = 0; g <= ymax; g += 40) {{ el('line', {{x1: L, x2: W-R, y1: y(g), y2: y(g), stroke: '#ececec'}}, svg);
    const t = el('text', {{x: L-6, y: y(g)+4, 'text-anchor': 'end', 'font-size': 11, fill: '#666'}}, svg); t.textContent = g; }}
  el('rect', {{x: L + k*bw, y: T, width: Math.min(36, N-k)*bw, height: H-T-B, fill: '#f3f0e6'}}, svg);
  const wl = el('text', {{x: L + k*bw + 4, y: T + 12, 'font-size': 11, fill: '#666'}}, svg); wl.textContent = `key ${{k}} window: n = ${{k+1}}\u2013${{k+36}}`;
  const tip = $('tip');
  for (let n = 1; n <= N; n++) {{
    const x = L + (n-1)*bw + 1, w = bw - 2, pn = P[n-1], rr = resid(2*n-1), i = n - k;
    el('rect', {{x, y: y(pn), width: w, height: y(0) - y(pn), fill: 'var(--s1)', rx: 2}}, svg);
    if (rr) el('rect', {{x, y: y(pn+rr), width: w, height: y(pn) - y(pn+rr) - 1.5, fill: 'var(--s2)', rx: 2}}, svg);
    const bar = el('rect', {{class: 'bar', x: x-1, y: y(pn+rr)-1, width: w+2, height: y(0)-y(pn+rr)+1, fill: 'transparent', stroke: '#1d1d1b',
      'stroke-width': used.has(n) ? 1.5 : 0, 'data-n': n, 'data-used': used.has(n) ? 1 : 0}}, svg);
    const hit = el('rect', {{x: L + (n-1)*bw, y: T, width: bw, height: H-T-B, fill: 'transparent'}}, svg);
    hit.addEventListener('mousemove', e => {{ tip.style.display = 'block'; tip.style.left = (e.clientX + 14) + 'px'; tip.style.top = (e.clientY + 10) + 'px';
      tip.innerHTML = `n = ${{n}}: p<sub>n</sub> = ${{pn}} + residue ${{rr}} = <b>${{pn+rr}}</b><br>` + (i >= 1 && i <= 36 ? `key ${{k}}: character <b>${{ALPHA[i-1]}}</b>` : `outside key ${{k}} window`); }});
    hit.addEventListener('mouseleave', () => tip.style.display = 'none');
    if (i >= 1 && i <= 36) {{ const t = el('text', {{x: x + w/2, y: H - B + 14, 'text-anchor': 'middle', 'font-size': 11, 'font-family': 'Menlo,monospace', fill: '#1d1d1b'}}, svg); t.textContent = ALPHA[i-1]; }}
    if (n % 5 === 0 || n === 1) {{ const t = el('text', {{x: x + w/2, y: H - B + 30, 'text-anchor': 'middle', 'font-size': 10, fill: '#666'}}, svg); t.textContent = n; }}
  }}
  const xl = el('text', {{x: W - R, y: H - 4, 'text-anchor': 'end', 'font-size': 11, fill: '#666'}}, svg); xl.textContent = 'n (top row: character at this key)';
  const lg = el('g', {{}}, svg);
  el('rect', {{x: L + 10, y: T + 22, width: 11, height: 11, rx: 2, fill: 'var(--s1)'}}, lg);
  const a = el('text', {{x: L + 26, y: T + 32, 'font-size': 12, fill: '#1d1d1b'}}, lg); a.textContent = 'prime p\u2099';
  el('rect', {{x: L + 104, y: T + 22, width: 11, height: 11, rx: 2, fill: 'var(--s2)'}}, lg);
  const b = el('text', {{x: L + 120, y: T + 32, 'font-size': 12, fill: '#1d1d1b'}}, lg); b.textContent = 'residue (2n\u22121) \u2212 \u230a\u221a(2n\u22121)\u230b\u00b2';
}}
viz(1);
</script>
</body>
</html>
'''
open(os.path.join(ROOT, 'index.html'), 'w').write(page)
print('wrote index.html', len(page))
