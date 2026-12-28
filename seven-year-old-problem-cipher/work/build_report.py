"""Build index.html for the 'seven year old problem' cipher report."""
import html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clockwise_cipher import G, POS, encrypt, decrypt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CT = open(os.path.join(ROOT, 'results/ciphertext.txt')).read().strip()
PT = decrypt(CT)
assert encrypt(PT) == CT
threads = json.load(open(os.path.join(ROOT, 'src/reddit-saved/threads.json')))
k_codes = [k for k in threads if 'r_codes' in k][0]
k_cb = [k for k in threads if 'CipherBrowser' in k][0]

INTENDED_WORDS = ('OUR WHITE WINTER WHEAT STARTS ITS JOURNEY IN THE THUMB OF MICHIGAN WHERE GENERATIONS OF FAMILY '
                  'FARMERS GROW AND HARVEST THE WHEAT WITH CARE AND CONSIDERATION MAKING IT PRIMED FOR THE '
                  'TRISCUIT CRACKERS YOU LOVE').split()
# literal decryption with the intended word breaks
lit_words, i = [], 0
for w in INTENDED_WORDS:
    lit_words.append(PT[i:i + len(w)]); i += len(w)
assert i == len(PT)

def esc(s): return html.escape(s, quote=True)

# ---------- key tables ----------
def square_html():
    rows = ['<table class="sq"><tr><th></th>' + ''.join('<th>%d</th>' % (c + 1) for c in range(5)) + '</tr>']
    for r in range(5):
        rows.append('<tr><th>%d</th>' % (r + 1) + ''.join('<td>%s</td>' % G[r * 5 + c] for c in range(5)) + '</tr>')
    rows.append('</table>')
    return ''.join(rows)

def letter_table():
    out = ['<table class="lt"><tr><th>letter</th><th>row,col</th><th>as 1st plaintext letter: R1 goes to ct1 row, C1 to ct2 col</th><th>as 2nd plaintext letter: R2 to ct1 col, C2 to ct2 row</th></tr>']
    for ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
        if ch == 'K':
            out.append('<tr class="na"><td class="L">K</td><td colspan="3">not in the square: written as <b>C</b> (MACING, CRACCERS in the decryption)</td></tr>')
            continue
        r, c = POS[ch]
        first_ct1 = ''.join(G[r * 5 + x] for x in range(5))
        first_ct2 = ''.join(G[x * 5 + c] for x in range(5))
        sec_ct1 = ''.join(G[x * 5 + r] for x in range(5))
        sec_ct2 = ''.join(G[c * 5 + x] for x in range(5))
        out.append('<tr><td class="L">%s</td><td class="mono">%d,%d</td><td class="mono">ct1 &isin; {%s} &nbsp; ct2 &isin; {%s}</td><td class="mono">ct1 &isin; {%s} &nbsp; ct2 &isin; {%s}</td></tr>'
                   % (ch, r + 1, c + 1, ' '.join(first_ct1), ' '.join(first_ct2), ' '.join(sec_ct1), ' '.join(sec_ct2)))
    out.append('</table>')
    return ''.join(out)

used_plain = {PT[i:i + 2] for i in range(0, 174, 2)}
used_ct = {CT[i:i + 2] for i in range(0, 174, 2)}

def digraph_table(kind):
    # kind 'enc': row = 1st plaintext letter, col = 2nd plaintext letter, cell = ciphertext pair
    # kind 'dec': row = 1st ciphertext letter, col = 2nd ciphertext letter, cell = plaintext pair
    out = ['<table class="dg"><tr><th>%s</th>' % ('p1\\p2' if kind == 'enc' else 'c1\\c2') + ''.join('<th>%s</th>' % c for c in G) + '</tr>']
    for a in G:
        cells = []
        for b in G:
            if kind == 'enc':
                v = encrypt(a + b); used = (a + b) in used_plain
            else:
                v = decrypt(a + b); used = (a + b) in used_ct
            cells.append('<td%s>%s</td>' % (' class="u"' if used else '', v))
        out.append('<tr><th>%s</th>%s</tr>' % (a, ''.join(cells)))
    out.append('</table>')
    return ''.join(out)

# ---------- thread ----------
def comment_rows():
    out = []
    order = ['t1_idsjxsf', 't1_idsmsxt', 't1_idsn460', 't1_idsoq5q', 't1_idssc1w', 't1_idsux9w', 't1_idsvpw8',
             't1_idtvnwb', 't1_idxsf2u', 't1_idy55s0', 't1_idtw3jx']
    cs = {c['id']: c for c in threads[k_codes]['comments']}
    for cid in order:
        c = cs[cid]
        body = esc(c['body']).replace('\n', '<br>')
        out.append('<tr><td class="mono small">%s</td><td><a href="https://www.reddit.com/user/%s/">u/%s</a></td><td class="n">%s</td><td>%s</td><td>%s</td></tr>'
                   % (c['created'][:16].replace('T', ' '), c['author'], c['author'], c['score'], '&nbsp;' * 3 * int(c['depth']) + ('&#8627; ' if int(c['depth']) else ''), body))
    for c in threads[k_cb]['comments']:
        body = esc(c['body']).replace('\n', '<br>')
        out.append('<tr class="cb"><td class="mono small">%s</td><td><a href="https://www.reddit.com/user/%s/">u/%s</a></td><td class="n">%s</td><td>%s</td><td><i>(r/CipherBrowser)</i> %s</td></tr>'
                   % (c['created'][:16].replace('T', ' '), c['author'], c['author'], c['score'], '&#8627; ' if int(c['depth']) else '', body))
    return ''.join(out)

post_text = threads[k_cb]['post_body_text'][0].split('\n')[0]

units = []
for i in range(0, 174, 2):
    units.append({'c': CT[i:i + 2], 'p': PT[i:i + 2], 'i': i})
