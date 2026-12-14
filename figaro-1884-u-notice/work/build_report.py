"""Build ../index.html from data/ and results/.
usage: python3.11 -I build_report.py"""
import json, os, html, collections
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..')
AL = '012345678abcdefghjklmnprst'; MKEY = 'lbfcdieamgpnkrtywvzxhjuoqs'
K = dict(zip(AL, MKEY))
dec = json.load(open(os.path.join(D, 'results', 'decryptions.json')))
ex = json.load(open(os.path.join(D, 'results', 'experiments.json')))
byimg = {r['img']: r for r in dec}
esc = html.escape

# symbol counts in the OCR corpus (noisy, for orientation only)
cnt = collections.Counter()
for l in open(os.path.join(D, 'results', 'ocr_unique_clean.tsv')):
    for c in l.split('\t')[-1].strip():
        if c != ' ': cnt['0' if c == 'o' else c] += 1
tot = sum(cnt.values())

def interlinear(r, glosses=None, mark=None):
    cells = []
    for i, (g, p) in enumerate(zip(r['groups'], r['plain'])):
        gl = glosses[i] if glosses else ''
        cls = ' class="g flag"' if mark and i in mark else ' class="g"'
        cells.append(f'<div{cls}><div class="c">{esc(g)}</div><div class="p">{esc(p)}</div>'
                     f'<div class="w">{esc(gl)}</div></div>')
    return '<div class="il">' + ''.join(cells) + '</div>'

U = byimg['18840119-U.jpg']
gl_U = ['impr[udent]? / imp[o]?', 'wr[ite]', 'love', 'all', 'same', 'I', 'wr[ite]', 'daily', 'pack', 'next', 'week']
U27 = byimg['18860127-U.jpg']
gl_27 = ['mo[n]', 'vr[ai]', 'ci[el]', 'bl[eu]', 'est', 'ma', '? (Tl[y]?)', 'ma', '?', '?', 'que', "j'adore"]

key_rows = ''.join(f'<tr><td class="L">{c}{" / o" if c == "0" else ""}</td><td class="L">{K[c]}</td>'
                   f'<td class="n">{cnt[c]}</td><td class="n">{100*cnt[c]/tot:.1f}%</td></tr>' for c in AL)
inv = {v: k for k, v in K.items()}
inv_rows = ''.join(f'<tr><td class="L">{p}</td><td class="L">{inv[p]}{" (or o)" if p == "l" else ""}</td></tr>'
                   for p in 'abcdefghijklmnopqrstuvwxyz')

sib_rows = ''
for r in dec:
    sib_rows += (f'<tr><td>{r["date"]}</td><td class="L">{esc(r["heading"])}</td>'
                 f'<td class="mono">{esc(" ".join(r["groups"]))}</td><td class="mono">{esc(" ".join(r["plain"]))}</td>'
                 f'<td>{esc(r["mueller"])}</td><td><a href="img/{r["img"]}">image</a></td></tr>')

sub_rows = ''
for s in ex['subsets']:
    acc = s['tokacc']
    acc = ', '.join(f'{100*a:.0f}%' for a in acc) if isinstance(acc, list) else f'{100*acc:.0f}%'
    sub_rows += f'<tr><td>{esc(s["set"])}</td><td class="n">{s["symbols"]}</td><td class="n">{acc}</td></tr>'
pl_rows = ''.join(f'<tr><td>planted control: Gutenberg French/English, random key</td><td class="n">{p["letters"]}</td>'
                  f'<td class="n">{", ".join(f"{100*a:.0f}%" for a in p["tokacc"])}</td></tr>' for p in ex['planted'])
full = ex['full']
presets = {r['img'][:-4]: ' '.join(r['groups']) for r in dec}

