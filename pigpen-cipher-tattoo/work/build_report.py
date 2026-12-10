"""Write ../index.html from transcription.json (run make_transcription.py first)."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(HERE, 'transcription.json')))

HTML = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pigpen cipher tattoo (r/codes) – partial decipherment</title>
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
.status{display:inline-block;background:var(--warn-soft);color:var(--warn);border:1px solid var(--warn);border-radius:6px;padding:6px 10px;font-weight:600;margin:10px 0 0}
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
.reading{font:600 18px/1.9 var(--mono);background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 16px}
.reading .ln{display:flex;gap:4px 14px;flex-wrap:wrap;align-items:baseline}
.reading .ln b{font:500 12px var(--mono);color:var(--muted);width:44px}
.w{cursor:pointer;border-radius:4px;padding:0 3px}
.w.high{color:var(--good)} .w.mid{color:var(--hl)} .w.low{color:var(--muted);font-weight:400}
.w:hover,.w.sel{background:var(--hl-soft)}
.legend{display:flex;gap:16px;flex-wrap:wrap;font-size:13px;margin:6px 0}
.legend span::before{content:"";display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px;vertical-align:-1px;background:currentColor}
.controls{display:flex;gap:14px;flex-wrap:wrap;align-items:center;margin:8px 0;font-size:14px}
.controls label{display:flex;gap:5px;align-items:center;cursor:pointer}
button{font:13px/1 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;padding:6px 10px;border-radius:6px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer}
button:hover,button.on{border-color:var(--accent);color:var(--accent)}
.strip{border:1px solid var(--line);border-radius:8px;overflow:hidden;background:#fff;margin:6px 0}
.strip svg{display:block;width:100%;height:auto}
.det{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);gap:16px;align-items:start;margin-top:10px}
@media (max-width:900px){.det{grid-template-columns:1fr}}
.det .zoom svg{width:100%;height:auto;border:1px solid var(--line);border-radius:8px;background:#fff;display:block;margin-bottom:6px}
.info h4{margin:0 0 4px;font:600 18px/1.35 var(--mono)}
.info .lbl{font-size:11.5px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);margin-top:10px}
.conf{display:inline-block;font-size:11.5px;font-weight:600;border-radius:5px;padding:1px 7px;border:1px solid}
.conf.high{color:var(--good);border-color:var(--good);background:var(--good-soft)}
.conf.mid{color:var(--hl);border-color:var(--hl);background:var(--hl-soft)}
.conf.low{color:var(--warn);border-color:var(--warn);background:var(--warn-soft)}
textarea,input[type=text]{font:14px/1.4 var(--mono);padding:7px 9px;border:1px solid var(--line);border-radius:8px;background:var(--panel);color:var(--ink);width:100%}
textarea{min-height:70px;resize:vertical}
.out{font:15px/1.45 var(--mono);min-height:40px;padding:8px 10px;border:1px dashed var(--line);border-radius:8px;background:var(--soft);white-space:pre-wrap;word-break:break-word}
.pig{background:#fff;border:1px solid var(--line);border-radius:8px;padding:8px;overflow-x:auto}
.pig svg{display:block}
.keyt{display:grid;grid-template-columns:repeat(13,minmax(0,1fr));gap:6px}
@media (max-width:800px){.keyt{grid-template-columns:repeat(7,minmax(0,1fr))}}
.keyt div{background:var(--panel);border:1px solid var(--line);border-radius:8px;text-align:center;padding:6px 2px;cursor:pointer}
.keyt div:hover{border-color:var(--accent)}
.keyt b{display:block;font:600 14px var(--mono)}
.keyt small{display:block;font:12px var(--mono);color:var(--muted)}
.ink{stroke:#1f2328} @media (prefers-color-scheme: dark){.ink{stroke:#e6e8ea}}
.keyt svg,.pig svg{color:var(--ink)}
</style>
</head>
<body>
<header>
<h1>Pigpen cipher tattoo<span class="sub">r/codes post <a href="https://www.reddit.com/r/codes/comments/1ygzzx1/pigpen_cipher_tattoo_can_someone_decode_it/">“Pigpen cipher tattoo – can someone decode it?”</a> by <b>u/PresentAntelope2570</b>, 9 Dec 2026 (one blurry phone photo; no other context)</span></h1>
<div class="status">Partly read. Standard pigpen in a mirror-image photo; the text is French and line 4 ends “… JE NE REGRETTE RIEN”.</div>
</header>
<nav><div class="in">
<a href="#summary">Summary</a><a href="#reading">Reading</a><a href="#viz">Visualizer</a><a href="#proof">Line-4 check</a>
<a href="#orient">Orientation</a><a href="#method">Method</a><a href="#table">Transcription</a><a href="#key">Key</a><a href="#tools">Encoder / decoder</a><a href="#open">Open questions</a><a href="#files">Files</a>
</div></nav>
<main>

<section id="summary">
<h2>Summary</h2>
<div class="cards">
<div class="card"><b class="k">Cipher</b>The <b>standard pigpen key</b> (A–I in a #-grid, J–R the same with a dot, S–V in an X, W–Z the same with a dot). The artist draws the dots as short dashes. The letters touch, so neighbours share strokes.</div>
<div class="card"><b class="k">Orientation</b>The photo is a <b>mirror image</b>, which is common with front cameras and photos taken in a mirror. Commas sit before words, and no language reads until the picture is flipped left–right. After flipping, the four lines read left→right, top→bottom.</div>
<div class="card"><b class="k">Language</b><b>French.</b> Word 4.8 can only be <code>REGRETTE</code>: no other word in the 50k-word frequency lists of 13 languages fits its stroke pattern. Line 4 ends with the famous phrase <i>Je ne regrette rien</i> (“I regret nothing”).</div>
<div class="card"><b class="k">How much is read</b>Line 4 is read from <code>ET</code> onward, and parts of lines 2–3 are read (<code>LARGE</code>, <code>ET</code>, <code>SE LASSE</code>). The far ends of lines 1–2 are too defocused to read letter by letter. Some clearly drawn words still have no French reading, such as <code>OVE</code> (twice).</div>
</div>
</section>

<section id="reading">
<h2>Current reading</h2>
<p class="small muted">Read in the mirrored photo with the standard key. Click a word to open it in the visualizer below. Lowercase words are stroke-level guesses only: each glyph is the best-fitting pigpen shape, and no French word fits the whole group.</p>
<div class="legend"><span style="color:var(--good)">high: best fit and French in context</span><span style="color:var(--hl)">mid: strokes clear, dot or shared stroke leaves 2–3 readings</span><span style="color:var(--muted)">low: stroke guess</span></div>
<div class="reading" id="readingBox"></div>
<div class="goodbox"><b>Firm result:</b> “… <b>ET EN</b> U?E <b>PAR</b>(?) <b>JE NE REGRETTE RIEN</b>”. In the fitted rendering below, every stroke of the last four words matches the photo. <b>Partly read:</b> line 3 “LAS CE … ET OVE … SE LASSE …” and line 2 “EN … , LARGE OVE …”.</div>
</section>

<section id="viz">
<h2>Visualizer</h2>
<p class="small muted">Each line has been straightened along its curve and mirrored into reading orientation. Boxes are the word segments. The overlay is the chosen reading, rendered in standard pigpen at the position, size and slant fitted to the photo. Click a box for a 4× view and the alternatives.</p>
<div class="controls">
<label><input type="radio" name="bg" value="m_g" checked> photo</label>
<label><input type="radio" name="bg" value="m16_"> deconvolved (Richardson–Lucy, r=16)</label>
<label><input type="checkbox" id="ov" checked> overlay fitted glyphs</label>
<label><input type="checkbox" id="bxs" checked> word boxes</label>
<label><input type="checkbox" id="unm"> show as photographed (un-mirror)</label>
</div>
<div id="strips"></div>
<div class="det">
<div class="zoom" id="zoom"></div>
<div class="info panel" id="info"><p class="muted">Click a word.</p></div>
</div>
</section>

<section id="proof">
<h2>Line-4 check: photo vs. fitted standard pigpen</h2>
<figure><img src="img/proof_line4.png" alt="line 4 photo, deconvolved, and fitted pigpen rendering">
<figcaption>Top: photo strip of line 4, mirrored. Middle: deconvolved. Bottom: the reading drawn in the standard key, with each word's box, slant and stroke width fitted to the photo by Nelder–Mead on blurred-image correlation. <code>U?E</code> is drawn as U-H-E, the shapes actually seen. <code>PAR</code> is drawn without the P dot, which the photo does not show clearly.</figcaption></figure>
<table>
<tr><th>Word</th><th>Reading</th><th>Fit r</th><th>Best rivals (fit r)</th></tr>
<tr><td>4.6</td><td><b>JE</b></td><td class="n">0.912</td><td>AN 0.905 · AM 0.905 · AD 0.902 — same strokes, differ only in the dashes</td></tr>
<tr><td>4.7</td><td><b>NE</b></td><td class="n">0.927</td><td>ME 0.898 · EN 0.893 · DE 0.871</td></tr>
<tr><td>4.8</td><td><b>REGRETTE</b></td><td class="n">0.844</td><td>REGRESSE 0.822 · DEGRETTE 0.814 · REGRETTI 0.805 · REGRETTA 0.786</td></tr>
<tr><td>4.9</td><td><b>RIEN</b></td><td class="n">0.903</td><td>IREN 0.889 · RIME 0.880 · RIDE 0.877</td></tr>
<tr><td>4.4</td><td>U?E</td><td class="n">0.879</td><td>UIE 0.879 · URE 0.854 · YIE 0.853 · <b>VIE 0.818</b> · UNE 0.749</td></tr>
<tr><td>4.5</td><td>PAR / GAR</td><td class="n">0.857</td><td>GAR 0.857 · PAR 0.834 · GAT 0.834 · CAR 0.806</td></tr>
</table>
<p class="small muted">The dashes (dots) are weak evidence, because one blurred dash changes the correlation by only about 0.005–0.03. The reading rests on the stroke shapes. Stroke for stroke, <code>⌟□ □□ ⌜□⌝⌜□>>□ ⌜⌜□□</code> is exactly <i>je ne regrette rien</i>.</p>
</section>

<section id="orient">
<h2>Orientation: the photo is mirrored</h2>
<figure><img src="img/band.jpg" alt="tattoo band as photographed"><figcaption>As photographed: crop of the original 3120×4160 photo, rotated 56° so the lines run horizontally.</figcaption></figure>
<figure><img src="img/band_mirror.jpg" alt="tattoo band mirrored"><figcaption>Mirrored left–right: reading orientation. The commas in line 2 now follow words, and line 4 ends ⌜□⌝⌜□>>□ (REGRETTE) ⌜⌜□□ (RIEN).</figcaption></figure>
<p>Pigpen glyphs are not symmetric, so a mirrored photo swaps letters (A↔C, D↔F, G↔I, J↔L, M↔O, P↔R, T↔U, X↔Y) and reverses each line. Read unmirrored, the text is a string of non-words in every language tested. Read mirrored, it is French.</p>
</section>

<section id="method">
<h2>Method</h2>
<ol>
<li><b>Geometry.</b> The tattoo runs around a curved torso, and the far end of each line is out of focus. I cropped the text, rotated it 56°, and straightened each of the four lines by resampling along a hand-placed centreline (<code>work/dewarp.py</code>). Every strip then shares one 2840×150 frame and is mirrored.</li>
<li><b>Sharpening.</b> Richardson–Lucy deconvolution with a disk point-spread function (radius 16 px, 60 iterations; <code>work/rl.py</code>). It recovers the stroke corners and many of the dashes in the near half. Larger radii (22, 28) did not rescue the far end.</li>
<li><b>Reading by synthesis.</b> <code>work/synth.py</code> draws any candidate pigpen word into a box (x-range, top, bottom, slant, stroke width), blurs it with the same disk, and scores the Pearson correlation with the photo. <code>work/fitword.py</code> fits the box by Nelder–Mead. <code>work/shapes.py</code> searches the 13 distinct shapes (9 grid + 4 X, dots ignored) for 1–8 glyphs per word, from several starting points (<code>shapes16.txt</code>).</li>
<li><b>Dictionary scoring.</b> <code>work/dictscore.py</code> turns each fitted word box into linear stroke features and scores every word of matching length from the hermitdave 50k frequency lists in 13 languages (<code>dict16_view.txt</code>). <code>work/cand.py</code> re-fits the geometry for a hand-picked list of candidates (the numbers above).</li>
<li><b>Language.</b> <code>work/langtest.py</code> turns the shape string of each confident word into a regular expression, allowing every letter the strokes permit (dot or no dot, shared strokes). The 8-glyph word 4.8 matches only French <code>REGRETTE</code>, and the neighbouring 4.6/4.7/4.9 then fall into place as <code>JE NE … RIEN</code>.</li>
</ol>
<div class="warnbox"><b>Shared strokes.</b> Touching glyphs merge: <code>□□</code> could be read as <code>□⊐</code>, <code>⊔□</code> as <code>⌞□</code>, and <code>⊓□</code> as <code>⌜□</code>. In the search such pairs score identically, so the reading uses the French context to choose. That is also why the stroke-guess letters in lines 1–3 should not be taken literally.</div>
</section>

<section id="table">
<h2>Transcription</h2>
<p class="small muted">Glyph notation (mirrored, as read): ⌟ ⊔ ⌞ / ⊐ □ ⊏ / ⌝ ⊓ ⌜ = A–I, with “•” (a dash in the tattoo) = J–R; V &gt; &lt; Λ = S T U V, with “•” = W X Y Z. Fit r = correlation of the fitted rendering with the photo strip.</p>
<div style="overflow-x:auto"><table id="ttab"><tr><th>Word</th><th>Reading</th><th>Conf.</th><th>Alternatives</th><th>Glyphs / note</th><th>Fit r</th></tr></table></div>
</section>

<section id="key">
<h2>Key (standard pigpen)</h2>
<p class="small muted">Dotted letters are shown with a short dash, as the tattoo draws them. Click a letter to add it to the encoder.</p>
<div class="keyt" id="keyt"></div>
</section>

<section id="tools">
<h2>Encoder / decoder</h2>
<div class="panel">
<h3 style="margin-top:0">Encode text → pigpen</h3>
<input type="text" id="enc" value="JE NE REGRETTE RIEN">
<div class="controls">
<label><input type="checkbox" id="encMir"> mirror (as in the photo)</label>
<label><input type="checkbox" id="encDot"> round dots instead of dashes</label>
<label><input type="checkbox" id="encTouch" checked> letters touch (tattoo style)</label>
</div>
<div class="pig" id="encOut"></div>
</div>
<div class="panel">
<h3 style="margin-top:0">Decode glyph notation → text</h3>
<p class="small muted">Type glyphs in the notation of the transcription table: <code>⌟ ⊔ ⌞ ⊐ □ ⊏ ⌝ ⊓ ⌜ V &gt; &lt; Λ</code>, followed by <code>•</code> (or <code>.</code>) for a dot or dash. Spaces separate words. ASCII stand-ins work too: <code>v &gt; &lt; ^</code>. Tick “mirrored input” to decode glyphs copied from the un-mirrored photo.</p>
<div class="controls"><button data-g="⌟">⌟</button><button data-g="⊔">⊔</button><button data-g="⌞">⌞</button><button data-g="⊐">⊐</button><button data-g="□">□</button><button data-g="⊏">⊏</button><button data-g="⌝">⌝</button><button data-g="⊓">⊓</button><button data-g="⌜">⌜</button><button data-g="V">V</button><button data-g="&gt;">&gt;</button><button data-g="&lt;">&lt;</button><button data-g="Λ">Λ</button><button data-g="•">•</button><button data-g=" ">space</button><button id="decClr">clear</button>
<label><input type="checkbox" id="decMir"> mirrored input</label></div>
<input type="text" id="dec" value="⌟•□ □•□ ⌜•□⌝⌜•□>>□ ⌜•⌜□□•">
<div class="out" id="decOut"></div>
</div>
</section>

<section id="open">
<h2>Open questions</h2>
<ul>
<li><b><code>OVE</code> twice</b> (2.4, 3.5): ⊏• Λ □ is clearly drawn both times, but <i>ove</i> is not ordinary French. The nearest French word, <code>OSE</code> (“dare”), would need V (∨) where the photo shows Λ. Elsewhere the tattoo uses ∨ for S correctly (3.7 SE, 3.8 LASSE).</li>
<li><b>4.4</b> reads U-H-E (◁⊓□). With 4.3 it would make <i>et en vie</i> / <i>et envie</i> if the first glyph were Λ (V) rather than &lt;. Line 2 does seem to have an ENVIE with a proper Λ (2.2 “T’ENVIE?”, one extra glyph). So 4.4 may be a slip by the tattoo artist or the designer, or the reading may be wrong.</li>
<li><b>3.6</b> uses only X-shapes (&gt; Λ V &lt; &gt;), so it can only spell letters S–Z. No French word fits.</li>
<li><b>Line 1</b> and the right half of line 2 are a wide, soft blur in the only photo. Their stroke guesses are not reliable enough to spell words.</li>
<li>A sharper, unmirrored photo of the tattoo, or the source text from the owner, would settle all of these. The post has no comments besides the AutoModerator notice.</li>
</ul>
</section>

<section id="files">
<h2>Files</h2>
<table>
<tr><td><code>source/photo.jpeg</code></td><td>the posted photo (i.redd.it/r5m9hjrcfl6i1.jpeg); <code>source/reddit_post.json</code> post metadata</td></tr>
<tr><td><code>work/pipeline.py</code></td><td>photo → rotated band → deconvolution → dewarped, mirrored strips <code>img/m_g{1-4}.png</code>, <code>img/m16_{1-4}.png</code></td></tr>
<tr><td><code>work/synth.py</code>, <code>fitword.py</code></td><td>pigpen renderer, correlation score, geometry fit</td></tr>
<tr><td><code>work/shapes.py</code> → <code>shapes16.txt/json</code></td><td>shape-level reading of every word, with per-glyph rivals and dot evidence</td></tr>
<tr><td><code>work/dictscore.py</code> → <code>dict16_view.txt</code></td><td>dictionary scoring, 13 languages (set <code>WORDLISTS</code> to a folder of hermitdave <code>xx.txt</code> lists)</td></tr>
<tr><td><code>work/cand.py</code>, <code>regex.py</code>, <code>langtest.py</code>, <code>xwords.py</code></td><td>candidate fitting, pattern search, language test, X-only words</td></tr>
<tr><td><code>work/words.json</code></td><td>word segments (line, x-range in the strip frame)</td></tr>
<tr><td><code>work/make_transcription.py</code> → <code>transcription.json</code>, <code>img/proof_line4.png</code></td><td>chosen readings, fitted, with confidence and notes</td></tr>
<tr><td><code>work/build_report.py</code></td><td>writes this page</td></tr>
<tr><td><code>work/zoom.py</code></td><td>labelled zoom of any strip range (photo over deconvolved)</td></tr>
</table>
</section>
</main>

<script>
const T = __DATA__;
const GRID={A:'rb',B:'lrb',C:'lb',D:'trb',E:'trbl',F:'tlb',G:'tr',H:'tlr',I:'tl'};
'JKLMNOPQR'.split('').forEach((c,i)=>GRID[c]=GRID['ABCDEFGHI'[i]]);
const XS={S:'v',T:'>',U:'<',V:'^',W:'v',X:'>',Y:'<',Z:'^'};
const DOT=new Set('JKLMNOPQRWXYZ'.split(''));
const SYM={A:'⌟',B:'⊔',C:'⌞',D:'⊐',E:'□',F:'⊏',G:'⌝',H:'⊓',I:'⌜',S:'V',T:'>',U:'<',V:'Λ'};
const LET2SYM=c=>{const b=DOT.has(c)?String.fromCharCode(c.charCodeAt(0)-(c<'W'?9:4)):c;return (SYM[b]||c)+(DOT.has(c)?'•':'')};

// polyline segments for one word in a box, same geometry as work/synth.py
function glyphSegs(word,g,opt={}){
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
function segsSVG(segs,sw,cls,col){
  return segs.map(s=>s.dot?`<circle cx="${s.dot[0].toFixed(1)}" cy="${s.dot[1].toFixed(1)}" r="${(sw*.8).toFixed(1)}" fill="${col||'currentColor'}"/>`
    :`<polyline points="${s.map(p=>p[0].toFixed(1)+','+p[1].toFixed(1)).join(' ')}" fill="none" stroke="${col||'currentColor'}" stroke-width="${sw}" stroke-linejoin="round" stroke-linecap="square"${cls?` class="${cls}"`:''}/>`).join('');
}
const COL={high:'#2f9e5b',mid:'#257de0',low:'#d08a12'};
let bg='m_g', ov=true, bxs=true, unm=false, sel=null;
function stripSVG(k,x0=0,x1=2840,big=false){
  const ws=T.filter(w=>w.line===k);
  const tr=unm?`transform="translate(2840,0) scale(-1,1)"`:'';
  let s=`<svg viewBox="${x0} 0 ${x1-x0} 150" xmlns="http://www.w3.org/2000/svg"><g ${tr}><image href="img/${bg}${k}.png" x="0" y="0" width="2840" height="150"/>`;
  if(ov) ws.forEach(w=>{s+=`<g opacity="${big?.55:.6}">`+segsSVG(glyphSegs(w.render,w.geo),big?4:6,'',COL[w.conf])+'</g>';});
  if(bxs&&!big) ws.forEach(w=>{s+=`<rect data-k="${w.key}" x="${w.xa-8}" y="8" width="${w.xb-w.xa+16}" height="134" rx="6" fill="${sel===w.key?'rgba(37,125,224,.18)':'transparent'}" stroke="${COL[w.conf]}" stroke-width="${sel===w.key?5:2.5}" stroke-dasharray="${w.conf==='low'?'10 6':''}" style="cursor:pointer"/>`;});
  s+='</g>';
  if(!big){ ws.forEach(w=>{const cx=unm?2840-(w.xa+w.xb)/2:(w.xa+w.xb)/2;
    s+=`<text x="${cx}" y="146" font-size="15" text-anchor="middle" fill="#555">${w.key}</text>`;}); }
  return s+'</svg>';
}
function drawStrips(){
  const el=document.getElementById('strips'); let h='';
  for(let k=1;k<=4;k++) h+=`<div class="small muted">Line ${k}</div><div class="strip">${stripSVG(k)}</div>`;
  el.innerHTML=h;
  el.querySelectorAll('rect[data-k]').forEach(r=>r.addEventListener('click',()=>pick(r.dataset.k)));
  if(sel) drawDetail();
}
function drawDetail(){
  const w=T.find(x=>x.key===sel); if(!w) return;
  let a=w.xa-40,b=w.xb+40; if(unm){[a,b]=[2840-b,2840-a];}
  const save=bg; let z='';
  for(const b2 of ['m_g','m16_']){bg=b2; z+=stripSVG(w.line,a,b,true);} bg=save;
  document.getElementById('zoom').innerHTML=z+`<div class="small muted">top: photo · bottom: deconvolved · overlay: fitted reading “${w.render}”</div>`;
  const glyphs=w.render.split('').map(LET2SYM).join(' ');
  document.getElementById('info').innerHTML=`<h4>${w.key} · ${w.text}</h4><span class="conf ${w.conf}">${w.conf}</span>
   <div class="lbl">Glyphs drawn for the fit</div><div class="mono">${glyphs}</div>
   <div class="lbl">Note</div><div>${w.note||'—'}</div>
   <div class="lbl">Alternatives</div><div class="mono">${w.alt||'—'}</div>
   <div class="lbl">Fit</div><div>r = ${w.score.toFixed(3)} · box x ${w.geo.x0.toFixed(0)}–${w.geo.x1.toFixed(0)}, slant ${w.geo.shear.toFixed(2)}</div>`;
  document.querySelectorAll('.w').forEach(e=>e.classList.toggle('sel',e.dataset.k===sel));
}
function pick(k){sel=k;drawStrips();drawDetail();}
document.querySelectorAll('input[name=bg]').forEach(r=>r.addEventListener('change',e=>{bg=e.target.value;drawStrips();}));
document.getElementById('ov').addEventListener('change',e=>{ov=e.target.checked;drawStrips();});
document.getElementById('bxs').addEventListener('change',e=>{bxs=e.target.checked;drawStrips();});
document.getElementById('unm').addEventListener('change',e=>{unm=e.target.checked;drawStrips();});

// reading + table
(function(){
  const r=document.getElementById("readingBox"); let h="";
  const comma={'2.2':',','2.6':','};
  for(let k=1;k<=4;k++){h+=`<div class="ln"><b>line ${k}</b>`;
    T.filter(w=>w.line===k).forEach(w=>{h+=`<span class="w ${w.conf}" data-k="${w.key}" title="${w.key}">${w.text}${comma[w.key]||''}</span>`;});
    h+='</div>';}
  r.innerHTML=h;
  r.querySelectorAll('.w').forEach(e=>e.addEventListener('click',()=>{pick(e.dataset.k);document.getElementById('viz').scrollIntoView();}));
  const t=document.getElementById('ttab');
  T.forEach(w=>{const tr=document.createElement('tr');
    tr.innerHTML=`<td class="mono">${w.key}</td><td class="mono"><b>${w.text}</b></td><td><span class="conf ${w.conf}">${w.conf}</span></td><td class="mono">${w.alt||''}</td><td>${w.note}</td><td class="n">${w.score.toFixed(3)}</td>`;
    tr.style.cursor='pointer'; tr.addEventListener('click',()=>{pick(w.key);document.getElementById('viz').scrollIntoView();});
    t.appendChild(tr);});
})();

// key table
function wordSVG(text,opt={}){
  const cw=34,ch=40,gap=opt.touch?0:12,sw=3.5,pad=6; let x=pad,parts=[];
  const words=text.toUpperCase().replace(/[^A-Z ]/g,'').split(/ +/).filter(Boolean);
  words.forEach(wd=>{const g={x0:x,x1:x+wd.length*(cw+gap)-gap,yt:pad,yb:pad+ch,shear:0};
    if(opt.touch) parts.push(segsSVG(glyphSegs(wd,g,opt),sw));
    else wd.split('').forEach((c,i)=>{const gx={x0:x+i*(cw+gap),x1:x+i*(cw+gap)+cw,yt:pad,yb:pad+ch,shear:0};parts.push(segsSVG(glyphSegs(c,gx,opt),sw));});
    x=g.x1+cw*.9;});
  const W=Math.max(x,60),H=ch+2*pad;
  return `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg"${opt.mir?' style="transform:scaleX(-1)"':''}>${parts.join('')}</svg>`;
}
(function(){
  const k=document.getElementById('keyt');
  'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('').forEach(c=>{const d=document.createElement('div');
    d.innerHTML=`<b>${c}</b>${wordSVG(c,{})}<small>${LET2SYM(c)}</small>`;
    d.addEventListener('click',()=>{const e=document.getElementById('enc');e.value+=c;enc();});k.appendChild(d);});
})();
function enc(){
  const o={mir:document.getElementById('encMir').checked,round:document.getElementById('encDot').checked,touch:document.getElementById('encTouch').checked};
  document.getElementById('encOut').innerHTML=wordSVG(document.getElementById('enc').value,o);
}
['enc','encMir','encDot','encTouch'].forEach(id=>document.getElementById(id).addEventListener('input',enc)); enc();

// decoder
const S2L={'⌟':'A','⊔':'B','⌞':'C','⊐':'D','□':'E','⊏':'F','⌝':'G','⊓':'H','⌜':'I','V':'S','v':'S','∨':'S','>':'T','<':'U','Λ':'V','^':'V','∧':'V'};
const MIR={'⌟':'⌞','⌞':'⌟','⊐':'⊏','⊏':'⊐','⌝':'⌜','⌜':'⌝','>':'<','<':'>'};
function dec(){
  let s=document.getElementById('dec').value; const mir=document.getElementById('decMir').checked;
  // tokenise: glyph + optional dot
  const words=s.trim().split(/\s+/).map(w=>{const tk=[];for(const ch of w){if(ch==='•'||ch==='.'||ch==='·'){if(tk.length)tk[tk.length-1].d=true;}else tk.push({g:ch,d:false});}return tk;});
  const out=(mir?words.reverse().map(w=>w.reverse()):words).map(w=>w.map(t=>{let g=mir?(MIR[t.g]||t.g):t.g;const L=S2L[g];if(!L)return '?';
    if(!t.d)return L; return L<'S'?String.fromCharCode(L.charCodeAt(0)+9):String.fromCharCode(L.charCodeAt(0)+4);}).join('')).join(' ');
  document.getElementById('decOut').textContent=out;
}
document.getElementById('dec').addEventListener('input',dec);
document.getElementById('decMir').addEventListener('change',dec);
document.querySelectorAll('button[data-g]').forEach(b=>b.addEventListener('click',()=>{const e=document.getElementById('dec');e.value+=b.dataset.g;dec();}));
document.getElementById('decClr').addEventListener('click',()=>{document.getElementById('dec').value='';dec();});
dec();
drawStrips(); pick('4.8');
</script>
</body>
</html>
'''
open(os.path.join(HERE, '..', 'index.html'), 'w').write(HTML.replace('__DATA__', json.dumps(T, ensure_ascii=False)))
print('wrote index.html')
