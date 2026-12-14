"""Build ../index.html for the Le Figaro 25/26 June 1900 "2," number notice (cyphersolver 6151).
usage (from work/): python3.11 -I build_report.py"""
import json, re, html, os, sys
sys.path.insert(0, '.')
from decode import KEY, NOTICES, words
from colon_series_probe import NOT as COLON

R = '../results/'
def rd(p):
    return open(R + p, encoding='utf-8').read()

# ---------- data ----------
ks = list(NOTICES)
W6151 = words(NOTICES[ks[0]])
W6152 = words(NOTICES[ks[1]])
GLOSS6151 = ['nada', 'encontrei', 'estou', 'immensamente', 'triste']
TR6151 = ['nothing', 'I found', 'I am', 'immensely', 'sad']
GLOSS6152 = ['leia', 'carta', 'amanhã', 'no', 'Matin']
TR6152 = ['read', 'letter', 'tomorrow', 'in the', 'Matin (newspaper)']

controls = [l for l in rd('controls.txt').splitlines() if l.startswith('control ')]
nulls = [float(l.split()[-1]) for l in rd('controls.txt').splitlines() if l.startswith('null ')]
ctrl = [(float(re.search(r'acc ([\d.]+)', l).group(1)), float(re.search(r'score (-?[\d.]+)', l).group(1)), int(re.search(r'len (\d+)', l).group(1))) for l in controls]
solved = [c for c in ctrl if c[0] >= 0.9]
sa = [l.split('\t') for l in rd('sa_6151_pt.tsv').strip().splitlines()]
best = max(float(r[0]) for r in sa)
nbest = sum(1 for r in sa if abs(float(r[0]) - best) < 1e-6)
nohead = sorted((l.split('\t') for l in rd('sa_6151_nohead_pt.tsv').strip().splitlines()), key=lambda r: -float(r[0]))[0]
oldsp = rd('old_spelling_counts.txt').strip().splitlines()

def counts(ws):
    import collections
    c = collections.Counter(x for w in ws for x in w)
    return ', '.join(f'{n}×{k}' if k > 1 else f'{n}' for n, k in sorted(c.items(), key=lambda t: (-t[1], t[0])))

def interlinear(ws, gl, tr):
    out = []
    for w, g, t in zip(ws, gl, tr):
        cells = ''.join(f'<div class="g"><div class="c">{x}</div><div class="p">{KEY.get(x, "?")}</div></div>' for x in w)
        out.append(f'<div class="word"><div class="cells">{cells}</div><div class="w">{html.escape(g)}</div><div class="tr">{html.escape(t)}</div></div>')
    return '<div class="il">' + ''.join(out) + '</div>'

inv = {v: k for k, v in KEY.items()}
keygrid = ''.join(f'<div><b>{n}</b><i>{KEY.get(n, "·")}</i></div>' for n in range(1, 27))
letgrid = ''.join(f'<div><i>{c}</i><b>{inv.get(c, "·")}</b></div>' for c in 'abcdefghijklmnopqrstuvwxyz')

