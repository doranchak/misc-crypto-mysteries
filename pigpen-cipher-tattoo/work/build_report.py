"""Write ../index.html from solution_fit.json (the posted solution fitted to the
photo, see solution_fit.py) and transcription.json (my earlier partial reading,
from make_transcription.py)."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
SOL = json.load(open(os.path.join(HERE, 'solution_fit.json')))
OLD = {w['key']: w for w in json.load(open(os.path.join(HERE, 'transcription.json')))}
WORDS = json.load(open(os.path.join(HERE, 'words.json')))

# how each segment is shown (the solver's spelling and punctuation)
DISP = {'1.3': "J'IR", '1.8': 'RÊVES,', '2.2': 'THÉORIE,', '2.6': 'BAS,', '2.8': "N'",
        '3.9': 'BIEN.', '4.4': 'VIE,', '4.9': 'RIEN.'}
JOIN = {'1.3', '2.8'}          # no space after (J'IR|AI, N'|Y)
NOTE = {
    '1.1': 'my reading missed the dash in N',
    '1.3': 'J, a small apostrophe mark, then IR. The J stands apart, so equal-width cells fit badly; J alone fits r = 0.862',
    '2.2': 'I had guessed T’ENVIE: the H merged with the next box (a shared stroke), and I took the O for a wedge',
    '2.4': 'Q U E = ⊓• &lt; □. Sideways, these strokes read ⊏• Λ □ (OVE)',
    '3.5': 'same word as 2.4',
    '3.6': 'I read five wedges here; the second glyph is the box letter O',
    '4.4': 'V is the bottom wedge ∧. Sideways it turned into &lt;, so VIE could not fit',
    '4.8': 'the solver’s G fits better than the corner my earlier fit drew: r = 0.883 against 0.844',
}
BASE = lambda c: chr(ord(c) - 9) if 'J' <= c <= 'R' else (chr(ord(c) - 4) if 'W' <= c <= 'Z' else c)

T = []
n = {'read': 0, 'glyphs': 0, 'missed': 0}
better = 0
for key, s in SOL.items():
    o = OLD[key]
    alts = [a.strip() for a in o['alt'].split(',') if a.strip()]
    if o['text'].upper() == s['word'] and o['conf'] != 'low':
        cat = 'read'
    elif o['render'] == s['frame'] or s['frame'] in alts or (
            len(o['render']) == len(s['frame']) and all(BASE(a) == BASE(b) for a, b in zip(o['render'], s['frame']))):
        cat = 'glyphs'
    else:
        cat = 'missed'
    n[cat] += 1
    if s['score'] >= o['score'] - 0.005:
        better += 1
    note = NOTE.get(key, '')
    if not note and cat == 'glyphs':
        note = f'sideways I read these strokes as {o["render"]}'
    if not note and cat == 'missed' and o['conf'] == 'low':
        note = 'defocused far end' if key[0] == '1' or key in ('2.7', '2.8', '2.9', '2.10') else ''
    T.append({'key': key, 'line': WORDS[key][0], 'xa': WORDS[key][1], 'xb': WORDS[key][2],
              'word': s['word'], 'disp': DISP.get(key, s['word']), 'join': key in JOIN,
              'frame': s['frame'], 'score': s['score'], 'geo': s['geo'],
              'old': o['render'], 'old_text': o['text'], 'old_conf': o['conf'], 'old_score': o['score'],
              'cat': cat, 'note': note})

HTML = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pigpen cipher tattoo (r/codes) – solved</title>
<style>
:root{
  --bg:#fbfaf7; --panel:#ffffff; --ink:#1f2328; --muted:#667085; --line:#e5e1d8; --soft:#f3f0e8;
  --accent:#9a5b13; --accent-soft:#f7ead6;
  --good:#2f7d4f; --good-soft:#e1f1e7; --bad:#b42318; --bad-soft:#fbe4e1; --warn:#a16207; --warn-soft:#fbefd0;
  --hl:#257de0; --hl-soft:rgba(37,125,224,.18);
  --mono: ui-monospace,"SF Mono",Menlo,Consolas,monospace;
}
@media (prefers-color-scheme: dark){
  :root{ --bg:#14171a; --panel:#1b1f23; --ink:#e6e8ea; --muted:#9aa4af; --line:#2c333a; --soft:#22272c;
    --accent:#e0a458; --accent-soft:#3a2d1c;
    --good:#6cc08b; --good-soft:#1c3025; --bad:#f0827a; --bad-soft:#3a2120; --warn:#e0b050; --warn-soft:#3a3018;
    --hl:#5aa2f0; --hl-soft:rgba(90,162,240,.25); }
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.58 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header{padding:28px 24px 8px;max-width:1150px;margin:0 auto}
h1{font-size:26px;margin:0 0 4px;letter-spacing:-.01em}
h1 .sub{display:block;font-size:14px;font-weight:400;color:var(--muted);margin-top:4px}
h2{font-size:20px;margin:0 0 6px}
h3{font-size:16px;margin:22px 0 6px}
p{margin:6px 0 10px}
a{color:var(--accent)}
.status{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:6px 10px;font-weight:600;margin:10px 0 0}
nav{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(6px);border-bottom:1px solid var(--line)}
nav .in{max-width:1150px;margin:0 auto;padding:8px 24px;display:flex;gap:16px;flex-wrap:wrap;font-size:13px}
nav a{color:var(--muted);text-decoration:none} nav a:hover{color:var(--accent)}
main{max-width:1150px;margin:0 auto;padding:0 24px 80px}
section{margin-top:40px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin-top:12px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.card b.k{display:block;font-size:12.5px;color:var(--accent);text-transform:uppercase;letter-spacing:.04em;margin-bottom:2px}
.muted{color:var(--muted)} .small{font-size:13px}
table{border-collapse:collapse;width:100%;font-size:13.5px;background:var(--panel);border:1px solid var(--line);border-radius:8px;overflow:hidden}
th,td{padding:6px 9px;text-align:left;border-bottom:1px solid var(--line);vertical-align:top}
th{background:var(--soft);font-weight:600;font-size:12.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}
tr:last-child td{border-bottom:0}
td.n{text-align:right;font-variant-numeric:tabular-nums}
code,.mono{font-family:var(--mono)}
code{background:var(--soft);padding:1px 5px;border-radius:4px;font-size:12.5px}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin:10px 0}
.callout{border-left:4px solid var(--accent);background:var(--accent-soft);border-radius:0 8px 8px 0;padding:10px 14px;margin:12px 0}
.goodbox{border-left:4px solid var(--good);background:var(--good-soft);border-radius:0 8px 8px 0;padding:10px 14px;margin:12px 0}
.warnbox{border-left:4px solid var(--warn);background:var(--warn-soft);border-radius:0 8px 8px 0;padding:10px 14px;margin:12px 0}
figure{margin:10px 0}
figure img{max-width:100%;border:1px solid var(--line);border-radius:8px;background:#fff;display:block}
figcaption{font-size:13px;color:var(--muted);margin-top:4px}
.plain{font:600 19px/1.75 var(--mono);background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 16px}
.plain .ln{display:flex;gap:2px 0;flex-wrap:wrap;align-items:baseline}
.plain .ln b{font:500 12px var(--mono);color:var(--muted);width:76px;flex:none}
.plain .en{font:400 14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:var(--muted);margin:0 0 8px 76px}
.w{cursor:pointer;border-radius:4px;padding:0 2px;margin-right:.55em}
.w.j{margin-right:0}
.w.read{color:var(--good)} .w.glyphs{color:var(--hl)} .w.missed{color:var(--warn)}
.w:hover,.w.sel{background:var(--hl-soft)}
.legend{display:flex;gap:16px;flex-wrap:wrap;font-size:13px;margin:6px 0}
.legend span::before{content:"";display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px;vertical-align:-1px;background:currentColor}
.controls{display:flex;gap:14px;flex-wrap:wrap;align-items:center;margin:8px 0;font-size:14px}
.controls label{display:flex;gap:5px;align-items:center;cursor:pointer}
button{font:13px/1 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;padding:6px 10px;border-radius:6px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer}
button:hover,button.on{border-color:var(--accent);color:var(--accent)}
.vz{display:grid;grid-template-columns:minmax(0,560px) minmax(0,1fr);gap:20px;align-items:start;margin-top:10px}
@media (max-width:900px){.vz{grid-template-columns:1fr}}
.cols{border:1px solid var(--line);border-radius:8px;background:#fff;overflow:hidden}
.cols svg{display:block;width:100%;height:auto}
.side{position:sticky;top:48px}
.zoom svg{display:block;max-width:100%;max-height:72vh;width:auto;height:auto;border:1px solid var(--line);border-radius:8px;background:#fff;margin:0 auto 6px}
.info h4{margin:0 0 4px;font:600 18px/1.35 var(--mono)}
.info .lbl{font-size:11.5px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);margin-top:10px}
.cat{display:inline-block;font-size:11.5px;font-weight:600;border-radius:5px;padding:1px 7px;border:1px solid;white-space:nowrap}
.cat.read{color:var(--good);border-color:var(--good);background:var(--good-soft)}
.cat.glyphs{color:var(--hl);border-color:var(--hl);background:var(--hl-soft)}
.cat.missed{color:var(--warn);border-color:var(--warn);background:var(--warn-soft)}
textarea,input[type=text]{font:14px/1.4 var(--mono);padding:7px 9px;border:1px solid var(--line);border-radius:8px;background:var(--panel);color:var(--ink);width:100%}
.out{font:15px/1.45 var(--mono);min-height:40px;padding:8px 10px;border:1px dashed var(--line);border-radius:8px;background:var(--soft);white-space:pre-wrap;word-break:break-word}
.pig{background:#fff;color:#1f2328;border:1px solid var(--line);border-radius:8px;padding:8px;overflow:auto;max-height:640px}
.pig svg{display:block}
.keyt{display:grid;grid-template-columns:repeat(13,minmax(0,1fr));gap:6px}
@media (max-width:800px){.keyt{grid-template-columns:repeat(7,minmax(0,1fr))}}
.keyt div{background:var(--panel);border:1px solid var(--line);border-radius:8px;text-align:center;padding:6px 2px;cursor:pointer}
.keyt div:hover{border-color:var(--accent)}
.keyt div.unused{opacity:.55}
.keyt b{display:block;font:600 14px var(--mono)}
.keyt small{display:block;font:12px var(--mono);color:var(--muted)}
.keyt svg{color:var(--ink)}
.two{display:grid;grid-template-columns:220px minmax(0,1fr);gap:20px;align-items:start}
@media (max-width:700px){.two{grid-template-columns:1fr}}
.keyimg{display:grid;grid-template-columns:minmax(0,300px) minmax(0,1fr);gap:20px;align-items:start}
@media (max-width:800px){.keyimg{grid-template-columns:1fr}}
</style>
</head>
<body>
<header>
<h1>Pigpen cipher tattoo<span class="sub">r/codes post <a href="https://www.reddit.com/r/codes/comments/1ygzzx1/pigpen_cipher_tattoo_can_someone_decode_it/">“Pigpen cipher tattoo – can someone decode it?”</a> by <b>u/PresentAntelope2570</b>, 9 Dec 2026 (one blurry phone photo; no other context)</span></h1>
<div class="status">Solved by u/GIRASOL-GRU in the thread. The text is French, written in pigpen down four columns, and ends “… car je ne regrette rien.”</div>
</header>
<nav><div class="in">
<a href="#solution">Solution</a><a href="#key">Key</a><a href="#viz">Visualizer</a><a href="#check">Check against the photo</a>
<a href="#earlier">My earlier reading</a><a href="#table">Transcription</a><a href="#tools">Encoder / decoder</a><a href="#files">Files</a>
</div></nav>
<main>

<section id="solution">
<h2>Solution</h2>
<div class="cards">
<div class="card"><b class="k">Solver</b><b>u/GIRASOL-GRU</b> posted the plaintext and the key in the r/codes thread. I only checked their reading against the photo.</div>
<div class="card"><b class="k">Layout</b>The text runs <b>top to bottom in four columns</b>, read left to right. The photo needs no mirroring: turned so that the columns run straight down, every glyph is upright.</div>
<div class="card"><b class="k">Key</b>The usual pigpen grid (A–I, then J–R with a dot), drawn with short dashes for dots. The X is filled <b>T top, S left, U right, V bottom</b> (W X Y Z in the same places with a dot).</div>
<div class="card"><b class="k">Language</b>French. The solver added accents, some punctuation and spacing for clarity. The two commas in column 2 are visible in the photo.</div>
</div>
<h3>Plaintext, column by column</h3>
<p class="small muted">The solver’s text, split where the columns break. Colours compare it with my earlier partial reading (click a word to see it in the photo).</p>
<div class="legend"><span style="color:var(--good)">I had read it (__NREAD__)</span><span style="color:var(--hl)">I had the right strokes but decoded them with the wrong key (__NGLYPHS__)</span><span style="color:var(--warn)">I had misread it, mostly in the blurred far ends (__NMISSED__)</span></div>
<div class="plain" id="plainBox"></div>
<div class="callout"><b>u/GIRASOL-GRU’s text:</b> “UN JOUR J’IRAI VIVRE DANS LES RÊVES, OU EN THÉORIE, PARCE QUE LA BAS, IL N’Y A PAS DE REGLES ET QUE TOUT SE PASSE BIEN. LIBRE ET EN VIE, CAR JE NE REGRETTE RIEN.”<br>
<b>Their translation:</b> “Someday I’ll go live in my dreams, or, in theory, because there aren’t any rules there, and everything goes well. Free and alive, regretting nothing. Or something like that.”</div>
<p class="small muted">More literally: “One day I will go and live in dreams, or in theory, because over there there are no rules and everything goes well. Free and alive, for I regret nothing.” <i>En vie</i> (alive) sounds the same as <i>envie</i> (desire).</p>
</section>

<section id="key">
<h2>Key</h2>
<div class="keyimg">
<figure><img src="source/solution_key_girasol-gru.png" alt="u/GIRASOL-GRU's key: grid AJ BK CL / DM EN FO / GP HQ IR and X with TW top, SX left, UY right, VZ bottom"><figcaption>The key as u/GIRASOL-GRU posted it. Each cell holds the plain letter and the dotted letter.</figcaption></figure>
<div>
<p class="small muted">Each glyph is drawn as it appears when the columns run downward. Dotted letters use a short dash, as the tattoo does. Faded tiles mark letters the tattoo never uses (F K M W X Z), so the photo cannot confirm where they go. Click a letter to add it to the encoder.</p>
<div class="keyt" id="keyt"></div>
</div>
</div>
</section>

<section id="viz">
<h2>Visualizer</h2>
<p class="small muted">These are the four columns of the tattoo. I straightened each one along its curve (<code>work/dewarp.py</code>) and stood them upright side by side, read top to bottom, left to right. The overlay is the solution drawn in the solver’s key, at the position, size and slant fitted to the photo. The boxes and labels use the colours of the plaintext above. Click a word for a close-up.</p>
<div class="controls">
<label><input type="radio" name="bg" value="m_g" checked> photo</label>
<label><input type="radio" name="bg" value="m16_"> deconvolved (Richardson–Lucy, r=16)</label>
<label><input type="checkbox" id="ov" checked> overlay solution glyphs</label>
<label><input type="checkbox" id="bxs" checked> word boxes</label>
<label><input type="checkbox" id="lbl" checked> labels</label>
</div>
<div class="vz">
<div class="cols" id="cols"></div>
<div class="side">
<div class="zoom" id="zoom"></div>
<div class="info panel" id="info"><p class="muted">Click a word.</p></div>
</div>
</div>
</section>

<section id="check">
<h2>Check against the photo</h2>
<p>I drew each solution word into its box in the solver’s key, fitted its position, size and slant with Nelder–Mead, and scored it by Pearson correlation <i>r</i> with the blurred photo, as before (<code>work/solution_fit.py</code>).</p>
<ul>
<li><b>Columns 3 and 4 are sharp, and the solution matches them.</b> Every word there fits within 0.005 of my earlier best reading, or better. In the __NGLYPHS__ words where I had the right strokes but the wrong key, the solution uses exactly those strokes.</li>
<li><b>REGRETTE fits better with the solver’s key.</b> My earlier fit drew the G with the corner of a C, because in my sideways frame G and C swap. Drawn correctly, the word’s fit rises from r = 0.844 to 0.883.</li>
<li><b>The blurred parts neither confirm nor contradict it.</b> In column 1 and in column 2 from THÉORIE on, my readings were shape guesses chosen to fit the blur. Most of them score a little higher than the solution there, by up to 0.06, and by 0.15 on the one-glyph boxes Y and A, where a blurred corner looks like a box. A few fit the solution better (UN, OU, N). In these words the solution rests on the French. The glyph counts support it: each word’s length is one of the counts I had estimated for its box before the solution was posted.</li>
<li>Overall, __NBETTER__ of 37 words fit as well as my earlier best reading (within 0.005) or better.</li>
</ul>
</section>

<section id="earlier">
<h2>My earlier reading: what went wrong</h2>
<p>Before the solution was posted, I had read “… ET EN U?E PAR JE NE REGRETTE RIEN” and pieces of two other lines. I couldn’t explain several clearly drawn words (OVE twice, U?E, an S–Z-only word, RECPES). All of these came from one wrong turn.</p>
<div class="two">
<figure><img src="img/columns.jpg" alt="the tattoo band turned so the four columns run downward"><figcaption>The way to read it: a crop of the posted photo, turned so the columns run downward. Glyphs are upright.</figcaption></figure>
<div>
<h3 style="margin-top:0">Orientation</h3>
<p>I turned the photo so that the text ran <i>across</i>. That made it read right to left, with commas in front of words. I took that as a mirror-image photo and flipped it left to right. A quarter turn plus a flip is a <b>reflection across a diagonal</b>, so every glyph came out transposed, with its top and left sides swapped and its bottom and right sides swapped.</p>
<figure><img src="img/band_mirror.jpg" alt="the tattoo band laid sideways and mirrored"><figcaption>My reading frame: the columns laid sideways and mirrored. Every glyph here is transposed.</figcaption></figure>
<p>Under that reflection some pigpen letters keep their shape and others trade places:</p>
<table style="max-width:640px">
<tr><th>Look the same</th><td class="mono">A E I &nbsp; J N R &nbsp; S T</td></tr>
<tr><th>Trade places</th><td class="mono">B↔D &nbsp; C↔G &nbsp; F↔H &nbsp; K↔M &nbsp; L↔P &nbsp; O↔Q &nbsp; U↔V &nbsp; W↔X &nbsp; Y↔Z</td></tr>
</table>
<p class="small muted">S and T only stayed put by accident. The reflection swaps the top and left wedges, and the solver’s key also has T and S the other way round from the key I assumed (S top, T left), so the two swaps cancel.</p>
</div>
</div>
<p>That is why <b>JE</b>, <b>NE</b>, <b>RIEN</b>, <b>ET</b>, <b>EN</b> and <b>SE</b> still read correctly: all of their letters are in the first row of the table. REGRETTE has one letter from the second row, its G. The words I couldn’t explain were the right strokes read through the swapped letters:</p>
<table style="max-width:760px">
<tr><th>Box</th><th>My reading</th><th>Solution</th><th>Swaps</th></tr>
<tr><td>2.4, 3.5</td><td class="mono">OVE</td><td class="mono"><b>QUE</b></td><td class="mono">O↔Q, V↔U</td></tr>
<tr><td>2.3</td><td class="mono">LARGE</td><td class="mono"><b>PARCE</b></td><td class="mono">L↔P, G↔C</td></tr>
<tr><td>3.1, 3.8</td><td class="mono">LAS, LASSE</td><td class="mono"><b>PAS, PASSE</b></td><td class="mono">L↔P</td></tr>
<tr><td>3.2</td><td class="mono">CE / BE</td><td class="mono"><b>DE</b></td><td class="mono">B↔D</td></tr>
<tr><td>3.3</td><td class="mono">RECPES</td><td class="mono"><b>REGLES</b></td><td class="mono">C↔G, P↔L</td></tr>
<tr><td>4.1</td><td class="mono">PIDRE</td><td class="mono"><b>LIBRE</b></td><td class="mono">P↔L, D↔B</td></tr>
<tr><td>4.4</td><td class="mono">U?E (UIE)</td><td class="mono"><b>VIE</b></td><td class="mono">U↔V</td></tr>
<tr><td>4.5</td><td class="mono">GAR (shown as PAR)</td><td class="mono"><b>CAR</b></td><td class="mono">G↔C</td></tr>
</table>
<p>The dictionary test still found REGRETTE because its R, E and T look the same in both frames, and my stroke features were loose enough to let the G through.</p>
<h3>What the earlier attempt did</h3>
<ol class="small">
<li><b>Geometry.</b> I cropped the text, turned it so the lines ran across, and straightened each one along a hand-placed centreline (<code>work/pipeline.py</code>, <code>work/dewarp.py</code>). The visualizer still uses these strips, stood back upright.</li>
<li><b>Sharpening.</b> Richardson–Lucy deconvolution with a disk point-spread function (radius 16 px, 60 iterations; <code>work/rl.py</code>).</li>
<li><b>Reading by synthesis.</b> I drew candidate pigpen words into each box, blurred them with the same disk, and fitted the box by correlation (<code>work/synth.py</code>, <code>work/fitword.py</code>). Then I searched glyph shapes (<code>work/shapes.py</code>) and scored words from 50k-word frequency lists in 13 languages (<code>work/dictscore.py</code>, <code>work/langtest.py</code>).</li>
<li><b>What would have caught it:</b> I tried only “as photographed” and “mirrored”, both with the text running across. Testing all eight square symmetries against the dictionary step would also have tried the frame with the columns upright.</li>
</ol>
</section>

<section id="table">
<h2>Transcription</h2>
<p class="small muted">Glyphs in the solver’s key, read top to bottom: ⌟ ⊔ ⌞ / ⊐ □ ⊏ / ⌝ ⊓ ⌜ = A–I; X wedges ∨ (top) = T, &gt; (left) = S, &lt; (right) = U, ∧ (bottom) = V; “•” (a dash in the tattoo) = the dotted letter. “My reading” is in my old sideways frame; lowercase marks a stroke-level guess. Fit r is the correlation of the fitted rendering with the photo strip.</p>
<div style="overflow-x:auto"><table id="ttab"><tr><th>Box</th><th>Solution</th><th>Glyphs (solver’s key)</th><th>My reading</th><th>Compared</th><th>Fit r<br>solution</th><th>Fit r<br>mine</th><th>Note</th></tr></table></div>
</section>

<section id="tools">
<h2>Encoder / decoder (solver’s key)</h2>
<div class="panel">
<h3 style="margin-top:0">Encode text → pigpen</h3>
<input type="text" id="enc" value="LIBRE ET EN VIE CAR JE NE REGRETTE RIEN">
<div class="controls">
<label><input type="checkbox" id="encVert"> one column, top to bottom (as tattooed)</label>
<label><input type="checkbox" id="encDot"> round dots instead of dashes</label>
<label><input type="checkbox" id="encTouch" checked> letters touch (tattoo style)</label>
</div>
<div class="pig" id="encOut"></div>
</div>
<div class="panel">
<h3 style="margin-top:0">Decode glyph notation → text</h3>
<p class="small muted">Type glyphs in the notation of the transcription table, following a glyph with <code>•</code> (or <code>.</code>) for a dot or dash. Spaces separate words. ASCII stand-ins work too: <code>v</code> for ∨, <code>^</code> for ∧.</p>
<div class="controls"><button data-g="⌟">⌟</button><button data-g="⊔">⊔</button><button data-g="⌞">⌞</button><button data-g="⊐">⊐</button><button data-g="□">□</button><button data-g="⊏">⊏</button><button data-g="⌝">⌝</button><button data-g="⊓">⊓</button><button data-g="⌜">⌜</button><button data-g="∨">∨</button><button data-g="&gt;">&gt;</button><button data-g="&lt;">&lt;</button><button data-g="∧">∧</button><button data-g="•">•</button><button data-g=" ">space</button><button id="decClr">clear</button></div>
<input type="text" id="dec" value="⌞•⌜⊔⌜•□ □∨ □□• ∧⌜□ ⌞⌟⌜• ⌟•□ □•□ ⌜•□⌝⌜•□∨∨□ ⌜•⌜□□•">
<div class="out" id="decOut"></div>
</div>
</section>

<section id="files">
<h2>Files</h2>
<table>
<tr><td><code>source/photo.jpeg</code></td><td>the posted photo (i.redd.it/r5m9hjrcfl6i1.jpeg); <code>source/reddit_post.json</code> post metadata</td></tr>
<tr><td><code>source/solution_girasol-gru.txt</code>, <code>solution_key_girasol-gru.png</code></td><td>u/GIRASOL-GRU’s solution comment and key</td></tr>
<tr><td><code>work/solution_fit.py</code> → <code>solution_fit.json</code></td><td>fits each solution word to its box (key converted to the sideways strip frame), with my earlier reading for comparison</td></tr>
<tr><td><code>work/pipeline.py</code>, <code>dewarp.py</code>, <code>rl.py</code></td><td>photo → band → deconvolution → straightened sideways strips <code>img/m_g{1-4}.png</code>, <code>img/m16_{1-4}.png</code>; <code>img/columns.jpg</code> is the band turned upright</td></tr>
<tr><td><code>work/synth.py</code>, <code>fitword.py</code></td><td>pigpen renderer, correlation score, geometry fit</td></tr>
<tr><td><code>work/shapes.py</code>, <code>dictscore.py</code>, <code>cand.py</code>, <code>regex.py</code>, <code>langtest.py</code>, <code>xwords.py</code></td><td>the earlier attempt: shape search, 13-language dictionary scoring, pattern search (<code>shapes16.*</code>, <code>dict16_view.txt</code>)</td></tr>
<tr><td><code>work/words.json</code></td><td>word boxes (line, x-range in the strip frame)</td></tr>
<tr><td><code>work/make_transcription.py</code> → <code>transcription.json</code></td><td>my earlier partial reading, fitted</td></tr>
<tr><td><code>work/build_report.py</code></td><td>writes this page</td></tr>
<tr><td><code>work/zoom.py</code></td><td>labelled zoom of any strip range (photo over deconvolved)</td></tr>
</table>
</section>
</main>

<script>
const T = __DATA__;
const GRID={A:'rb',B:'lrb',C:'lb',D:'trb',E:'trbl',F:'tlb',G:'tr',H:'tlr',I:'tl'};
'JKLMNOPQR'.split('').forEach((c,i)=>GRID[c]=GRID['ABCDEFGHI'[i]]);
// X wedges: v = top, > = left, < = right, ^ = bottom
const XS_STD={S:'v',T:'>',U:'<',V:'^',W:'v',X:'>',Y:'<',Z:'^'};   // key of the sideways strip frame (synth.py)
const XS_SOL={T:'v',S:'>',U:'<',V:'^',W:'v',X:'>',Y:'<',Z:'^'};   // u/GIRASOL-GRU's key, upright
const DOT=new Set('JKLMNOPQRWXYZ'.split(''));
const FRAME={}; 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('').forEach(c=>FRAME[c]=c);
['BD','CG','FH','KM','LP','OQ','UV','WX','YZ'].forEach(([a,b])=>{FRAME[a]=b;FRAME[b]=a;});
const SYM={A:'⌟',B:'⊔',C:'⌞',D:'⊐',E:'□',F:'⊏',G:'⌝',H:'⊓',I:'⌜'};
const XSYM={v:'∨','>':'>','<':'<','^':'∧'};
function solSym(c){const b=DOT.has(c)&&c<'S'?String.fromCharCode(c.charCodeAt(0)-9):c;
  return (SYM[b]||XSYM[XS_SOL[c]]||c)+(DOT.has(c)?'•':'');}
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');

// polyline segments for one word in a box (same geometry as work/synth.py)
function glyphSegs(word,g,opt={}){
  const XS=opt.key==='sol'?XS_SOL:XS_STD;
  const n=word.length,w=(g.x1-g.x0)/n,yc=(g.yt+g.yb)/2,sh=g.shear||0;
  const P=(x,y)=>[x+sh*(yc-y),y]; const segs=[];
  for(let i=0;i<n;i++){
    const c=word[i],a=g.x0+i*w,b=a+w; let dot;
    if(GRID[c]){const s=GRID[c];
      if(s.includes('t'))segs.push([P(a,g.yt),P(b,g.yt)]);
      if(s.includes('b'))segs.push([P(a,g.yb),P(b,g.yb)]);
      if(s.includes('l'))segs.push([P(a,g.yt),P(a,g.yb)]);
      if(s.includes('r'))segs.push([P(b,g.yt),P(b,g.yb)]);
      dot=[(a+b)/2,yc];}
    else if(XS[c]){const s=XS[c],m=(a+b)/2,H=g.yb-g.yt;
      if(s==='v'){segs.push([P(a,g.yt),P(m,g.yb),P(b,g.yt)]);dot=[m,g.yt+.32*H];}
      else if(s==='^'){segs.push([P(a,g.yb),P(m,g.yt),P(b,g.yb)]);dot=[m,g.yb-.32*H];}
      else if(s==='>'){segs.push([P(a,g.yt),P(b,yc),P(a,g.yb)]);dot=[a+.32*w,yc];}
      else {segs.push([P(b,g.yt),P(a,yc),P(b,g.yb)]);dot=[b-.32*w,yc];}}
    else continue;
    if(DOT.has(c)){ if(opt.round||!GRID[c]) segs.push({dot:P(dot[0],dot[1])});
      else {const hw=.17*w;segs.push([P(dot[0]-hw,dot[1]),P(dot[0]+hw,dot[1])]);}}
  }
  return segs;
}
function segsSVG(segs,sw,col){
  return segs.map(s=>s.dot?`<circle cx="${s.dot[0].toFixed(1)}" cy="${s.dot[1].toFixed(1)}" r="${(sw*.8).toFixed(1)}" fill="${col||'currentColor'}"/>`
    :`<polyline points="${s.map(p=>p[0].toFixed(1)+','+p[1].toFixed(1)).join(' ')}" fill="none" stroke="${col||'currentColor'}" stroke-width="${sw}" stroke-linejoin="round" stroke-linecap="square"/>`).join('');
}
const COL={read:'#2f9e5b',glyphs:'#257de0',missed:'#d08a12'};
const CATL={read:'read before',glyphs:'right strokes, wrong key',missed:'misread'};
const TR='matrix(0 1 1 0 0 0)';   // strip frame (x along the line) -> upright column
const CW=150, LW=165;
let bg='m_g', ov=true, bxs=true, lbl=true, sel=null;

function stripG(k,big){   // one sideways strip, drawn in strip coordinates
  const ws=T.filter(w=>w.line===k);
  let s=`<image href="img/${bg}${k}.png" x="0" y="0" width="2840" height="150"/>`;
  if(ov) ws.forEach(w=>{s+=`<g opacity="${big?.55:.6}">`+segsSVG(glyphSegs(w.frame,w.geo),big?4:6,COL[w.cat])+'</g>';});
  if(bxs&&!big) ws.forEach(w=>{s+=`<rect data-k="${w.key}" x="${w.xa-8}" y="8" width="${w.xb-w.xa+16}" height="134" rx="6" fill="${sel===w.key?'rgba(37,125,224,.18)':'transparent'}" stroke="${COL[w.cat]}" stroke-width="${sel===w.key?5:2.5}" stroke-dasharray="${w.cat==='missed'?'10 6':''}" style="cursor:pointer"/>`;});
  return s;
}
function drawCols(){
  const W=4*(CW+LW); let s=`<svg viewBox="0 0 ${W} 2840" xmlns="http://www.w3.org/2000/svg">`;
  for(let k=1;k<=4;k++){const off=(k-1)*(CW+LW);
    s+=`<g transform="translate(${off},0) ${TR}">${stripG(k,false)}</g>`;
    s+=`<text x="${off+CW+12}" y="44" font-size="26" fill="#888">column ${k}</text>`;
    if(lbl) T.filter(w=>w.line===k).forEach(w=>{const y=(w.geo.x0+w.geo.x1)/2;
      s+=`<text data-k="${w.key}" x="${off+CW+12}" y="${(y+11).toFixed(0)}" font-size="32" font-weight="${sel===w.key?700:600}" fill="${COL[w.cat]}" style="cursor:pointer;font-family:ui-monospace,Menlo,monospace">${esc(w.disp)}</text>`;});
  }
  s+='</svg>';
  const el=document.getElementById('cols'); el.innerHTML=s;
  el.querySelectorAll('[data-k]').forEach(r=>r.addEventListener('click',()=>pick(r.dataset.k)));
}
function drawDetail(){
  const w=T.find(x=>x.key===sel); if(!w) return;
  const a=w.xa-40,b=w.xb+40,save=bg; let g='';
  ['m_g','m16_'].forEach((p,i)=>{bg=p; g+=`<g transform="translate(${i*(CW+16)},0) ${TR}">${stripG(w.line,true)}</g>`;}); bg=save;
  document.getElementById('zoom').innerHTML=`<svg viewBox="0 ${a} ${2*CW+16} ${b-a}" width="${2*CW+16}" height="${b-a}" xmlns="http://www.w3.org/2000/svg">${g}</svg>`+
    `<div class="small muted" style="text-align:center">left: photo · right: deconvolved${ov?' · overlay: solution':''}</div>`;
  document.getElementById('info').innerHTML=`<h4>${w.key} · ${esc(w.disp)}</h4><span class="cat ${w.cat}">${CATL[w.cat]}</span>
   <div class="lbl">Glyphs, top to bottom (solver’s key)</div><div class="mono">${esc(w.word.split('').map(solSym).join(' '))}</div>
   <div class="lbl">My earlier reading (sideways frame)</div><div class="mono">${esc(w.old_text)} <span class="muted">(${w.old_conf} confidence; drawn as ${esc(w.old)})</span></div>
   <div class="lbl">Fit r</div><div>solution ${w.score.toFixed(3)} · my reading ${w.old_score.toFixed(3)}</div>
   ${w.note?`<div class="lbl">Note</div><div>${w.note}</div>`:''}`;
  document.querySelectorAll('.w').forEach(e=>e.classList.toggle('sel',e.dataset.k===sel));
}
function pick(k){sel=k;drawCols();drawDetail();}
document.querySelectorAll('input[name=bg]').forEach(r=>r.addEventListener('change',e=>{bg=e.target.value;drawCols();drawDetail();}));
document.getElementById('ov').addEventListener('change',e=>{ov=e.target.checked;drawCols();drawDetail();});
document.getElementById('bxs').addEventListener('change',e=>{bxs=e.target.checked;drawCols();});
document.getElementById('lbl').addEventListener('change',e=>{lbl=e.target.checked;drawCols();});

// plaintext + table
(function(){
  const EN={1:'One day I will go and live in dreams, or',2:'in theory, because over there there are',3:'no rules and everything goes well.',4:'Free and alive, for I regret nothing.'};
  const r=document.getElementById('plainBox'); let h='';
  for(let k=1;k<=4;k++){h+=`<div class="ln"><b>column ${k}</b>`;
    T.filter(w=>w.line===k).forEach(w=>{h+=`<span class="w ${w.cat}${w.join?' j':''}" data-k="${w.key}" title="${w.key}: ${CATL[w.cat]}">${esc(w.disp)}</span>`;});
    h+=`</div><div class="en">${EN[k]}</div>`;}
  r.innerHTML=h;
  r.querySelectorAll('.w').forEach(e=>e.addEventListener('click',()=>{pick(e.dataset.k);document.getElementById('viz').scrollIntoView();}));
  const t=document.getElementById('ttab');
  T.forEach(w=>{const tr=document.createElement('tr');
    tr.innerHTML=`<td class="mono">${w.key}</td><td class="mono"><b>${esc(w.disp)}</b></td><td class="mono">${esc(w.word.split('').map(solSym).join(' '))}</td><td class="mono">${esc(w.old_text)}</td><td><span class="cat ${w.cat}">${CATL[w.cat]}</span></td><td class="n">${w.score.toFixed(3)}</td><td class="n">${w.old_score.toFixed(3)}</td><td class="small">${w.note||''}</td>`;
    tr.style.cursor='pointer'; tr.addEventListener('click',()=>{pick(w.key);document.getElementById('viz').scrollIntoView();});
    t.appendChild(tr);});
})();

// drawing words: upright solver's key across, or one column down (drawn in the strip frame, then transposed)
function wordSVG(text,opt={}){
  const cw=34,ch=40,gap=opt.touch?0:12,sw=3.5,pad=6; let x=pad,parts=[];
  const words=text.toUpperCase().replace(/[^A-Z ]/g,'').split(/ +/).filter(Boolean);
  const o={round:opt.round,key:opt.vert?'std':'sol'};
  words.forEach(wd=>{const t=opt.vert?wd.split('').map(c=>FRAME[c]).join(''):wd;
    const g={x0:x,x1:x+t.length*(cw+gap)-gap,yt:pad,yb:pad+ch,shear:0};
    if(opt.touch) parts.push(segsSVG(glyphSegs(t,g,o),sw));
    else t.split('').forEach((c,i)=>{const gx={x0:x+i*(cw+gap),x1:x+i*(cw+gap)+cw,yt:pad,yb:pad+ch,shear:0};parts.push(segsSVG(glyphSegs(c,gx,o),sw));});
    x=g.x1+cw*.9;});
  const L=Math.max(x,60),H=ch+2*pad;
  if(opt.vert) return `<svg width="${H}" height="${L}" viewBox="0 0 ${H} ${L}" xmlns="http://www.w3.org/2000/svg"><g transform="${TR}">${parts.join('')}</g></svg>`;
  return `<svg width="${L}" height="${H}" viewBox="0 0 ${L} ${H}" xmlns="http://www.w3.org/2000/svg">${parts.join('')}</svg>`;
}
(function(){
  const used=new Set(T.map(w=>w.word).join('').split(''));
  const k=document.getElementById('keyt');
  'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('').forEach(c=>{const d=document.createElement('div');
    if(!used.has(c)) d.className='unused';
    d.title=used.has(c)?c:`${c} does not occur in the tattoo`;
    d.innerHTML=`<b>${c}</b>${wordSVG(c,{})}<small>${esc(solSym(c))}</small>`;
    d.addEventListener('click',()=>{const e=document.getElementById('enc');e.value+=c;enc();});k.appendChild(d);});
})();
function enc(){
  const o={vert:document.getElementById('encVert').checked,round:document.getElementById('encDot').checked,touch:document.getElementById('encTouch').checked};
  document.getElementById('encOut').innerHTML=wordSVG(document.getElementById('enc').value,o);
}
['enc','encVert','encDot','encTouch'].forEach(id=>document.getElementById(id).addEventListener('input',enc)); enc();

// decoder (solver's key)
const S2L={'⌟':'A','⊔':'B','⌞':'C','⊐':'D','□':'E','⊏':'F','⌝':'G','⊓':'H','⌜':'I','∨':'T','v':'T','V':'T','>':'S','<':'U','∧':'V','^':'V','Λ':'V'};
const XDOT={T:'W',S:'X',U:'Y',V:'Z'};
function dec(){
  const s=document.getElementById('dec').value;
  const words=s.trim().split(/\s+/).map(w=>{const tk=[];for(const ch of w){if(ch==='•'||ch==='.'||ch==='·'){if(tk.length)tk[tk.length-1].d=true;}else tk.push({g:ch,d:false});}return tk;});
  document.getElementById('decOut').textContent=words.map(w=>w.map(t=>{const L=S2L[t.g];if(!L)return '?';
    if(!t.d)return L; return XDOT[L]||String.fromCharCode(L.charCodeAt(0)+9);}).join('')).join(' ');
}
document.getElementById('dec').addEventListener('input',dec);
document.querySelectorAll('button[data-g]').forEach(b=>b.addEventListener('click',()=>{const e=document.getElementById('dec');e.value+=b.dataset.g;dec();}));
document.getElementById('decClr').addEventListener('click',()=>{document.getElementById('dec').value='';dec();});
dec();
drawCols(); pick('4.8');
</script>
</body>
</html>
'''
out = (HTML.replace('__DATA__', json.dumps(T, ensure_ascii=False))
       .replace('__NREAD__', str(n['read'])).replace('__NGLYPHS__', str(n['glyphs']))
       .replace('__NMISSED__', str(n['missed'])).replace('__NBETTER__', str(better)))
open(os.path.join(HERE, '..', 'index.html'), 'w').write(out)
print('wrote index.html', n, 'better-or-equal', better)