page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Le Figaro “U” notice, 19 January 1884: one-table substitution, read</title>
<style>
:root{{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;--accent:#2f6b55;--blue:#2a6f97;
--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;--bad:#b42318;--bad-soft:#fde4e1;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}}
@media (prefers-color-scheme:dark){{:root{{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;--soft:#22272c;--accent:#7cc4a6;
--blue:#6db3dc;--good:#6cc08b;--good-soft:#1c3025;--warn:#e0b050;--warn-soft:#3a3018;--bad:#f0857a;--bad-soft:#3a1f1c}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
header,main{{max-width:1120px;margin:0 auto;padding:0 22px}} header{{padding-top:26px}}
h1{{font-size:26px;margin:0 0 4px;letter-spacing:-.01em}} h2{{font-size:21px;margin:0 0 8px}} h3{{font-size:16px;margin:18px 0 6px}}
section{{margin-top:38px}} a{{color:var(--blue)}} .sub{{color:var(--muted);font-size:14px}}
nav.toc{{margin-top:12px;font-size:13.5px;color:var(--muted)}} nav.toc a{{margin-right:10px}}
.status{{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:10px}}
.muted{{color:var(--muted)}} .small{{font-size:13px}} .mono{{font-family:var(--mono)}}
code{{font-family:var(--mono);background:var(--soft);padding:1px 5px;border-radius:4px;font-size:13px}}
pre{{font-family:var(--mono);font-size:13px;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px 14px;overflow:auto;white-space:pre-wrap}}
.note{{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px;margin:12px 0}}
.ok{{background:var(--good-soft);border-left:4px solid var(--good);padding:8px 12px;border-radius:4px;font-size:14px;margin:12px 0}}
table.t{{border-collapse:collapse;width:100%;background:var(--panel);border:1px solid var(--line);font-size:14px}}
table.t th,table.t td{{padding:5px 9px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}}
table.t th{{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}}
td.n{{text-align:right;font-family:var(--mono)}} td.L{{font:700 15px var(--mono);text-align:center;white-space:nowrap}}
.twocol{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:22px;align-items:start}}
@media (max-width:860px){{.twocol{{grid-template-columns:1fr}}}}
figure{{margin:0}} figure img{{max-width:100%;border:1px solid var(--line);border-radius:6px;background:#fff}}
figcaption{{font-size:12.5px;color:var(--muted);margin-top:4px}}
.hero{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin-top:16px}}
.plain{{font:italic 22px/1.4 Georgia,serif;margin:10px 0 4px}}
.trans{{font-size:15px;color:var(--muted)}}
.il{{display:flex;flex-wrap:wrap;gap:6px 6px;margin:10px 0}}
.g{{border:1px solid var(--line);border-radius:6px;padding:4px 8px;background:var(--bg);text-align:center;min-width:44px}}
.g .c{{font:700 18px var(--mono);color:var(--bad)}} .g .p{{font:700 17px var(--mono);color:var(--good)}} .g .w{{font:12.5px Georgia,serif;font-style:italic;color:var(--muted)}}
.g.flag{{border-color:var(--warn);background:var(--warn-soft)}}
button{{font:inherit;font-size:13px;padding:4px 10px;border-radius:6px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer;margin:2px}}
textarea{{width:100%;min-height:70px;font:14px var(--mono);background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:8px}}
.out{{font:15px var(--mono);background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:8px;min-height:2.2em;white-space:pre-wrap}}
.keygrid{{display:grid;grid-template-columns:repeat(13,1fr);gap:3px;margin:8px 0}}
.keygrid div{{border:1px solid var(--line);border-radius:5px;text-align:center;padding:3px 0;background:var(--panel)}}
.keygrid b{{display:block;font:700 16px var(--mono);color:var(--bad)}} .keygrid i{{display:block;font:700 16px var(--mono);font-style:normal;color:var(--good)}}
</style>
</head>
<body>
<header>
<h1>Le Figaro “U” notice of 19 January 1884</h1>
<div class="sub">cyphersolver.com Unsolved Catalogue no. 7237 · personal column (<i>Petite correspondance</i>) of <i>Le Figaro</i>, Saturday 19 January 1884 · report of 2026-12-13</div>
<div class="status">Read: an English love note in a one-table substitution used by one writer in 166 notices (1881–1887)</div>
<nav class="toc"><a href="#result">Result</a><a href="#source">Source</a><a href="#key">Key</a><a href="#check">Independent check</a>
<a href="#first">The first group</a><a href="#series">The series</a><a href="#u27">27 Jan 1886</a><a href="#tool">Decoder</a><a href="#how">How it was found</a><a href="#credits">Credits</a></nav>
</header>
<main>
<section id="result" style="margin-top:14px">
<div class="hero">
<figure><img src="img/18840119-U.jpg" alt="Printed notice: U 58bc he orj6 700 t786 5 he 4750g b73d c6lf h66d."></figure>
{interlinear(U, gl_U, mark={0})}
<div class="plain">“Impr[udent] (or Imp[ossible]) wr[ite]. Love all same. I wr[ite] daily. Pack next week.”</div>
<div class="trans">[It is] imprudent / impossible [for you to] write. [I] love [you] all the same. I write daily. [I] pack next week.</div>
</div>
<p>The notice is a simple substitution: each of 26 signs (the digits <code>0</code>–<code>8</code> and the letters a–t without i, o, q) stands for one letter, and <code>o</code> is a second form of <code>0</code> (= l). Word breaks and abbreviations are kept. The writer mixes English and French and cuts words short to save money on the line rate. Here the text is all English.</p>
<p><b>This is not a new decipherment.</b> Didier Müller's database of the <i>Figaro</i> personal column already gives this notice as deciphered, read by <b>Daniel Navarro Leiva</b> (code “dnl”), as <i>“Imp[o][ssible] wr[ite]. Love all same. I wr[ite] daily. Pack next week.”</i> The table (Müller's system “unique”, no. 2140) is shared by <b>166</b> deciphered notices from 1881 to 1887. The cyphersolver catalogue entry, vetted on 2026-12-09, calls the notice unresolved and says no reading is published. On 2026-12-13 that was out of date or wrong. I could not find out when the reading entered Müller's database: his pages carry no change dates, and the Wayback Machine has no copies of them.</p>
<p>What this report adds:</p>
<ul>
<li>an exact transcription;</li>
<li>a <b>ciphertext-only re-derivation</b> of the whole table from OCR of the 165 readable sibling clippings (all 26 signs agree with Müller's table, in {full["restarts_equal_mueller"]} of 8 restarts);</li>
<li>controls showing why this single notice could not be broken alone;</li>
<li>a better-supported repair of the misprinted first group (<code>58bc</code> → <code>58be</code> = <i>impr[udent]</i>, a group the same writer printed in 1885);</li>
<li>the notice's place in the series, as the “U” of a hidden <i>JARDIN DES TUILERIES</i> acrostic, and as the “two words in the Figaro on Saturday” that the writer promised two days earlier;</li>
<li>a partial reading of the one “U” notice Müller still lists as undeciphered (27 January 1886).</li>
</ul>
<p class="small muted">Method, in the cyphersolver project's terms: <i>existing decipherment</i>, checked by an independent ciphertext-only break of the series. 11 of 11 groups give sense. One group (<code>58bc</code>) holds a one-letter misprint that has two possible repairs.</p>
</section>

<section id="source">
<h2>Source</h2>
<div class="twocol">
<div>
<table class="t">
<tr><th colspan="2">Catalogue record (cyphersolver.com/solve/7237.html)</th></tr>
<tr><td>Title</td><td>Le Figaro U cipher notice, 1884-01-19</td></tr>
<tr><td>Status there</td><td>class C, priority 2.1, “open”. “Printed facsimile inspected and indexed as unresolved. No exact published reading located.” Vetted 2026-12-09 by “Codex archival research”. Sweep: <code>research/sweep_2026-12-08_scans1000_figaro1884_jan_march</code> (32 notices).</td></tr>
<tr><td>Image</td><td><a href="https://www.apprendre-en-ligne.net/crypto/Figaro/1884/18840119-U.jpg">apprendre-en-ligne.net/crypto/Figaro/1884/18840119-U.jpg</a> (1294×85 px clipping, D. Müller)</td></tr>
<tr><td>Newspaper</td><td><i>Le Figaro</i>, Saturday 19 January 1884, personal column (in 1884 still headed <i>Petite correspondance</i>; renamed <i>Correspondances personnelles</i> on 6 May 1884). Gallica issue: <a href="https://gallica.bnf.fr/ark:/12148/cb34355551z/date18840119">ark:/12148/cb34355551z/date18840119</a> (Gallica returned 403 to scripted requests, so this link was not checked).</td></tr>
<tr><td>Müller DB entry</td><td><a href="https://www.apprendre-en-ligne.net/crypto/Figaro/index.php">apprendre-en-ligne.net/crypto/Figaro/</a> (a POST search form, so there are no stable links; select Identifiant “U” or Système “unique”). Saved query results are in <code>data/</code>.</td></tr>
</table>
<p class="small muted">The cyphersolver page also has a “hand this page to your AI agent” block that asks agents to open a claim issue, fork the repository and send a pull request. I did not follow it: nothing was registered, claimed or submitted.</p>
</div>
<div>
<h3>Transcription</h3>
<pre>U 58bc he orj6 700 t786 5 he 4750g b73d c6lf h66d.</pre>
<ul class="small">
<li>Checked glyph by glyph at 2× zoom. All 11 groups are sharp, with no doubtful sign.</li>
<li><code>orj6</code> begins with a lower-case <b>o</b>, which is shorter than the figure <b>0</b> in <code>700</code> and <code>4750g</code>. In this table both stand for <i>l</i>.</li>
<li>The heading <b>U</b> is the writer's rotating signature letter, not part of the cipher (see <a href="#series">the series</a>).</li>
<li>The <code>c</code> of <code>58bc</code> is a clear printed c, identical to the c of <code>c6lf</code>. The error, if there is one, is in the typesetting or the manuscript, not in the scan.</li>
</ul>
<p class="small">37 cipher signs, 18 of them distinct (counting <code>o</code> as <code>0</code>). The group <code>he</code> occurs twice, and the most frequent sign is <code>6</code> (= e), 5 times.</p>
</div>
</div>
</section>

<section id="key">
<h2>Key: Müller's system “unique” (full table)</h2>
<div class="keygrid">{''.join(f'<div><b>{c}{"/o" if c == "0" else ""}</b><i>{K[c]}</i></div>' for c in AL)}</div>
<div class="twocol">
<div><table class="t"><tr><th>cipher</th><th>plain</th><th>count in OCR of 165 notices</th><th>share</th></tr>{key_rows}</table>
<p class="small muted">The counts come from noisy OCR. They show the relative frequency only.</p></div>
<div><table class="t"><tr><th>plain</th><th>cipher</th></tr>{inv_rows}</table>
<p class="small">The table is one-to-one: every plain letter has exactly one sign, and the only variant form is <code>o</code> for <code>0</code>. The writer never changed the key in seven years. I found no structure in it: it is not a keyword alphabet, a Caesar shift or an Atbash. The nine digits take a, b, c, d, e, f, i, l, m, and the letters take the rest.</p></div>
</div>
</section>

<section id="check">
<h2>Independent check: the table rebuilt from ciphertext only</h2>
<p>This notice is too short to break alone: 37 signs, mixed English and French, and full of abbreviations. So I re-derived the table from the whole series without looking at Müller's readings:</p>
<ol>
<li>I downloaded all 166 clippings that Müller files under system “unique” and OCR'd them with tesseract (3× upscale, Otsu threshold). One clipping gave no text.</li>
<li>I mapped look-alike capitals to cipher signs (T→7, S→5, O→0 and so on) and dropped the heading token. This left <b>{full["symbols"]}</b> noisy cipher signs in {full["notices"]} notices (<code>results/ocr_unique_clean.tsv</code>).</li>
<li>I ran a mono-substitution simulated annealer (<code>work/monosa.c</code>) scored by a 27-character 4-gram model built from Gutenberg French and English novels (<i>Les Misérables</i> I–III, <i>Les trois mousquetaires</i>, <i>Candide</i>, <i>Zadig</i>, <i>Pride and Prejudice</i>, <i>A Tale of Two Cities</i>, <i>Anne of Green Gables</i>).</li>
</ol>
<div class="ok"><b>Result:</b> {full["restarts_equal_mueller"]} of 8 random restarts converged on the same key, identical in all 26 entries to Müller's table. The best score was {full["scores"][0]:.0f}, or {ex["real_per_symbol"]:.2f} per sign. On the same text with its signs shuffled, the null runs scored {", ".join(f"{x:.2f}" for x in ex["null_per_symbol"])} per sign.</div>
<table class="t">
<tr><th>test set</th><th>cipher signs</th><th>share of signs decoded as in Müller's table</th></tr>
{sub_rows}{pl_rows}
</table>
<p class="small">What the table shows:</p>
<ul class="small">
<li>On this notice alone (37 signs), and even on the five “U” notices together, the solver gets only about half the signs right. The language model cannot carry such short, abbreviated, two-language text.</li>
<li>Clean prose of 130 letters is solved every time, so the solver itself works at that length.</li>
<li>Twenty notices (about 750 signs) are enough to recover the key.</li>
</ul>
<p class="small">The single notice is therefore “class C, ciphertext-only” only in isolation. Read as part of its series, it falls at once.</p>
</section>

<section id="first">
<h2>The first group, <code>58bc</code></h2>
<p>Decoded as printed, <code>58bc</code> gives <i>impn</i>, which is not a word. The last sign must be wrong. Three one-sign repairs give a word the writer uses:</p>
<table class="t">
<tr><th>repair</th><th>reads</th><th>support</th></tr>
<tr><td><code>c</code> → <code>e</code></td><td><b>impr[udent]</b></td><td>
<ul style="margin:0;padding-left:18px">
<li>c/e is one of the typesetting confusions Müller lists as frequent in the column.</li>
<li>The same writer printed the identical group <code>58be</code> for <i>impr[udent]</i> on 6 June 1885 (<code>fe 58be jlp4e 856 brtf e6tf</code> = <i>tr[ès] impr[udent], v[a]udr[ait] mie[ux] post[e] rest[ante]</i>).</li>
<li>On 26 Nov 1886 he asks <i>“Is it prud[ent] [to] wr[ite]?”</i> with the same <code>he</code> = <i>wr</i> (<code>5f bep4 he</code>).</li>
</ul></td></tr>
<tr><td><code>c</code> → <code>r</code></td><td>impo[ssible]</td><td>Daniel Navarro Leiva's published reading, which marks the <u>o</u> as an error. “Impossible” occurs elsewhere as <code>58brtt</code> <i>imposs</i> (21 Jan 1887) and <code>58b</code> <i>imp</i> (4 Dec 1883). The group <code>58br</code> itself is not found.</td></tr>
<tr><td><code>c</code> dropped</td><td>imp[ossible] / imp[atient]</td><td><code>58b</code> occurs twice: <i>imp[ossible] rest[er]</i> (4 Dec 1883) and <i>imp[atiemment]</i> (20 Jan 1884, the next day).</td></tr>
</table>
<p>I prefer <i>impr[udent]</i> because it needs the most common confusion and gives a group the writer actually printed. All three readings carry the same message, though: she cannot or should not write, he loves her all the same, and he writes every day. The context fits:</p>
<ul>
<li>On 16 Jan he complained <i>“Gens gâtés sont âme en peine sans lett[res] [de] leur fem[me]”</i> (spoiled people are lost souls without letters from their wife).</li>
<li>On 17 Jan (“T”) he announced <i>“Two word[s] Fig[aro] Sat[urday]. Back bef[ore] end [of] month.”</i> 19 January 1884 was a Saturday, so this notice is those promised “two words”, and “Pack next week” matches “back before end of month”.</li>
<li>On 20 Jan (“I”) he wrote <i>“Att[ends] lett[re] imp[atiemment]”</i> (I await a letter impatiently).</li>
</ul>
</section>

<section id="series">
<h2>The series: one writer, 166 notices, rotating signature letters</h2>
<p>Müller's notes say the “unique” notices of 1881–1887 seem to come from a single writer, who signs with changing capitals (and with the figures 1–9 in 1887). Read together, the deciphered notices are a long, secret love correspondence:</p>
<ul>
<li>The writer paints and travels (Nice, Brittany).</li>
<li>He calls the woman <i>ma petite femme</i> and <i>Tilly</i>, and calls himself <i>ton mari</i>.</li>
<li>The notices arrange meetings (a <i>chalet</i>, Boulogne, a <i>terrasse</i>) and warn of being watched.</li>
</ul>
<p>The signature letters themselves spell words, as Didier Müller (dm), Audrey Parrot (ap) and Noah Ohrner (no) found:</p>
<pre>26 Dec 1883 – 28 Jan 1884:  J A R D I N  D E E S  T T U I E L I S
                             dm: “JARDIN DES TUILERIES”; the U (19 Jan 1884) is this notice
Jan – Feb 1886:              R D I N D E S T [U] I L E
                             “…RDIN DES TUILE…”; the undeciphered U of 27 Jan 1886 fills the gap
28 Mar – 8 Apr 1886:         T A B L E A U
                             dm: “TABLEAU”; the U of 8 Apr 1886 ends it</pre>
<p class="small muted">The headings in the first two rows are the letters of the deciphered notices in date order. Some notices of the run are missing or doubled, so the rows are not perfect spellings.</p>
<h3>All the “U” notices, with the context notices used above</h3>
<div style="overflow:auto"><table class="t small">
<tr><th>date</th><th>head</th><th>cipher (my transcription)</th><th>decoded with the table</th><th>reading in Müller's database</th><th></th></tr>
{sib_rows}
</table></div>
<p class="small">Two small suggestions for the database. In 8 Apr 1886 “U”, Müller leaves <i>?cra vue?</i> open. It is probably <i>si cra[ins] [être] vue</i> (“if [you] fear being seen”), because the writer abbreviates <i>crains</i> as <code>3e</code> <i>cr</i> elsewhere (10 Apr 1886, 15 Dec 1886). In 24 Jan 1886 “T”, the database reads <i>pl[us] que 3 fois</i>, but in this table the printed <code>3</code> is the letter c (perhaps <i>c[ent] fois</i>, “a hundred times”). Digits that look like clear numerals deserve a second look in this series.</p>
</section>

<section id="u27">
<h2>Side result: the undeciphered “U” of 27 January 1886 (partial)</h2>
<figure><img src="img/18860127-U.jpg" alt="U — 8r je 35 10 6tf 87 tl 87 mod s.sw sp6 n74re6."></figure>
{interlinear(U27, gl_27, mark={6, 8, 9})}
<p>This is the only “U” notice still marked undeciphered in Müller's database. The same table reads its opening and its ending with no change: <i>“Mo[n] vr[ai] ci[el] bl[eu] est ma … , ma … que j'adore”</i> (“My true blue sky is my …, my … whom I adore”).</p>
<p>The phrase fits the moment. In early January 1886 the writer was in Nice: <i>“Voudr[ais] tant t'av[oir] au soleil”</i> (3 Jan), <i>“Arr[ivé] Nice, Westminster”</i> (4 Jan). He promised to be in Paris on Monday 25 Jan (21 Jan notice). Wednesday 27 Jan is just after his return, and the next day he wrote <i>“Am now close to you, T[il]ly”</i>.</p>
<p>Three groups are corrupt:</p>
<ul>
<li><code>tl</code> (<i>sx</i>). On 2 Jun 1886 the writer had <code>87 fo</code>, <i>ma Tl</i> = “ma T[il]l[y]”. If the manuscript here also had <code>fo</code>/<code>f0</code>, the line reads “est ma T[il]l[y]”. That needs two misreadings (f as t, o as l), so I leave it unconfirmed.</li>
<li><code>mod</code> (<i>hlk</i>) and <code>s.sw</code> (<i>q.q?</i>; <code>w</code> is not even in the cipher alphabet) remain unread.</li>
</ul>
<p>This is <b>partial</b>: 9 of 12 groups read, and 3 are left open. I did not add it to the solved count.</p>
</section>

<section id="tool">
<h2>Decoder / encoder</h2>
<p class="small">Presets: {''.join(f'<button data-p="{esc(v)}">{esc(k)}</button>' for k, v in presets.items())}</p>
<div class="twocol">
<div><h3>Cipher → plain</h3><textarea id="ct">58bc he orj6 700 t786 5 he 4750g b73d c6lf h66d.</textarea><div class="out" id="pt"></div>
<p class="small muted">Signs outside the table are shown as <span style="color:var(--bad)">[x]</span>.</p></div>
<div><h3>Plain → cipher</h3><textarea id="pi">imprudent write love all same</textarea><div class="out" id="co"></div>
<p class="small muted">Accents are dropped. <i>l</i> is written <code>0</code> (the writer sometimes used <code>o</code>).</p></div>
</div>
</section>

<section id="how">
<h2>How it was found</h2>
<ol>
<li>I fetched the catalogue page. Its only links are the clipping and Müller's index, so I fetched the clipping and the index.</li>
<li>I queried Müller's search form (<code>annonces.php</code>) for heading “U”. Five notices came back, and four of them, including 19 Jan 1884, already have readings by “dnl”, with the substitution table. Müller's codebreakers page identifies dnl as <b>Daniel Navarro Leiva</b>, 231 notices, working with Claude.</li>
<li>I queried by system “unique” and got 166 notices from 1881 to 1887. Müller's remarks page has the single-writer note and the acrostics.</li>
<li>I transcribed the notice at 2× zoom and decoded it with the table. Ten groups read at once, and <code>58bc</code> needs a one-letter repair.</li>
<li>I built a vocabulary of the writer's own abbreviations from the 166 readings (<code>work/vocab.py</code>) and searched it for one-edit repairs of <code>58bc</code>. That turned up the 1885 group <code>58be</code> = <i>impr</i>.</li>
<li>For the independent check, I ran OCR over all 166 clippings and then the ciphertext-only solver, with subset, null and planted controls (<code>work/experiments.py</code>, <code>results/experiments.json</code>).</li>
<li>Side work:
<ul>
<li>the same table applied to the undeciphered 27 Jan 1886 “U” (partial);</li>
<li>Müller's other undeciphered 1883–1887 notices with one-letter headings checked (18851218-R, 18870726-4, 18870912-S, two without heading). They are not in this table: they use initials or other systems.</li>
</ul></li>
<li>Web searches for the cipher groups and for the correspondence found no other publication of the reading.</li>
</ol>
<p class="small">Files:</p>
<ul class="small">
<li><code>data/transcription.txt</code>: transcriptions.</li>
<li><code>data/mueller_unique_system_notices.json</code> and <code>data/mueller_annonces_U.html</code>: the Müller database query results, kept for attribution and checking.</li>
<li><code>data/cyphersolver-7237.html</code> and <code>data/cyphersolver-sweep-figaro1884-candidates.json</code>: the catalogue page and the sweep record.</li>
<li><code>work/</code>: <code>ocr.py</code>, <code>clean_ocr.py</code>, <code>mklm.py</code>, <code>monosa.c</code>, <code>experiments.py</code>, <code>vocab.py</code>, <code>analysis.py</code>, <code>build_report.py</code>.</li>
<li><code>results/</code>: OCR output, solver output, decryptions, the writer's vocabulary.</li>
</ul>
<p class="small">The 166 sibling clippings are not copied into this folder. They are on Müller's site at <code>/crypto/Figaro/&lt;year&gt;/&lt;yyyymmdd&gt;-&lt;heading&gt;.jpg</code>.</p>
</section>

<section id="credits">
<h2>Credits</h2>
<ul>
<li><b>Daniel Navarro Leiva</b> (dnl): the decipherment of this notice and of most of the 166-notice series, in Müller's database.</li>
<li><b>Didier Müller</b> (dm): the <i>Figaro</i> personal-column database, the clipping images, the “unique” table entry, the typesetting-confusion list and the JARDIN DES TUILERIES / TABLEAU acrostics. See <a href="https://www.apprendre-en-ligne.net/crypto/Figaro/index.php">apprendre-en-ligne.net/crypto/Figaro</a>, <a href="https://www.apprendre-en-ligne.net/crypto/Figaro/remarques.html">remarques.html</a> and <a href="https://www.apprendre-en-ligne.net/crypto/Figaro/casseurs.php">casseurs.php</a>.</li>
<li><b>Audrey Parrot</b> (ap) and <b>Noah Ohrner</b> (no): further acrostic observations on Müller's remarks page (HOTEL DE HOLLANDE, PETIT MOT).</li>
<li><b>Daniel Bourdeau</b>: the cyphersolver.com Unsolved Catalogue, <a href="https://cyphersolver.com/solve/7237.html">no. 7237</a> (<a href="https://github.com/dbourdeau/cyphersolver">github.com/dbourdeau/cyphersolver</a>).</li>
<li><b>Elonka Dunin</b> and <b>Klaus Schmeh</b>: “French encrypted newspaper advertisements in the 19th century”, <i>HistoCrypt 2024</i>, pp. 68–75, on Müller's work.</li>
<li><i>Le Figaro</i> (1884), via BnF Gallica.</li>
</ul>
<p class="small muted">This report did the transcription, the ciphertext-only re-derivation and controls, the <code>58be</code> repair, the series context and the partial 1886 reading (Claude, for the repository owner).</p>
</section>
<p style="height:40px"></p>
</main>
<script>
const AL="{AL}", KEY="{MKEY}";
const D={{}}; for(let i=0;i<AL.length;i++) D[AL[i]]=KEY[i]; D['o']='l';
const E={{}}; for(let i=0;i<AL.length;i++) E[KEY[i]]=AL[i];
function dec(s){{let o='';for(const ch of s){{const c=ch.toLowerCase(); if(D[c]) o+=D[c]; else if(/[\\s.,;:!?'\\-]/.test(ch)) o+=ch; else o+='<span style="color:var(--bad)">['+ch.replace(/[<>&]/g,'')+']</span>';}} return o;}}
function enc(s){{s=s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase(); let o='';for(const ch of s){{ if(E[ch]) o+=E[ch]; else if(/[\\s.,;:!?\\-]/.test(ch)) o+=ch; }} return o;}}
const ct=document.getElementById('ct'), pt=document.getElementById('pt'), pi=document.getElementById('pi'), co=document.getElementById('co');
function up(){{pt.innerHTML=dec(ct.value); co.textContent=enc(pi.value);}}
ct.addEventListener('input',up); pi.addEventListener('input',up);
document.querySelectorAll('button[data-p]').forEach(b=>b.addEventListener('click',()=>{{ct.value=b.dataset.p; up();}}));
up();
</script>
</body>
</html>
'''
open(os.path.join(D, 'index.html'), 'w').write(page)
print('wrote index.html', len(page))