# colon series rows
COLON_READ = {
 '18980702-2': ('6139', '2 Jul 1898', 'sof : at : sup : ecr : tm : fol',
                'Sof[fre?] at[rocement?]. Sup[plie] écr[ire]. T[\'ai]m[e] fol[lement].', 'tentative expansions'),
 '18980917-5': ('6141', '17 Sep 1898', 't : oub : me . tue . imp : v : insi .',
                'T[on] oub[li] me tue. Imp[ossible de] v[ivre] [a]insi.', '"insi" for "ainsi"'),
 '18981016-2': ('6143', '16 Oct 1898', 'di : m : ce . q : tu . a : p : me . fai : t : souf :',
                'Di[s]-m[oi] ce q[ue] tu a[s]. P[ourquoi] me fai[s]-t[u] souf[frir]?', 'reads well'),
 '18981022-2': ('6144', '22 Oct 1898', 'ecoute , supr : priere . ecri .',
                'Écoute supr[ême] prière. Écri[s].', 'reads well'),
 '18990223-3': ('6146', '23 Feb 1899', 'pleure . av : t : ta . cherit : sou',
                'Pleure. Av[ec] t[oi?] … chéri[e?] t[ou]… sou…', 'partly read; end of the line damaged'),
}
colon_rows = []
for k, t in COLON.items():
    cs, d, lit, exp, note = COLON_READ[k]
    h = int(k.split('-')[1])
    colon_rows.append(f'<tr><td colspan="4" style="border-bottom:none;padding-top:12px"><img class="crop" src="img/colon-series/{k.split("-")[0] if k.endswith(("-5","-3")) else k}.jpg" alt="Le Figaro notice {d}"></td></tr>'
                      f'<tr><td>{d}<br><a href="https://cyphersolver.com/solve/{cs}.html">cyphersolver {cs}</a> · a = {h}</td>'
                      f'<td class="mono small">{html.escape(t)}</td><td class="mono">{html.escape(lit)}</td><td>{html.escape(exp)}<br><span class="muted small">{note}</span></td></tr>')

ctrl_rows = ''.join(f'<tr><td class="n">{i}</td><td class="n">{L}</td><td class="n">{a:.2f}</td><td class="n">{s:.1f}</td></tr>' for i, (a, s, L) in enumerate(ctrl))