units.append({'c': CT[174], 'p': PT[174], 'i': 174})

page = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>"This cipher solved a seven year old problem": a clockwise-reading Bifid hiding a Triscuit box blurb</title>
<style>
:root{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;
  --accent:#6b3fa0;--blue:#2a6f97;--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;
  --bad:#b42318;--bad-soft:#fde7e4;--row:#b4501a;--row-soft:#fde9d6;--col:#1f5f9a;--col-soft:#dcebf8;
  --mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header,main{max-width:1120px;margin:0 auto;padding:0 22px}
header{padding-top:28px}
h1{font-size:26px;margin:0 0 4px;letter-spacing:-.01em}
.sub{color:var(--muted);font-size:14px}
h2{font-size:21px;margin:0 0 8px}
h3{font-size:16px;margin:18px 0 6px}
section{margin-top:40px}
a{color:var(--blue)}
.status{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:12px}
.muted{color:var(--muted)} .small{font-size:13px}
code,.mono{font-family:var(--mono);font-size:13px}
code{background:var(--soft);padding:1px 5px;border-radius:4px}
.answer{border:1px solid var(--line);border-radius:10px;background:#fffef9;padding:16px 22px;margin-top:16px}
.answer .pt{font:600 19px/1.6 var(--mono);letter-spacing:.02em;color:#14532d}
.answer .hd{display:block;font:600 11px/1.2 -apple-system,Segoe UI,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#8a8f98;margin:10px 0 6px}
.answer .hd:first-child{margin-top:0}
.err{background:var(--bad-soft);color:var(--bad);border-radius:3px;padding:0 2px}
.kc{background:var(--warn-soft);border-radius:3px;padding:0 2px}
nav.toc{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 16px;margin-top:22px}
nav.toc ol{margin:4px 0;padding-left:22px;columns:2;column-gap:30px}
@media (max-width:700px){nav.toc ol{columns:1}}
.card{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 14px}
.note{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px}
.twocol{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:22px;align-items:start}
@media (max-width:820px){.twocol{grid-template-columns:1fr}}
table{border-collapse:collapse;background:var(--panel);border:1px solid var(--line);font-size:14px}
th,td{padding:5px 9px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}
table.full{width:100%;table-layout:auto}
table.thr td:last-child{overflow-wrap:anywhere}
table.thr td:first-child,table.thr td:nth-child(2){white-space:nowrap}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
td.L{font:700 18px var(--mono);color:var(--accent);text-align:center;width:44px}
tr.na td{opacity:.7}
tr.cb td{background:#f8f6ff}
tr.best td{background:var(--good-soft);font-weight:600}
table.sq td{font:700 26px var(--mono);width:52px;height:52px;text-align:center;vertical-align:middle;border:1px solid #cfc9bc}
table.sq th{text-align:center;vertical-align:middle}
table.lt td{vertical-align:middle}
.ctbox{font:15px/1.8 var(--mono);word-break:break-all;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 14px}
.dgwrap{overflow-x:auto;max-width:100%}
table.dg{font:12px var(--mono)}
table.dg th,table.dg td{padding:2px 4px;border:1px solid var(--line);text-align:center}
table.dg td.u{background:#ffe9a8;font-weight:700}
figure{margin:0}
figure img{max-width:100%;height:auto;border:1px solid var(--line);border-radius:8px;background:#fff}
figcaption{font-size:13px;color:var(--muted);margin-top:4px}
/* visualizer */
.viz{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:20px;align-items:start}
@media (max-width:860px){.viz{grid-template-columns:1fr}}
.units{display:flex;flex-wrap:wrap;gap:6px}
.unit{border:1px solid var(--line);border-radius:6px;background:var(--panel);padding:3px 6px;text-align:center;cursor:pointer;min-width:44px}
.unit .c{font:700 15px var(--mono);color:var(--col)}
.unit .p{font:700 15px var(--mono);color:#14532d}
.unit .d{font:10px var(--mono);color:var(--muted)}
.unit.on{outline:3px solid #f2b705;background:#fff8dc}
.unit.bad{border-color:var(--bad);background:var(--bad-soft)}
.side{position:sticky;top:10px}
.vsq{display:grid;grid-template-columns:repeat(5,44px);gap:3px;margin:6px 0}
.vsq div{height:44px;border:1px solid #cfc9bc;border-radius:4px;font:700 20px/42px var(--mono);text-align:center;background:#fff}
.vsq div.c{background:var(--col-soft);border-color:var(--col)}
.vsq div.p{background:var(--row-soft);border-color:var(--row)}
.vsq div.c.p{background:linear-gradient(135deg,var(--col-soft) 50%,var(--row-soft) 50%)}
.blk{display:inline-grid;grid-template-columns:repeat(2,38px);gap:2px;vertical-align:middle;margin:0 8px}
.blk span{height:34px;font:700 18px/34px var(--mono);text-align:center;border:1px solid #aaa;border-radius:3px}
.blk span.r{background:var(--row-soft)} .blk span.k{background:var(--col-soft)}
#vdetail{font-size:14px;min-height:170px}
.words{font:600 17px/1.9 var(--mono);margin-top:10px}
.words span{cursor:default}
/* codec */
.codec textarea{width:100%;min-height:90px;font:14px var(--mono);padding:8px;border:1px solid var(--line);border-radius:6px;background:#fff}
.codec .row{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;margin:8px 0}
.codec button{font:600 14px -apple-system,Segoe UI,sans-serif;padding:6px 14px;border-radius:6px;border:1px solid var(--accent);background:var(--accent);color:#fff;cursor:pointer}
.codec button.alt{background:#fff;color:var(--accent)}
.codec input[type=text],.codec select{font:14px var(--mono);padding:4px 6px;border:1px solid var(--line);border-radius:4px}
#cout{font:15px/1.6 var(--mono);word-break:break-all;background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:8px 12px;min-height:44px}
#cwork{font:12px/1.5 var(--mono);color:var(--muted);max-height:220px;overflow:auto;white-space:pre}
#csq{display:inline-block}
footer{max-width:1120px;margin:50px auto 40px;padding:0 22px;color:var(--muted);font-size:13px}
</style>
</head>
<body>
<header>
<h1>&ldquo;This cipher solved a seven year old problem&rdquo;: a clockwise-reading Bifid hiding a Triscuit box blurb</h1>
<div class="sub">r/CipherBrowser <a href="https://www.reddit.com/r/CipherBrowser/comments/vl08kw/this_cipher_solved_a_seven_year_old_problem/">vl08kw</a> by
<a href="https://www.reddit.com/user/notquitepsychotic/">u/notquitepsychotic</a>, crossposted to r/codes
<a href="https://www.reddit.com/r/codes/comments/vl228z/this_cipher_solved_a_seven_year_old_problem/">vl228z</a> by
<a href="https://www.reddit.com/user/NickSB2013/">u/NickSB2013</a> &middot; 26 June 2022 &middot; report 25 December 2026</div>
<div class="status">SOLVED: one consistent key decrypts all 175 letters (one slip by the encipherer)</div>

<div class="answer">
<span class="hd">Plaintext (word breaks added; K is written as C because the square has no K)</span>
<div class="pt">__PLAIN__</div>
<span class="hd">Intended text</span>
<div class="small">&ldquo;Our white winter wheat starts its journey in the Thumb of Michigan, where generations of family farmers grow and harvest the wheat
with care and consideration, making it primed for the Triscuit crackers you love.&rdquo;: the wheat blurb printed on Triscuit cracker boxes
(Mondel&#275;z International). The same wording appears in a <a href="https://martinsfoods.com/groceries/snacks/crackers/triscuit-vegan-original-with-sea-salt-whole-grain-wheat-crackers-85-oz-box.html">retailer listing for an 8.5&nbsp;oz Triscuit box</a>.</div>
<span class="hd">Method in one line</span>
<div>A Bifid of period 2 over the plain alphabetical 5&times;5 square without K. Write the row and column numbers of each plaintext pair as a 2&times;2 block (rows on top, columns below) and read the four digits <b>clockwise</b> from the top left (R1&nbsp;R2&nbsp;C2&nbsp;C1). That gives two new coordinates, which are the two ciphertext letters. A single leftover letter at the end reads R&nbsp;C, so it stays unchanged (the final E).</div>
<span class="hd">Status</span>
<div>Not solved in either thread (the r/codes post is still flaired <i>Unsolved</i>, and the OP declined to give hints). Solved here by a blind search over every way of regrouping the four coordinate digits, then confirmed with the unkeyed alphabetical square: of the 24 possible digit orders, only the clockwise one reads. One ciphertext letter is an encipherment slip: letter 40 is <b>S</b> where a correct encryption gives <b>X</b>, so it decrypts to <span class="err">THD</span> instead of THE.</div>
</div>

<nav class="toc"><b>Contents</b>
<ol>
<li><a href="#post">The post</a></li>
<li><a href="#transcription">Transcription</a></li>
<li><a href="#method">The method</a></li>
<li><a href="#key">Full key tables</a></li>
<li><a href="#viz">Visualizer (pair by pair)</a></li>
<li><a href="#codec">Encoder / decoder</a></li>
<li><a href="#how">How it was found</a></li>
<li><a href="#thread">The thread, comment by comment</a></li>
<li><a href="#sources">Sources &amp; credits</a></li>
<li><a href="#open">Open questions</a></li>
<li><a href="#files">Files</a></li>
</ol></nav>
</header>
<main>

<section id="post">
<h2>1. The post</h2>
<p>u/notquitepsychotic posted this text (no image) on 26 June 2022 at 08:41 UTC in r/CipherBrowser. Despite its name, that subreddit is about &ldquo;Cipher&rdquo;, an Ethereum browser app. Two hours later u/NickSB2013 crossposted it to r/codes (&ldquo;Cross-posted to a more active sub here&rdquo;).</p>
<blockquote class="card">__POST__</blockquote>
<p>The ciphertext follows the text as one block of 175 capital letters. The post has no picture; the figure below is mine and explains the method.</p>
<figure><img src="img/clockwise-bifid.png" alt="Alphabetical 5x5 square without K; the pair O U has coordinates 3,4 and 4,5, which read clockwise give 3 4 | 5 4, i.e. the ciphertext pair O Y" width="1500" height="1000" loading="lazy">
<figcaption>Figure: how one pair is enciphered (OU &rarr; OY, the first pair of the message). Coordinates are numbered 1&ndash;5.</figcaption></figure>
</section>

<section id="transcription">
<h2>2. Transcription</h2>
<div class="ctbox">__CT__</div>
<p class="small muted">175 letters, read from the post body in the saved r/CipherBrowser and r/codes pages. It is identical to the transcript u/NickSB2013 posted as a comment, so there are no uncertain readings. 24 distinct letters appear; K and Z do not. In pairs, with the lone final letter separated:</p>
<div class="ctbox">__CTPAIRS__</div>
</section>

<section id="method">
<h2>3. The method</h2>
<div class="twocol">
<div>
<p><b>Square</b> (no keyword): the alphabet in rows of five, K left out and written as C.</p>
__SQUARE__
<p><b>Encipher a pair</b> p1&nbsp;p2 with p1&nbsp;=&nbsp;(R1,C1) and p2&nbsp;=&nbsp;(R2,C2):</p>
<pre class="card mono">  R1  R2        read clockwise:  R1 R2 C2 C1
  C1  C2        ct1 = (R1, R2)   ct2 = (C2, C1)</pre>
<p><b>Decipher</b> a pair c1&nbsp;c2: c1&nbsp;=&nbsp;(a,b), c2&nbsp;=&nbsp;(c,d) &rArr; p1&nbsp;=&nbsp;(a,d), p2&nbsp;=&nbsp;(b,c).</p>
<p>Worked example, the first two pairs: <b>OU</b>: O&nbsp;=&nbsp;(3,4), U&nbsp;=&nbsp;(4,5) &rarr; 3&nbsp;4&nbsp;|&nbsp;5&nbsp;4 &rarr; O&nbsp;Y. <b>RW</b>: R&nbsp;=&nbsp;(4,2), W&nbsp;=&nbsp;(5,2) &rarr; 4&nbsp;5&nbsp;|&nbsp;2&nbsp;2 &rarr; U&nbsp;G. The ciphertext begins <code>OY UG</code>.</p>
</div>
<div>
<p><b>Relation to known ciphers.</b> This is Félix Delastelle&rsquo;s <a href="https://en.wikipedia.org/wiki/Bifid_cipher">Bifid</a> (c.&nbsp;1895) with period&nbsp;2 and one change. The standard Bifid reads the row line and then the column line, both left to right (R1&nbsp;R2&nbsp;C1&nbsp;C2). Here the column line is read right to left, so the digits are taken in a loop around the 2&times;2 block. Equivalently, the second ciphertext letter is looked up in the <i>transposed</i> square. With an odd length the last block holds a single letter, whose loop R&nbsp;C gives the letter back unchanged. That is why the message ends in a plain <b>E</b> (&hellip;YOU LOV&nbsp;+&nbsp;E).</p>
<p><b>Why the thread saw an even/odd anomaly.</b> Every ciphertext letter at an even position (1st of a pair) is built from two <i>row</i> numbers. Every letter at an odd position is built from two <i>column</i> numbers. English uses rows and columns of the alphabetical square unevenly, so the two positions have different letter frequencies. That is exactly what u/codewarrior0 measured (O occurs 12&times; at even positions and 4&times; at odd ones; J and Y only odd; N and P only even). It is also a fixed digraphic substitution, which is why the same plaintext 6-gram (ON THE?) &hellip; no: the repeated <code>QBRTNO</code> is the plaintext <code>GENERA</code>/<code>DERATI</code>? See the visualizer: the repeat is __REPEAT__.</p>
<p><b>Does it already exist?</b> (the OP&rsquo;s question). It belongs to the Bifid family: a fixed digraphic substitution of 625 pairs with no fillers, no I/J merging, and it handles odd lengths and doubled letters. In the &ldquo;simplest form&rdquo; posted (unkeyed square) it has no key at all. With a keyed square it would still be a fixed digraphic cipher, which a hill-climbing search breaks at this length. The search that found it here did not assume the square.</p>
</div>
</div>
</section>

<section id="key">
<h2>4. Full key tables</h2>
<p>The key is the square shown above. Because the square is used for both coordinates, renumbering its rows and columns with the <i>same</i> permutation gives an equivalent key (my blind search first returned such a relabelled square, see <a href="#how">&sect;7</a>). The tables below use the plain alphabetical numbering.</p>
<h3>Letter &rarr; coordinates, and the ciphertext letters each plaintext letter can lead to</h3>
__LETTERS__
<h3>Encryption table: plaintext pair &rarr; ciphertext pair (rows = 1st letter, columns = 2nd letter)</h3>
<p class="small muted">Highlighted cells are the 67 distinct pairs that occur in this message.</p>
<div class="dgwrap">__ENC__</div>
<h3>Decryption table: ciphertext pair &rarr; plaintext pair (rows = 1st letter, columns = 2nd letter)</h3>
<p class="small muted">Highlighted cells are the ciphertext pairs that occur in this message. Single letters (the odd last letter) map to themselves.</p>
<div class="dgwrap">__DEC__</div>
</section>

<section id="viz">
<h2>5. Visualizer</h2>
<p class="small muted">Hover over (or tap) a pair. Blue cells mark the ciphertext letters and orange cells the plaintext letters in the square; the 2&times;2 block shows the coordinate digits. The red pair is the encipherer&rsquo;s slip.</p>
<div class="viz">
<div><div class="units" id="units"></div>
<div class="words" id="words"></div></div>
<div class="side card"><div class="vsq" id="vsq"></div><div id="vdetail">Hover over a pair.</div></div>
</div>
</section>

<section id="codec">
<h2>6. Encoder / decoder</h2>
<div class="codec card">
<div class="row"><label>Keyword for the square (blank = alphabetical, as in this message): <input type="text" id="kw" size="16" value=""></label>
<label>Missing letter: <select id="omit"><option value="K">K &rarr; C (this message)</option><option value="J">J &rarr; I</option></select></label>
<label>Reading order: <select id="order"><option value="cw">clockwise R1 R2 C2 C1 (this message)</option><option value="bifid">standard Bifid-2 R1 R2 C1 C2</option></select></label></div>
<textarea id="cin">__CT__</textarea>
<div class="row"><button id="bdec">Decrypt</button><button id="benc" class="alt">Encrypt</button><label><input type="checkbox" id="showwork"> show working</label><span id="csq" class="mono small"></span></div>
<div id="cout"></div>
<div id="cwork"></div>
</div>
</section>

<section id="how">
<h2>7. How it was found</h2>
<h3>7.1 Statistics of the ciphertext</h3>
<table class="full">
<tr><th>measure</th><th>value</th><th>reading</th></tr>
<tr><td>length, alphabet</td><td class="mono">175 letters, 24 distinct (no K, Z)</td><td>odd length, so a digraphic cipher would leave one letter over; 24&ndash;25 symbols suggests a 5&times;5 square</td></tr>
<tr><td>index of coincidence</td><td class="mono">0.0479 (&times;26 = 1.24)</td><td>between English (1.73) and random (1.00): flattened, as in Playfair, four-square and Bifid</td></tr>
<tr><td>even vs odd letter counts</td><td class="mono">&chi;&sup2; = 39.8, permutation p = 0.010</td><td>the two halves have different alphabets (u/codewarrior0&rsquo;s observation); periods 3, 4, 5 show nothing (p 0.16&ndash;0.46)</td></tr>
<tr><td>distinct pairs at even alignment</td><td class="mono">67 of 87</td><td>English plaintext pairs: 66.6 &plusmn; 3.8; shuffled ciphertext: 78.8; odd alignment: 76. <b>A fixed pair-for-pair substitution</b> starting at letter 1</td></tr>
<tr><td>doubled letters</td><td class="mono">2 inside pairs (SS, VV), 7 across pairs</td><td>rules out Playfair (which never outputs a doubled pair)</td></tr>
<tr><td>repeats</td><td class="mono">QBRTNO at letters 65 and 127 (distance 62)</td><td>pair-aligned, i.e. a repeated plaintext 6-gram (__REPEATPT__)</td></tr>
<tr><td>reversed pairs (XY and YX both present)</td><td class="mono">4</td><td>English/Playfair &asymp; 7.6, four-square/two-square/Bifid-2 &asymp; 3.2&ndash;3.9</td></tr>
</table>
<h3>7.2 Simulations (English text from Project Gutenberg, 400 trials each, 174 letters)</h3>
<table class="full">
<tr><th>system</th><th class="n">IC&times;26</th><th class="n">even</th><th class="n">odd</th><th class="n">&chi;&sup2; even/odd</th><th class="n">doubles in pairs</th><th class="n">letters used</th></tr>
<tr class="best"><td>observed</td><td class="n">1.24</td><td class="n">1.27</td><td class="n">1.46</td><td class="n">39.8</td><td class="n">2</td><td class="n">24</td></tr>
<tr class="best"><td>clockwise Bifid-2, alphabetical square (the solution)</td><td class="n">1.23</td><td class="n">1.44</td><td class="n">1.32</td><td class="n">44.6</td><td class="n">3.2</td><td class="n">24.6</td></tr>
<tr><td>clockwise Bifid-2, keyed square</td><td class="n">1.19</td><td class="n">1.34</td><td class="n">1.34</td><td class="n">43.8</td><td class="n">3.3</td><td class="n">24.7</td></tr>
<tr><td>standard Bifid-2</td><td class="n">1.19</td><td class="n">1.35</td><td class="n">1.34</td><td class="n">44.3</td><td class="n">3.4</td><td class="n">24.8</td></tr>
<tr><td>four-square</td><td class="n">1.20</td><td class="n">1.37</td><td class="n">1.38</td><td class="n">47.4</td><td class="n">3.2</td><td class="n">24.7</td></tr>
<tr><td>two-square</td><td class="n">1.20</td><td class="n">1.34</td><td class="n">1.34</td><td class="n">42.0</td><td class="n">3.4</td><td class="n">24.7</td></tr>
<tr><td>Playfair</td><td class="n">1.30</td><td class="n">1.36</td><td class="n">1.35</td><td class="n">30.4</td><td class="n">0.0</td><td class="n">24.5</td></tr>
<tr><td>Bifid period 5 / 7 / 10</td><td class="n">1.18&ndash;1.19</td><td class="n">1.19</td><td class="n">1.19</td><td class="n">24</td><td class="n">3.6</td><td class="n">24.8</td></tr>
<tr><td>Vigen&egrave;re period 5 / 10 / 31</td><td class="n">1.15 / 1.07 / 1.02</td><td class="n">&ndash;</td><td class="n">&ndash;</td><td class="n">25&ndash;35</td><td class="n">3.4</td><td class="n">25.7&ndash;26</td></tr>
<tr><td>two alternating simple substitutions</td><td class="n">1.35</td><td class="n">1.69</td><td class="n">1.70</td><td class="n">69.3</td><td class="n">3.4</td><td class="n">24.6</td></tr>
<tr><td>Hill 2&times;2 / sum&ndash;difference digraphs</td><td class="n">1.05&ndash;1.10</td><td class="n">1.13&ndash;1.18</td><td class="n">1.10&ndash;1.14</td><td class="n">31&ndash;37</td><td class="n">3.8&ndash;13</td><td class="n">25.9</td></tr>
<tr><td>Trifid period 2</td><td class="n">1.15</td><td class="n">1.33</td><td class="n">1.32</td><td class="n">50.3</td><td class="n">3.2</td><td class="n">26.5</td></tr>
</table>
<p class="small muted">The columns &ldquo;even&rdquo; and &ldquo;odd&rdquo; are the IC&times;26 of each half. The square-based digraphic systems match; arithmetic digraphs and periodic polyalphabetics do not.</p>
<h3>7.3 Searches, with scores</h3>
<p>Scores are the AZdecrypt 5-gram score per 5-gram (&times; entropy<sup>0.75</sup>) used by my simulated-annealing solver <code>work/sqsolve.c</code>. On 174 letters, English scores about 148 and the best junk keys score 90&ndash;118. Every model was first run on planted ciphertexts of the same length.</p>
<table class="full">
<tr><th>hypothesis</th><th>search</th><th class="n">best on this ciphertext</th><th>control (planted, same length)</th></tr>
<tr><td>~60 cipher types in Sam Blake&rsquo;s <i>colossus</i> (<code>-type all</code>, 175 letters: Vigen&egrave;re family, Quagmires, autokey, Gromark, Nicodemus, transpositions, Hill, Bifid/Trifid, homophonic, &hellip;)</td><td>default budgets</td><td class="n">nothing readable; top hits were gamed (Fractionated Morse &minus;3.51, 20 independent alphabets &minus;3.76) or junk (&le; &minus;5.2)</td><td>English &asymp; &minus;4.8 on that scale</td></tr>
<tr><td>Hill 2&times;2 (affine, A=0 and A=1)</td><td>exhaustive rows &times; top-150 combination</td><td class="n">&minus;6.82 quadgram/letter</td><td>English &minus;4.08</td></tr>
<tr><td>Four-square, alphabetical plaintext squares</td><td>K/Z omitted &times; pair order &times; alignment, 12 &times; 1M</td><td class="n">118.1</td><td>solved, 148.8</td></tr>
<tr><td>Bifid period 2 (standard reading)</td><td>8 variants &times; 16 &times; 1M</td><td class="n">94.7</td><td>solved, 148.8</td></tr>
<tr><td>Playfair without fillers, 4 rules for doubled letters</td><td>8 variants, 16&times;1M and 2&times;8M</td><td class="n">96.3</td><td>solved in 5/8 runs (139&ndash;148)</td></tr>
<tr><td>Two-square, horizontal and vertical (incl. transparency variants)</td><td>48 runs &times; 3 &times; 8M</td><td class="n">117.7</td><td>solved in 2/8 runs (a weak negative; colossus&rsquo;s own tests use 300&ndash;900 letters)</td></tr>
<tr><td>Four-square with all four squares keyed</td><td>&ndash;</td><td class="n">not tested</td><td>plants stall at 128&ndash;134, so a blind test is meaningless at 174 letters</td></tr>
<tr class="best"><td><b>Generic period-2 fractionation</b>: the 4 coordinate digits (R1 C1 R2 C2) regrouped in any of the 24 orders; one keyed square, or alphabetical in + keyed out (one or two squares)</td><td>24 &times; 3 &times; 2, 8 &times; 1M each (about 3&nbsp;min)</td><td class="n"><b>138.8</b>: order R1&nbsp;R2&nbsp;C2&nbsp;C1 with one square (and its transposed twin); next best 122.1</td><td>Bifid-2 and four-square plants recovered through the same model</td></tr>
</table>
<h3>7.4 Confirmation</h3>
<p>The winning square came out as <code>GBMRW FALQV HCNSX IDOTY JEPUZ</code>. Read by columns, that is <code>GFHIJ BACDE MLNOP RQSTU WVXYZ</code>: the alphabetical square with rows 1&harr;2 and columns 1&harr;2 swapped. Swapping the same row and column labels gives an equivalent key, so the true key is just the unkeyed alphabet without K. With that square fixed, I decrypted the text under all 24 digit orders (<code>work/verify_clockwise.py</code>). Only the clockwise order gives words, and it gives all of them. Re-encrypting the intended text (<code>work/clockwise_cipher.py</code>) reproduces the ciphertext letter for letter except position 40 (S for X). In letters 39&ndash;40 (the pair H<b>E</b> of IN T<b>HE</b> THUMB) the encipherer took E&rsquo;s column as 4 instead of 5, giving FS where FX was due.</p>
</section>

<section id="thread">
<h2>8. The thread, comment by comment</h2>
<p class="small muted">From the saved r/codes page (11 comments, matching the post&rsquo;s comment count) and the r/CipherBrowser page (2 comments). Times are UTC.</p>
<table class="full thr">
<tr><th>time</th><th>user</th><th class="n">score</th><th></th><th>comment</th></tr>
__COMMENTS__
</table>
<p>Nobody posted a solution. The OP never revealed the method, and the r/codes flair is still <i>Unsolved</i>. The useful observations were u/codewarrior0&rsquo;s even/odd analysis and his remark that such anomalies come from &ldquo;bigraphic or bipartite systems &hellip; that use a grid alphabet&rdquo;. u/NickSB2013&rsquo;s question &ldquo;Bifid style?&rdquo; was closest; the OP said that some comments were &ldquo;asking the right questions&rdquo;.</p>
</section>

<section id="sources">
<h2>9. Sources &amp; credits</h2>
<ul>
<li>Original post: <a href="https://www.reddit.com/r/CipherBrowser/comments/vl08kw/this_cipher_solved_a_seven_year_old_problem/">r/CipherBrowser vl08kw</a>, <a href="https://www.reddit.com/user/notquitepsychotic/">u/notquitepsychotic</a> (the cipher&rsquo;s author), 2022-06-26 08:41 UTC.</li>
<li>Crosspost: <a href="https://www.reddit.com/r/codes/comments/vl228z/this_cipher_solved_a_seven_year_old_problem/">r/codes vl228z</a>, <a href="https://www.reddit.com/user/NickSB2013/">u/NickSB2013</a>, 2022-06-26 10:48 UTC (transcript comment, Bifid question).</li>
<li><a href="https://www.reddit.com/user/codewarrior0/">u/codewarrior0</a>: even/odd frequency analysis, IOC per half, the QBRTNO repeat, the &ldquo;grid alphabet&rdquo; diagnosis (comments of 2022-06-26; chart at <a href="https://imgur.com/a/9Fkszy8">imgur.com/a/9Fkszy8</a>, not fetched).</li>
<li><a href="https://www.reddit.com/user/YefimShifrin/">u/YefimShifrin</a>: asked whether the alphabet switches with even/odd position, and asked the OP for a hint (2022-06-26/27).</li>
<li>Both thread pages were saved by the user (2026-12-25) and are the source used here (<code>src/reddit-saved/</code>). The Arctic Shift API (&ldquo;Technical difficulties&rdquo; / redirect loop) and the Wayback CDX for the thread URLs (&ldquo;Temporarily Offline&rdquo;) were unavailable that day. The only Wayback capture of the OP&rsquo;s profile (2024-12-02) shows no other cipher posts.</li>
<li>Plaintext source: Triscuit box copy (Mondel&#275;z International). The same wording is in the <a href="https://martinsfoods.com/groceries/snacks/crackers/triscuit-vegan-original-with-sea-salt-whole-grain-wheat-crackers-85-oz-box.html">Martin&rsquo;s Foods listing for Triscuit Original 8.5&nbsp;oz</a>. Background: <a href="https://msutoday.msu.edu/news/2021/02/msu-and-triscuits">MSU Today, &ldquo;MSU and Triscuits&rdquo; (Feb 2021)</a>, <a href="https://snackworks.com/meet-our-farmers/">Triscuit &ldquo;Meet our farmers&rdquo;</a>.</li>
<li>Bifid: F&eacute;lix Delastelle; <a href="https://en.wikipedia.org/wiki/Bifid_cipher">Wikipedia: Bifid cipher</a>.</li>
<li>Tools: Sam Blake&rsquo;s <i>colossus</i> solver (local copy), the AZdecrypt 5-gram table by jarlve (<code>5-grams_english_jarlve_reddit_v1912</code>), and Project Gutenberg texts (<a href="https://www.gutenberg.org/ebooks/1342">1342</a>, <a href="https://www.gutenberg.org/ebooks/84">84</a>, <a href="https://www.gutenberg.org/ebooks/2701">2701</a>, <a href="https://www.gutenberg.org/ebooks/1661">1661</a>, <a href="https://www.gutenberg.org/ebooks/98">98</a>) for simulations and plants.</li>
<li>Decipherment: this report (2026-12-25).</li>
</ul>
</section>

<section id="open">
<h2>10. Open questions</h2>
<ul>
<li><b>The &ldquo;specific list of criteria&rdquo;</b> was never stated. The scheme does meet several plausible ones: letters in, letters out; same length; no padding or nulls; odd lengths and doubled letters handled; no I/J merge; flattened single-letter frequencies; easy to do in your head with the plain alphabet.</li>
<li><b>&ldquo;The simplest form of it without showing its bones&rdquo;</b> probably means the unkeyed square, and perhaps period&nbsp;2. A fuller version might use a keyword square, or longer blocks read in a loop (a Bifid with boustrophedon reading of the column line).</li>
<li>Whether this exact reading order has been published under a name. I know it only as a variant of Delastelle&rsquo;s Bifid; ACA&rsquo;s Bifid reads both lines left to right.</li>
<li>The OP mentions a version given to a coworker earlier in 2022; it was never posted.</li>
</ul>
</section>

<section id="files">
<h2>11. Files</h2>
<ul class="small">
<li><code>src/reddit-saved/threads.json</code>, <code>threads.txt</code>: post text and all comments extracted from the two saved pages (<code>work/extract_threads.py</code>).</li>
<li><code>results/ciphertext.txt</code>, <code>results/decryption.txt</code>: ciphertext, decryption and the error check.</li>
<li><code>work/clockwise_cipher.py</code>: encoder/decoder and verification; <code>work/verify_clockwise.py</code>: all 24 digit orders with the alphabetical square.</li>
<li><code>work/sqsolve.c</code>: annealing solver (four-square, keyed four-square, two-square H/V, Playfair variants, Bifid-2, generic 4-digit permutation); <code>work/plant_sq.py</code>, <code>work/plant_pf.py</code>: planted controls.</li>
<li><code>work/stats.py</code>, <code>work/sim_stats.py</code>, <code>work/hill2.py</code>: statistics, simulations, Hill attack. Run logs: <code>results/*_runs.txt</code>, <code>results/hill2_top.txt</code>, <code>results/colossus_all_175.txt.gz</code>.</li>
<li><code>img/clockwise-bifid.png</code>: method figure (<code>work/make_figure.py</code>).</li>
</ul>
</section>
</main>
<footer>Report generated by <code>work/build_report.py</code>. Ciphertext &copy; its author; the plaintext is a short quotation of Triscuit packaging copy.</footer>

<script>
const G='ABCDEFGHIJLMNOPQRSTUVWXYZ';
const CT='__CTRAW__';
const UNITS=__UNITS__;
const ERRIDX=38;
function pos(sq,ch){const i=sq.indexOf(ch);return [Math.floor(i/5),i%5];}
function decPair(sq,a,b,order){const [r1,r2]=pos(sq,a);const [x,y]=pos(sq,b);
  if(order==='cw') return sq[r1*5+y]+sq[r2*5+x];   // ct2=(C2,C1)
  return sq[r1*5+x]+sq[r2*5+y];}                   // ct2=(C1,C2)
function encPair(sq,p,q,order){const [r1,c1]=pos(sq,p);const [r2,c2]=pos(sq,q);
  return sq[r1*5+r2]+(order==='cw'?sq[c2*5+c1]:sq[c1*5+c2]);}
function makeSquare(kw,omit){const al='ABCDEFGHIJKLMNOPQRSTUVWXYZ'.replace(omit,'');let s='';
  const sub=omit==='K'?'C':'I';
  for(const ch of (kw.toUpperCase()+al)){let c=ch===omit?sub:ch;if(al.includes(c)&&!s.includes(c))s+=c;}return s;}
function clean(t,omit){const sub=omit==='K'?'C':'I';return t.toUpperCase().replace(/[^A-Z]/g,'').split(omit).join(sub);}
function run(t,mode,sq,order){const out=[],work=[];
  for(let i=0;i+1<t.length;i+=2){const a=t[i],b=t[i+1];
    const r=mode==='dec'?decPair(sq,a,b,order):encPair(sq,a,b,order);out.push(r);
    const P=mode==='dec'?[a,b]:[r[0],r[1]],Q=mode==='dec'?[r[0],r[1]]:[a,b];
    const [R1,C1]=pos(sq,Q[0]),[R2,C2]=pos(sq,Q[1]);
    work.push(a+b+' -> '+r+'   plain '+Q.join('')+' = ('+(R1+1)+','+(C1+1)+')('+(R2+1)+','+(C2+1)+')  cipher '+P.join(''));}
  if(t.length%2){out.push(t[t.length-1]);work.push(t[t.length-1]+' -> '+t[t.length-1]+'   (single last letter: R C read back unchanged)');}
  return [out.join(''),work.join('\n')];}
function codec(mode){const omit=document.getElementById('omit').value;const sq=makeSquare(document.getElementById('kw').value,omit);
  const order=document.getElementById('order').value;const t=clean(document.getElementById('cin').value,omit);
  const [o,w]=run(t,mode,sq,order);document.getElementById('cout').textContent=o;
  document.getElementById('cwork').textContent=document.getElementById('showwork').checked?w:'';
  document.getElementById('csq').textContent='square: '+sq.match(/.{5}/g).join(' ');}
document.getElementById('bdec').onclick=()=>codec('dec');
document.getElementById('benc').onclick=()=>codec('enc');
document.getElementById('showwork').onchange=()=>{if(document.getElementById('cout').textContent)codec(window._lastmode||'dec');};
document.getElementById('bdec').addEventListener('click',()=>window._lastmode='dec');
document.getElementById('benc').addEventListener('click',()=>window._lastmode='enc');
// visualizer
const vsq=document.getElementById('vsq');
for(let i=0;i<25;i++){const d=document.createElement('div');d.textContent=G[i];d.id='q'+i;vsq.appendChild(d);}
const ub=document.getElementById('units');
UNITS.forEach((u,k)=>{const d=document.createElement('div');d.className='unit'+(u.i===ERRIDX?' bad':'');
  d.innerHTML='<div class="c">'+u.c+'</div><div class="p">'+u.p+'</div><div class="d">'+(u.i+1)+'</div>';
  d.onmouseenter=d.onclick=()=>show(k,d);ub.appendChild(d);});
function show(k,el){document.querySelectorAll('.unit.on').forEach(x=>x.classList.remove('on'));el.classList.add('on');
  for(let i=0;i<25;i++)document.getElementById('q'+i).className='';
  const u=UNITS[k];let h='';
  for(const ch of u.c)document.getElementById('q'+G.indexOf(ch)).classList.add('c');
  for(const ch of u.p)document.getElementById('q'+G.indexOf(ch)).classList.add('p');
  if(u.c.length===2){const [a,b]=pos(G,u.c[0]);const [c,d]=pos(G,u.c[1]);
    h='<b>Letters '+(u.i+1)+'&ndash;'+(u.i+2)+'</b><br>cipher <b>'+u.c+'</b>: '+u.c[0]+' = ('+(a+1)+','+(b+1)+'), '+u.c[1]+' = ('+(c+1)+','+(d+1)+')<br>'+
      'clockwise digits R1 R2 C2 C1 = '+(a+1)+' '+(b+1)+' '+(c+1)+' '+(d+1)+'<br>'+
      '<span class="blk"><span class="r">'+(a+1)+'</span><span class="r">'+(b+1)+'</span><span class="k">'+(d+1)+'</span><span class="k">'+(c+1)+'</span></span>'+
      ' &rArr; plain <b>'+u.p+'</b> = ('+(a+1)+','+(d+1)+') ('+(b+1)+','+(c+1)+')';
    if(u.i===ERRIDX)h+='<br><span class="err">Encipherer&rsquo;s slip: the intended pair HE would give FX; the ciphertext has FS (E read as column 4 instead of 5).</span>';
  } else h='<b>Letter 175</b><br>single last letter: digits R C read back unchanged, so cipher <b>'+u.c+'</b> = plain <b>'+u.p+'</b>';
  document.getElementById('vdetail').innerHTML=h;}
// words line
const WORDS=__WORDS__;const wd=document.getElementById('words');
wd.innerHTML=WORDS.map(w=>w==='THD'?'<span class="err">THD</span>':(w==='MACING'||w==='CRACCERS'?'<span class="kc">'+w+'</span>':w)).join(' ');
codec('dec');
</script>
</body>
</html>
'''

# repeated plaintext under QBRTNO
rep_pt = PT[64:70]
plain_html = ' '.join('<span class="err">THD</span>' if w == 'THD' else ('<span class="kc">%s</span>' % w if w in ('MACING', 'CRACCERS') else w) for w in lit_words)
ctpairs = ' '.join(CT[i:i + 2] for i in range(0, 174, 2)) + ' &nbsp;' + CT[174]
page = page.replace('It is also a fixed digraphic substitution, which is why the same plaintext 6-gram (ON THE?) &hellip; no: the repeated <code>QBRTNO</code> is the plaintext <code>GENERA</code>/<code>DERATI</code>? See the visualizer: the repeat is __REPEAT__.',
                    'Because it is a fixed digraphic substitution, the repeated pair-aligned <code>QBRTNO</code> at letters 65 and 127 is a repeated plaintext 6-gram: __REPEAT__.')
page = page.replace('__REPEAT__', '<code>%s</code> in GENE<b>RATION</b>S and CONSIDE<b>RATION</b>' % rep_pt)
page = page.replace('__REPEATPT__', rep_pt)
page = (page.replace('__PLAIN__', plain_html)
        .replace('__POST__', esc(post_text))
        .replace('__CTPAIRS__', ctpairs)
        .replace('__CTRAW__', CT)
        .replace('__CT__', CT)
        .replace('__SQUARE__', square_html())
        .replace('__LETTERS__', letter_table())
        .replace('__ENC__', digraph_table('enc'))
        .replace('__DEC__', digraph_table('dec'))
        .replace('__COMMENTS__', comment_rows())
        .replace('__UNITS__', json.dumps(units))
        .replace('__WORDS__', json.dumps(lit_words)))
open(os.path.join(ROOT, 'index.html'), 'w').write(page)
print('wrote index.html', len(page), 'bytes; repeat =', rep_pt)