SAMPLES_JS = json.dumps([NOTICES[ks[0]].replace(' / ', '\n'), NOTICES[ks[1]]])
KEY_JS = json.dumps({str(k): v for k, v in KEY.items()})
HTML = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Le Figaro, June 1900: the "2," number notice is Portuguese</title>
<style>
:root{{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;--accent:#2f6b55;--blue:#2a6f97;
--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;--bad:#b42318;--bad-soft:#fde4e1;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}}
@media (prefers-color-scheme:dark){{:root{{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;--soft:#22272c;--accent:#7cc4a6;
--blue:#6db3dc;--good:#6cc08b;--good-soft:#1c3025;--warn:#e0b050;--warn-soft:#3a3018;--bad:#f0857a;--bad-soft:#3a1f1c}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
header,main{{max-width:1120px;margin:0 auto;padding:0 22px}} header{{padding-top:26px}} main{{padding-bottom:60px}}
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
td.n{{text-align:right;font-family:var(--mono)}}
figure{{margin:12px 0}} figure img{{max-width:100%;border:1px solid var(--line);border-radius:6px;background:#fff}}
figcaption{{font-size:12.5px;color:var(--muted);margin-top:4px}}
img.crop{{max-width:900px;width:100%;border:1px solid var(--line);border-radius:4px;background:#fff}}
.hero{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin-top:16px}}
.plain{{font:italic 23px/1.4 Georgia,serif;margin:8px 0 2px}} .trans{{font-size:15px;color:var(--muted)}}
.il{{display:flex;flex-wrap:wrap;gap:10px 14px;margin:12px 0}}
.word{{display:flex;flex-direction:column;align-items:center}} .cells{{display:flex;gap:3px}}
.g{{border:1px solid var(--line);border-radius:5px;padding:2px 5px;background:var(--bg);text-align:center;min-width:30px}}
.g .c{{font:700 15px var(--mono);color:var(--bad)}} .g .p{{font:700 16px var(--mono);color:var(--good)}}
.word .w{{font:italic 15px Georgia,serif;margin-top:3px}} .word .tr{{font-size:12px;color:var(--muted)}}
.keygrid{{display:grid;grid-template-columns:repeat(13,1fr);gap:3px;margin:8px 0}}
.keygrid div{{border:1px solid var(--line);border-radius:5px;text-align:center;padding:3px 0;background:var(--panel)}}
.keygrid b{{display:block;font:700 15px var(--mono);color:var(--bad)}} .keygrid i{{display:block;font:700 15px var(--mono);font-style:normal;color:var(--good)}}
button{{font:inherit;font-size:13px;padding:4px 10px;border-radius:6px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer;margin:2px}}
textarea{{width:100%;min-height:64px;font:14px var(--mono);background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:8px}}
.out{{font:15px var(--mono);background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:8px;min-height:2.2em;white-space:pre-wrap}}
</style></head><body>
<header>
<h1>Le Figaro, 25/26 June 1900: the “2,” number notice is Portuguese</h1>
<div class="sub">cyphersolver.com Unsolved Catalogue <a href="https://cyphersolver.com/solve/6151.html">no. 6151</a>, Didier Müller’s Figaro database image <code>1900/19000625-2.jpg</code>.
Its sibling, no. <a href="https://cyphersolver.com/solve/6152.html">6152</a> (15 July 1900), is read with the same key. Worked 13 Dec 2026.</div>
<div class="status">SOLVED: numbers 1–23 stand for letters (a simple substitution), and the language is Portuguese</div>
<nav class="toc"><a href="#result">Result</a><a href="#source">Source</a><a href="#transcription">Transcription</a><a href="#key">Key</a>
<a href="#method">How it was found</a><a href="#evidence">Evidence and controls</a><a href="#tool">Decoder / encoder</a><a href="#colon">Side result: the 1898–99 colon notices</a><a href="#prior">Prior art</a><a href="#credits">Credits</a><a href="#files">Files</a></nav>
</header>
<main>

<section id="result">
<div class="hero">
<div class="muted small">No. 6151, Le Figaro, “Correspondances personnelles”, 25 or 26 June 1900:</div>
<div class="plain">Nada encontrei, estou immensamente triste.</div>
<div class="trans">“I found nothing. I am immensely sad.”</div>
{interlinear(W6151, GLOSS6151, TR6151)}
<div class="muted small" style="margin-top:14px">No. 6152, Le Figaro, 15 July 1900, the same key (two new numbers, 21 = h and 23 = l):</div>
<div class="plain">Leia carta amanhã no Matin.</div>
<div class="trans">“Read [the] letter tomorrow in <i>Le Matin</i>.”</div>
{interlinear(W6152, GLOSS6152, TR6152)}
</div>
<div class="ok"><b>Three things were overlooked.</b>
<ol style="margin:4px 0 0">
<li>The big bold <b>“2,”</b> that Müller’s index and cyphersolver treat as the heading or signature is the first cipher number. Its comma joins it to the next numbers, and <code>2,7,15,7</code> spells <i>nada</i>. The Figaro set the first word of every notice in display type, so the typesetter made the first number look like a signature.</li>
<li>The text is in <b>Portuguese</b>, not French. <i>immensamente</i> with a double m is the normal Portuguese spelling before the 1911 reform, as in Eça de Queirós.</li>
<li>The two periods inside the text (after <code>9</code> and after <code>17</code>) fall in the middle of words (<i>e.ncontrei</i>, <i>est.ou</i>), so they are misprinted commas. The real word breaks are the gaps where a number has no comma after it.</li>
</ol>
</div>
<p>The two notices form a short Portuguese correspondence in the Paris personal column, during the Exposition Universelle summer of 1900. On 15 July the writer moved the next message to <i>Le Matin</i>, so the follow-up letter should be in <i>Le Matin</i>’s small ads of 16 July 1900. Gallica blocked automated access from this machine, so I could not check it.</p>
<p><b>Method</b> (cyphersolver terms): <i>ciphertext-only break</i>. I rebuilt the key from the two notices alone, then confirmed it with a Portuguese n-gram solver that recovered the same key with no cribs (see <a href="#evidence">evidence</a>). <b>Extent:</b> complete. All 36 + 22 tokens give sense, and no number is unread.</p>
</section>

<section id="source">
<h2>Source material</h2>
<figure><img src="img/19000625-2.jpg" alt="Printed notice: 2, 7, 15, 7 9. 2, 1, 8, 2, 17, 10, 9, 4 9, 13, 17. 8, 6 / 4, 5, 5, 9, 2, 13, 7, 5, 9, 2, 17, 9 17, 10, 4, 13, 17, 9.">
<figcaption>No. 6151. Müller crop <a href="https://www.apprendre-en-ligne.net/crypto/Figaro/1900/19000625-2.jpg">1900/19000625-2.jpg</a> (1506×187). The file name gives 25 June 1900, a Monday, but Müller’s index row reads “Mardi 26.6.1900”. I could not check the Gallica issue, because <a href="https://gallica.bnf.fr/ark:/12148/cb34355551z/date">Gallica</a> returned a Cloudflare 403.</figcaption></figure>
<figure><img src="img/19000715.jpg" alt="Printed notice: 23,9,4,7 1,7,10,17,7 7,5,7,2,21,7 2,8 5,7,17,4,2.">
<figcaption>No. 6152, Sunday 15 July 1900, with no heading. Müller crop <a href="https://www.apprendre-en-ligne.net/crypto/Figaro/1900/19000715.jpg">1900/19000715.jpg</a>. It has the same comma-and-gap layout. Its 7 in <i>carta</i> has the same hooked shape as the first 7 of no. 6151.</figcaption></figure>
<table class="t">
<tr><th>Item</th><th>Status before this work</th></tr>
<tr><td><a href="https://cyphersolver.com/solve/6151.html">cyphersolver 6151</a>: “Le Figaro personal advertisement (2), 1900-06-25”, class C, priority 3.4</td><td>“open”, vetted 2026-12-08 by dbourdeau with Codex: “No matching continuous reading or usable key was found for 2.” Language given as “French framing and coded groups”.</td></tr>
<tr><td><a href="https://cyphersolver.com/solve/6152.html">cyphersolver 6152</a>: “(unheaded cipher), 1900-07-15”</td><td>“open”, same vetting.</td></tr>
<tr><td><a href="https://www.apprendre-en-ligne.net/crypto/Figaro/index.php">Müller, Petites annonces du Figaro</a> (4054 notices, 3115 read)</td><td>Both are listed as not yet deciphered (the envelope icon). No Portuguese notice appears among the deciphered ones.</td></tr>
</table>
<p class="small muted">I also checked these, saved in <code>img/</code>: the other notices Müller files under “2” (1876 and 1887, abbreviated French by other writers, in <code>img/other-2-headings/</code>), the B.58 notices of 3 and 24 June 1900, and every unsolved notice of 1898–1900 that is not in the “13” series (<code>img/context/</code>). Only the 15 July 1900 notice uses this system. The 1898 notices headed “2.” belong to a different system (see <a href="#colon">side result</a>).</p>
</section>

<section id="transcription">
<h2>Transcription</h2>
<pre>No. 6151 (two printed lines; the large first "2," is part of the cipher)
L1  2, 7, 15, 7  9. 2, 1, 8, 2, 17, 10, 9, 4  9, 13, 17. 8, 6
L2  4, 5, 5, 9, 2, 13, 7, 5, 9, 2, 17, 9  17, 10, 4, 13, 17, 9.

No. 6152 (one line)
L1  23,9,4,7  1,7,10,17,7  7,5,7,2,21,7  2,8  5,7,17,4,2.</pre>
<ul class="small">
<li><b>Word breaks.</b> A number with no comma after it ends a word: <code>7 | 9</code>, <code>4 | 9</code>, <code>6</code> at the end of the line, and <code>9 | 17</code>. This rule gives the five words of each notice.</li>
<li><b>Periods.</b> <code>9.</code> and <code>17.</code> on line 1 fall inside words, so I read them as commas misset as periods. Müller lists the same kind of comma/period and letter confusions among Figaro typesetting errors on his <a href="https://www.apprendre-en-ligne.net/crypto/Figaro/remarques.html">remarques</a> page. Only the final period is real.</li>
<li><b>Glyphs.</b> The first 7 after the big 2 has a hooked top-left. The same hooked sort appears in no. 6152 (the last 7 of <code>1,7,10,17,7</code> = <i>carta</i>), so it is a 7. I checked the punctuation on 5× zooms: <code>8, 2, 17</code> has a comma.</li>
</ul>
<table class="t"><tr><th>Notice</th><th>Tokens</th><th>Distinct numbers</th><th>Counts</th></tr>
<tr><td>6151</td><td class="n">{sum(map(len, W6151))}</td><td class="n">{len(set(x for w in W6151 for x in w))}</td><td class="mono small">{counts(W6151)}</td></tr>
<tr><td>6152</td><td class="n">{sum(map(len, W6152))}</td><td class="n">{len(set(x for w in W6152 for x in w))}</td><td class="mono small">{counts(W6152)}</td></tr></table>
</section>

<section id="key">
<h2>Key (complete as far as the two notices show it)</h2>
<p>Number → letter (· means the number does not occur):</p>
<div class="keygrid">{keygrid}</div>
<p>Letter → number:</p>
<div class="keygrid">{letgrid}</div>
<table class="t"><tr><th>Number</th><th>1</th><th>2</th><th>4</th><th>5</th><th>6</th><th>7</th><th>8</th><th>9</th><th>10</th><th>13</th><th>15</th><th>17</th><th>21</th><th>23</th></tr>
<tr><td>Letter</td>{''.join(f'<td class="mono"><b>{KEY[n]}</b></td>' for n in (1,2,4,5,6,7,8,9,10,13,15,17,21,23))}</tr>
<tr><td>Uses</td>{''.join(f'<td class="n">{sum(w.count(n) for w in W6151+W6152)}</td>' for n in (1,2,4,5,6,7,8,9,10,13,15,17,21,23))}</tr></table>
<p class="small">Fourteen letters are known: a c d e h i l m n o r s t u. The numbers 3, 11, 12, 14, 16, 18, 19, 20 and 22 never occur, so the letters b f g j p q v x z (plus k w y, which the Portuguese alphabet of the time lacked) have no known number. The key is one-to-one: no letter has two numbers. Written in number order it gives <code>c n · i m u a o e r · · s · d · t · · · h · l</code>, which is not a keyword alphabet. A test of keyword-mixed alphabets (straight, reversed, and read down columns of width 2–13, six alphabet variants, 25,000 words per language) found no fit, so it is probably a home-made table (<code>results/keystruct.txt</code>). Portuguese has no diacritics here: <i>amanhã</i> is written <i>amanha</i>.</p>
</section>

<section id="method">
<h2>How it was found</h2>
<ol>
<li><b>Context.</b> The Müller database (POST <code>annonces.php</code>) gave all eight notices filed under “2”, the whole 1899–1900 list, and every year 1875–1900 (4054 notices, 3107 with readings). I applied all 25 numeric systems in Müller’s <a href="https://www.apprendre-en-ligne.net/crypto/Figaro/codes.php">codes.php</a> (cydalise, JJ, Z139, LADY, 420, FL “Notre Père”, Yves, …) to the notice. None fit (<code>work/try_known_systems.py</code>).</li>
<li><b>French word-pattern search failed.</b> With Müller’s reading (leading 2 as heading, periods as word ends), no French full-word assignment exists for the two long groups <code>2 1 8 2 17 10 9 4</code> and <code>17 10 4 13 17 9</code>. This held even when a letter may have several numbers, and the same was true for English, German, Italian, Spanish, Dutch and Portuguese (<code>results/csp_mueller_segmentation.txt</code>). So the word breaks or the language assumption had to be wrong.</li>
<li><b>A French n-gram solver gave a clue.</b> A simulated-annealing substitution solver (<code>work/numsa.c</code>) scored with a French 4-gram model returned “… est ou immensamente triste”. That is French on the surface, but “immensamente triste” is not French. The pattern <code>4 5 5 9 2 13 7 5 9 2 17 9</code> = i-mm-e-n-s-a-m-e-n-t-e fits exactly.</li>
<li><b>Reading the periods as commas</b> gives <code>9 2 1 8 2 17 10 9 4</code> = <i>encontrei</i> and <code>9 13 17 8 6</code> = <i>estou</i>, both Portuguese. With this segmentation, the exhaustive word search over seven languages finds consistent solutions <b>only in Portuguese</b>: <i>a?a encontrei estou … triste</i> (<code>results/csp_fixed_segmentation.txt</code>). The only gap is <i>immensamente</i>, which the modern word list spells <i>imensamente</i>.</li>
<li><b>Sibling.</b> Among Müller’s unsolved 1900 notices, the unheaded one of 15 July uses the same comma-and-gap layout. Nine of its eleven distinct numbers (20 of its 22 tokens) decode with the key from 6151 alone, giving <i>?eia carta aman?a no matin</i>. The two gaps are filled by <i>leia</i> (23 = l) and <i>amanhã</i> (21 = h). <i>No Matin</i> names the Paris daily <i>Le Matin</i>.</li>
<li><b>The heading.</b> That left <code>7 15 7</code> = <i>a?a</i>. The large “2,” in front has a comma, just as every cipher number does. Taking it as part of the text gives <code>2 7 15 7</code> = <i>n a ? a</i> = <b>nada</b>, so 15 = d. <i>Nada encontrei</i> (“I found nothing”) is idiomatic Portuguese with the object put first.</li>
</ol>
</section>

<section id="evidence">
<h2>Evidence and controls</h2>
<h3>1. Ciphertext-only solver run in Portuguese</h3>
<p>I built a 4-gram model from 12 Portuguese Gutenberg novels of 1880–1900 (Eça de Queirós, Machado de Assis, Camilo Castelo Branco; <code>work/mklm.py</code>). The same solver, given only the numbers and the word breaks, returned exactly the key above as its best solution (score {best:.2f}, reached in {nbest} of {len(sa)} restarts). The solver also recovers the key when a letter may take several numbers (<code>results/sa_6151_pt_hom.tsv</code>). Without the leading 2, its best answer is <i>ala encontrei …</i> (15 = l, score {float(nohead[0]):.2f}). The text then still reads, but the first word has no clear meaning, so the “2,” is needed to fix 15 = d.</p>
<table class="t"><tr><th>Test</th><th>Result</th></tr>
<tr><td>Real notice 6151 (36 tokens)</td><td class="mono">best score {best:.2f}</td></tr>
<tr><td>{len(nulls)} nulls: 6151’s own numbers shuffled, word lengths kept</td><td class="mono">best scores {min(nulls):.1f} … {max(nulls):.1f} (the highest null is {best-max(nulls):.0f} nats below the real notice)</td></tr>
<tr><td>{len(ctrl)} planted controls: held-out Portuguese prose (Garrett, <i>Viagens na Minha Terra</i>), 5 words, 35–41 letters, random number key</td><td>{len(solved)}/{len(ctrl)} recovered at ≥ 90% letter accuracy, with best scores {min(s for a,s,L in solved):.1f} … {max(s for a,s,L in solved):.1f}. The real notice falls inside the band of solved controls.</td></tr></table>
<details><summary class="small">Control runs</summary><table class="t"><tr><th>#</th><th>letters</th><th>accuracy</th><th>best score</th></tr>{ctrl_rows}</table></details>
<p class="small">The solver manages only about 30% of the controls at this length, so a failure would have meant little. Its success here is confirmed in three other ways: the score sits in the solved band, it is far above every null, and the reading is grammatical.</p>
<h3>2. Independent confirmation by the sibling notice</h3>
<p>The key from 6151 was fixed before 6152 was decoded. It covers 20 of 6152’s 22 tokens and turns them into <i>?eia carta aman?a no matin</i>: Portuguese words with one gap each where two numbers are new, plus the name of a Paris newspaper. A wrong key would not do that.</p>
<h3>3. The old spelling <i>immensamente</i></h3>
<p>The 1911 orthographic reform simplified etymological double consonants (<i>immenso</i> → <i>imenso</i>). Counts in the Gutenberg editions that keep the original spelling:</p>
<pre>{html.escape(chr(10).join(oldsp))}</pre>
<p class="small">pg40409 = <i>Os Maias</i>, pg23145 = <i>A Illustre Casa de Ramires</i>, pg18220 = <i>A Cidade e as Serras</i>, pg42942 = <i>O Primo Bazilio</i> (all Eça de Queirós). pg31347 is a modernised edition.</p>
</section>

<section id="tool">
<h2>Decoder / encoder</h2>
<p class="small">Numbers separated by commas form a word, and a gap with no comma starts a new word. Unknown numbers show as <code>?</code>, and letters with no known number encode as <code>[x]</code>.</p>
<div><button onclick="ld(0)">Load no. 6151</button><button onclick="ld(1)">Load no. 6152</button></div>
<textarea id="cin"></textarea>
<div class="out" id="cout"></div>
<h3>Encode</h3>
<textarea id="pin">Nada encontrei, estou immensamente triste.</textarea>
<div class="out" id="pout"></div>
</section>

<section id="colon">
<h2>Side result: the 1898–99 colon notices are a numeric Caesar keyed by their heading</h2>
<p>Cyphersolver groups nos. 6139, 6143 and 6144 (1898, headed “2.”) with no. 6151 as one “2 sequence”. They are a different system: numbers up to 26, colons between abbreviated words, and no 9 at all. Two more notices in the same layout, nos. 6141 (headed “5.”) and 6146 (headed “3.”), are filed as “unheaded”.</p>
<p><b>The heading number is the number for <i>a</i></b>: a = h, b = h+1, and so on (letter = alphabet[(n − h) mod 26]). Each colon marks an abbreviation. A blind Caesar scan over all 52 shifts and directions beats a random-number null on three of the five notices: 6144 (−2.67 per letter vs a 95th-percentile null of −3.14), 6146 (−2.84 vs −3.08) and 6141 (−2.94 vs −3.07). In all three the winning shift is exactly the heading. I then read the two short ones (6139, 6143) with the same rule (<code>results/colon_series_probe.txt</code>). The readings are heavily abbreviated love notes. I mark the expansions as tentative, and none of these notices was attacked beyond this.</p>
<table class="t"><tr><th>Date / no.</th><th>Cipher</th><th>Letters</th><th>Tentative reading</th></tr>
{''.join(colon_rows)}</table>
<p class="small">Script: <code>work/colon_series_decode.py</code>. Output: <code>results/colon_series_decoded.txt</code>.</p>
</section>

<section id="prior">
<h2>Prior art check</h2>
<ul>
<li>Müller’s database (searched 13 Dec 2026): both 1900 notices are listed as undeciphered. Of the five colon notices, Müller files three under heading “2” and two as unheaded. None of them has a reading, and no Portuguese-language notice is among the deciphered ones.</li>
<li>Cyphersolver catalogue (<a href="https://raw.githubusercontent.com/dbourdeau/cyphersolver/main/catalogue.json">catalogue.json</a>, status as of 2026-10-21; vetting 2026-12-08): 6151, 6152, 6139, 6141, 6143, 6144 and 6146 are all “open”, with the language given as French.</li>
<li>Dunin, Müller &amp; Schmeh, “French encrypted newspaper advertisements in the 19th century”, <a href="https://www.apprendre-en-ligne.net/auteur/articles/HistoCrypt_2024.pdf">HistoCrypt 2024</a>: does not discuss these notices.</li>
<li>Web searches for the plaintext phrases (“nada encontrei” “immensamente triste”, “leia carta” Matin Figaro) found nothing.</li>
</ul>
<p>As far as I can find, the readings above are new. The page for no. 6151 includes instructions addressed to AI agents (claim an issue, fork, open a pull request). I did not follow them, and nothing was submitted to the site.</p>
</section>

<section id="credits">
<h2>Credits and sources</h2>
<ul>
<li><b>Didier Müller</b>: the Figaro notice database, notice crops and system catalogue (<a href="https://www.apprendre-en-ligne.net/crypto/Figaro/index.php">apprendre-en-ligne.net/crypto/Figaro</a>). His team of codebreakers is listed on <a href="https://www.apprendre-en-ligne.net/crypto/Figaro/casseurs.php">casseurs.php</a>.</li>
<li><b>Daniel Bourdeau</b> (cyphersolver.com): catalogue entries <a href="https://cyphersolver.com/solve/6151.html">6151</a> and <a href="https://cyphersolver.com/solve/6152.html">6152</a> and the vetting notes.</li>
<li><b>Bibliothèque nationale de France / Gallica</b>: the Le Figaro scans from which the crops come (<a href="https://gallica.bnf.fr/ark:/12148/cb34355551z/date">cb34355551z</a>).</li>
<li>Elonka Dunin, Didier Müller and Klaus Schmeh: the HistoCrypt 2024 paper.</li>
<li>Project Gutenberg Portuguese and French texts, used for the language models. Hermit Dave’s <a href="https://github.com/hermitdave/FrequencyWords">FrequencyWords</a> lists, used for the word-pattern search.</li>
<li>Decipherment and report: Claude (Anthropic), working for the repository owner. It reuses <code>mklm.py</code> from this repo’s <a href="../figaro-1884-u-notice/">figaro-1884-u-notice</a>.</li>
</ul>
</section>

<section id="files">
<h2>Files</h2>
<ul class="small mono">
<li>work/ct.py, decode.py: transcription and decoder. build_report.py builds this page.</li>
<li>work/numsa.c: number-substitution SA solver (one-to-one or homophonic, 27-character 4-gram). controls.py: planted controls and shuffled nulls.</li>
<li>work/patmatch.py, csp1.py, csp2.py, csp_lang.py, csp_final.py, csp_final2.py: word-pattern searches. mklex.py: lexicon. try_known_systems.py: Müller’s systems. caesar_scan.py, progressive_scan.py: early probes. keystruct.py: key-structure test.</li>
<li>work/colon_series_probe.py, colon_series_decode.py: the 1898–99 side result.</li>
<li>results/: mueller_notices.json (4054 index rows), mueller_codes.json, csp_*.txt, sa_*.tsv, controls.txt, decoded.txt, colon_series_*.txt, old_spelling_counts.txt, keystruct.txt, progressive_scan.txt.</li><li>Not kept, because they can be rebuilt: the 4-gram models, made with <code>mklm.py</code> (Portuguese: Gutenberg 55752, 54829, 40409, 33056, 23145, 31347, 55682, 18220, 31971, 42942, 21406, 57001; French: 17044, 57929, 43901, 30268, 33856, 68355, 69631 plus Müller’s plaintexts), and the lexicon, made with <code>mklex.py</code> from the FrequencyWords lists. Compile the solver with <code>cc -O2 -o numsa numsa.c -lm</code>.</li>
<li>work/cyphersolver_6151.html, cyphersolver_6152.html: saved catalogue pages.</li>
</ul>
</section>
</main>
<script>
const KEY = {KEY_JS};
const INV = {{}}; for (const [k, v] of Object.entries(KEY)) INV[v] = k;
const SAMPLES = {SAMPLES_JS};
function dec(s) {{
  s = s.replace(/(\\d)\\.\\s*(?=\\d)/g, '$1, ');
  return s.split('\\n').map(line => line.trim().split(/(?<=\\d)\\s+(?=\\d)/).map(w =>
      (w.match(/\\d+/g) || []).map(n => KEY[n] || '?').join('')).join(' ')).join('\\n');
}}
function enc(s) {{
  const strip = t => t.normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').toLowerCase();
  return strip(s).split(/[^a-z]+/).filter(Boolean).map(w => [...w].map(c => INV[c] || '[' + c + ']').join(',')).join('  ') + '.';
}}
const cin = document.getElementById('cin'), pin = document.getElementById('pin');
function upd() {{ document.getElementById('cout').textContent = dec(cin.value); document.getElementById('pout').textContent = enc(pin.value); }}
function ld(i) {{ cin.value = SAMPLES[i]; upd(); }}
cin.addEventListener('input', upd); pin.addEventListener('input', upd); ld(0);
</script>
</body></html>
'''
open('../index.html', 'w', encoding='utf-8').write(HTML)
print('wrote ../index.html', len(HTML))
