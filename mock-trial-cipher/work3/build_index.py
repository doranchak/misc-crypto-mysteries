#!/opt/homebrew/bin/python3.11
"""Builds ../index.html (the single report page) and reading.txt/json from work3/reading_data.py.
Run work3/make_assets.py first (strips, font renderings, key chart, sprites)."""
import json, os, html, sys, collections, re
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE+'/..'); sys.path.insert(0,HERE)
from reading_data import R, KEY
OLD={d['line']:d for d in json.load(open('reading_lowres.json'))}
T=json.load(open('transcript.json')); AL=T['alphabet']; EV=json.load(open('work2/evidence.json'))
SOL={int(l.split(':')[0]):l.split(':',1)[1].strip() for l in open('solver_decode.txt') if l[:2].strip().isdigit()}
SPR=json.load(open('work3/sprites.json'))
esc=html.escape
conf={3:('high','#d8f0d8'),2:('medium','#fff2c2'),1:('low','#ffd9d2')}
nh,nm,nl=(sum(1 for r in R if r[2]==k) for k in (3,2,1))
def vis(s): return s.replace('\u00a0','⟨nbsp⟩').replace('\u2010','-')
# ---- data files
open('reading.txt','w').write('# Reading of the high-resolution scan (Wingdings 3 key).\n# [ ] = letters supplied by me, (?) = doubtful word, ? = unread word\n'
  +'\n'.join(f'{li:2d}: {t}' for li,t,c,g,n in R)+'\n\n# As typed in Wingdings 3 (slips included; <nbsp> = non-breaking space)\n'
  +'\n'.join(f'{li:2d}: {g.replace(chr(0xa0),"<nbsp>").replace(chr(0x2010),"-")}' for li,t,c,g,n in R)+'\n')
json.dump([dict(line=li,reading=t,confidence=conf[c][0],typed=g,note=n) for li,t,c,g,n in R],open('reading.json','w'),indent=1,ensure_ascii=False)
# ---- running text
RUN=("Pennsylvania Mock Trial is amazing. It is great for students, the teachers, and, and, of course the law[,] lawyers involved. "
 "If you thought [written: through] by breaking this code, you would get insight into the case, you are wrong – but we really appreciate the effort in trying. "
 "Paul and I have been working on the case materials for going on two decades now. "
 "Do you really think we would give an advantage to a team because they got a [w]orkin[g] Wingding f[ont]? "
 "Also, ? ? ? with the[y] said? We love that said? We love that you did this. "
 "We obsess deeply about Mock Trial and west(?) and months with this problem. "
 "From the mountains to the ? ?, from the creeks to(?) to the parks, may may ? ? in your heart.")
# ---- line blocks
blocks=''
for li,txt,c,typed,note in R:
    o=OLD.get(li,{}); first=T['lines'][li-1]
    clean=os.path.exists(f'img/hr/line_{li:02d}_clean.png')
    blocks+=(f'<div class="line" id="l{li}"><div class="ln">line {li} — confidence: <span class="cf" style="background:{conf[c][1]}">{conf[c][0]}</span></div>'
      f'<img src="img/hr/line_{li:02d}.jpg" alt="line {li}, high-resolution scan">'
      +(f'<img src="img/hr/line_{li:02d}_clean.png" alt="line {li}, highlighter removed" title="red channel only: highlighter and marker notes fade">' if clean else '')
      +f'<div class="fontrow"><span class="tag">Wingdings 3 rendering of my transcription:</span><br><img class="fr" src="img/hr/font_{li:02d}.png" alt="font rendering"></div>'
      f'<div class="typed">typed: <code>{esc(vis(typed))}</code></div><div class="rd">{esc(txt)}</div>'
      +(f'<div class="nt">{esc(note)}</div>' if note else '')
      +f'<details><summary>earlier stages of this line</summary><div class="old">'
       f'low-resolution scan: <img class="lowres" src="img/line_{li:02d}.png" alt="old strip"><br>'
       f'close reading of the low-resolution scan: <code>{esc(o.get("reading",""))}</code><br>'
       f'first-pass transcription: <span class="u2">{esc(first["unicode"])}</span><br>'
       f'solver output: <code>{esc(SOL.get(li,""))}</code></div></details></div>')
krows=''.join(f'<tr><td><b>{a}</b></td><td>{esc(b)}</td><td>{esc(c)}</td></tr>' for a,b,c in KEY)
# first-pass glyph classes
cnt=collections.Counter(ch for L in T['lines'] for c in L['chunks'] for ch in c)
tot=sum(v for k,v in cnt.items() if k in AL)
grows=''.join(f'<tr><td class="g">{AL[k]["unicode"]}</td><td><code>{k}</code></td><td>{esc(AL[k]["description"])}</td><td class="n">{cnt[k]}</td><td class="n">{100*cnt[k]/tot:.1f}%</td></tr>' for k in sorted(AL,key=lambda k:-cnt[k]))
def ev(s,label):
    e=EV[s]; return (f'<tr><td>{label}</td><td class="n">{e["real_score"]:.0f}</td><td class="n">{e["null_mean"]:.0f} ± {e["null_sd"]:.0f}</td><td class="n">{e["real_score"]-e["null_mean"]:.0f}</td>'
      f'<td class="n">{100*e["real_vocab"]:.1f}%</td><td class="n">{100*e["null_vocab_mean"]:.1f}% (max {100*e["null_vocab_max"]:.1f}%)</td></tr>')
evrows=ev('none','one letter per glyph class')+ev('R3','⇒ split 3 ways')+ev('R3,A2','⇒ split 3 ways, ▲ split 2 ways')+ev('R3,A2,L2','⇒ ×3, ▲ ×2, ⇐ ×2')
walk=[('6×4 torus, steps 2/2/1/2/2, ↔↕ two cells',9,'−1952','−1973','21'),('6×4 torus, 2/2/1/2/2, ↔↕ mirror',23,'−2032','−2118','86'),('2×13 torus, all 1, ↔↕ mirror',19,'−2007','−2017','11'),('5×5 torus, all 2, ↔↕ two cells',25,'−2163','−2164','2')]
walkrows=''.join(f'<tr><td>{a}</td><td class="n">{b}</td><td class="n">{c}</td><td class="n">{d}</td><td class="n">{e}</td></tr>' for a,b,c,d,e in walk)
THREAD='https://www.reddit.com/r/ciphers/comments/1y3u3zu/need_assistance_with_cipher/'
HIRES='https://www.reddit.com/r/ciphers/comments/1y3u3zu/comment/19tkvzw9luhwj/'
PDFURL='https://pba-documents.azurewebsites.net/api/GetDocument?file-id=402334d4-41c9-4f7a-8644-3c56ba3691d1'
PDFLOCAL='2027RevengeoftheClownsCoda.pdf'
palette=[c for c in 'abcdefghijklmnopqrstuvwxyz']+list('ADFIMPW')+list('.,?"')+['\u00a0']
page=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Arrow &amp; triangle glyph cipher (r/ciphers 1y3u3zu) — Wingdings 3, read</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{{font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;max-width:1180px;margin:24px auto;padding:0 18px;color:#1d1d1f;line-height:1.5}}
h1{{font-size:26px;margin-bottom:4px}} h2{{margin-top:36px;border-bottom:2px solid #ddd;padding-bottom:4px}} h3{{margin-top:22px}}
.sub{{color:#555;margin-top:0}} .status{{background:#e8f5e9;border:1px solid #7cbf86;border-radius:8px;padding:12px 16px;margin:16px 0}}
.warnb{{background:#fff4e5;border:1px solid #f0b866;border-radius:8px;padding:10px 14px;margin:14px 0}}
table{{border-collapse:collapse;font-size:14px;margin:10px 0}} td,th{{border:1px solid #ddd;padding:4px 8px;vertical-align:top}} th{{background:#f3f3f3;text-align:left}}
td.n{{text-align:right;font-variant-numeric:tabular-nums}} td.g{{font-size:22px;text-align:center;min-width:40px}}
.line{{margin:16px 0;padding:8px;border:1px solid #e3e3e3;border-radius:6px;background:#fafafa}} .line>img{{width:100%;border:1px solid #ddd;background:#fff;display:block;margin-bottom:3px}}
.fontrow{{background:#fff;border:1px solid #ddd;padding:2px 6px;overflow-x:auto}} .fontrow img.fr{{height:40px}} .tag{{font-size:11px;color:#888}}
.ln{{font-size:12px;color:#666}} .cf{{padding:1px 6px;border-radius:4px;color:#222}}
.typed{{font-size:13px;color:#444;margin-top:4px}} .rd{{font-family:Menlo,monospace;font-size:16px;font-weight:600;color:#7a1f1f;margin-top:2px}} .nt{{font-size:13px;color:#555;margin-top:2px}}
.old{{font-size:13px;color:#555;margin:4px 0 0 14px}} .old img.lowres{{width:100%;max-width:900px;border:1px solid #ddd}} .u2{{font-size:17px}} details{{margin:6px 0}} summary{{cursor:pointer;font-size:13px;color:#555}} details.big>summary{{font-size:15px;font-weight:600;color:#1d1d1f}}
pre{{background:#f6f6f6;padding:12px;overflow:auto;font-size:14px;line-height:1.45}} code{{background:#f2f2f2;padding:0 3px;border-radius:3px}}
img.full{{max-width:100%;border:1px solid #ccc}} .pair{{display:flex;gap:14px;flex-wrap:wrap;align-items:flex-start}} .pair figure{{margin:0;flex:1 1 380px}} figcaption{{font-size:13px;color:#555}}
#enc textarea{{width:100%;height:70px;font-size:15px}} #encout,#decglyphs{{min-height:60px;background:#fff;border:1px solid #ccc;padding:6px;line-height:56px;word-break:break-word}}
#encout img,#decglyphs img{{height:40px;vertical-align:middle;margin:0 1px}} .gap{{display:inline-block;width:18px}}
#pal button{{margin:2px;padding:2px;background:#fff;border:1px solid #bbb;border-radius:4px;cursor:pointer;min-width:42px;height:56px;vertical-align:top}} #pal button img{{height:36px}} #pal button span{{display:block;font-size:10px;color:#a00}}
#decout{{font-family:Menlo,monospace;font-size:16px;background:#fff;border:1px solid #ccc;padding:6px;min-height:24px;white-space:pre-wrap}}
</style></head><body>
<h1>Arrow &amp; triangle glyph cipher — it is Wingdings 3</h1>
<p class="sub">Source: Reddit r/ciphers, <a href="{THREAD}">“Need assistance with cipher”</a>, posted by u/Tinman886. High-resolution colour scan (“Exhibit 17”, page 91 of a mock-trial case packet) posted in the same thread by <b>u/Latter-Milk719</b>: <a href="{HIRES}">{HIRES}</a>. The case packet is the 2027 Pennsylvania Statewide High School Mock Trial Competition problem, <i>Commonwealth of Pennsylvania v. Tatum Fey</i> (Young Lawyers Division of the Pennsylvania Bar Association): <a href="{PDFURL}">original PDF</a>, <a href="{PDFLOCAL}#page=91">local copy</a> (Exhibit 17 is page 91). In the case, Exhibit 17 is pages from a logbook whose handwriting an expert attributes to the character Joe Brunson (stipulations 23–24, page 17).</p>
<div class="status"><b>Status: read, except for a few words.</b> The message was typed in the <b>Wingdings 3</b> font, a symbol font in which every letter is an arrow or a triangle, and copied out by hand. The font's own character map is the key; no other cipher layer is involved. With the new scan, {nh} of 26 lines read with high confidence, {nm} medium, {nl} low. The black bars on the old scan are orange highlighter, and the text under them is now readable.
<p style="margin:8px 0 0">The message is a joke from the people who write the Pennsylvania mock-trial case, addressed to whoever decodes it: breaking the code gives no insight into the case, but they love that you did it.</p></div>

<h2>1. Reading</h2>
<pre>{esc(chr(10).join(f"{li:2d}  {t}" for li,t,c,g,n in R))}</pre>
<p><code>[ ]</code> = letters I supplied where the drawing differs (the copier's slips), <code>(?)</code> = doubtful word, <code>?</code> = word I cannot read.</p>
<div class="warnb">{esc(RUN)}</div>
<p>Still unread: three words in line 18, two words at the end of line 24 and two in line 26. These are listed in section 7.</p>
<p>Downloads: <a href="reading.txt">reading.txt</a>, <a href="reading.json">reading.json</a> (reading, the characters as typed, a note per line).</p>

<h2>2. Key: the Wingdings 3 character map</h2>
<p>Every glyph on the page is a character of Microsoft’s Wingdings 3 font. Lowercase letters give the arrows and triangles that make up almost all of the text:</p>
<p><img class="full" src="img/wingdings3_key.png" alt="Wingdings 3 glyphs for a–z, A–Z and punctuation"></p>
<p>The chart is rendered from the font file. The last row is the punctuation that occurs on the page, plus the non-breaking space; the hyphen, the exclamation mark and the apostrophe are shown only for comparison.</p>
<table><tr><th>letters</th><th>Wingdings 3 glyph</th><th>how this writer draws it</th></tr>{krows}</table>
<p><b>Why the old key had “three variants” of ⇒ and “two” of ⇐:</b> a, c and e are three outline right-pointing arrows that differ only in a drop shadow, and b and d are two outline left-pointing arrows. The writer draws them all as plain ⇒ / ⇐, so they cannot be told apart. In my earlier work this showed up as one glyph class standing for A, C and E. The real alphabet order also explains the system I had noticed (A–F double arrows, G–I thin arrows, K–M diagonals, N–O double-headed, P–Z triangles): that is simply the layout of the font.</p>
<p><b>Copying slips.</b> The open triangles r △, s ▽, v ◁ and w ▷ differ only by rotation, and the writer often turns them the wrong way: “sorkin” for workin(g), “becuwe”, “alwo” for also, “hare” and “lore” for have and love, “tsial”, “creekr”, “parkr”. The filled t ◀ is drawn in every orientation. Some letters are left out (“mouains”, “becuse”). “Foe” for “for” is a typing slip (e is next to r on the keyboard).</p>
<p><b>Non-breaking space.</b> A thin down arrow with a filled head appears only after “.” or “?” (lines 18, 19 twice, 20, 21, 23). That matches Wingdings 3 character A0, the non-breaking space, which typically gets typed as the first of two spaces after a sentence. The font’s “$” is a very similar arrow, but makes no sense there.</p>

<h2>3. The images</h2>
<div class="pair">
<figure><img class="full" src="higher-resolution.webp" alt="high-resolution colour scan"><figcaption>New: high-resolution colour scan, posted by u/Latter-Milk719 (<a href="{HIRES}">comment</a>). 1700×2200; the text block is about 1130 px wide, roughly twice the old scan. The ink is blue, the highlighter orange and the notes brown, so the red channel alone removes most of the highlighter.</figcaption></figure>
<figure><img class="full" src="original.png" alt="original low-resolution scan"><figcaption>Original post (u/Tinman886): 600×961 greyscale halftone. The highlighter turned into black bars in this copy.</figcaption></figure>
</div>
<p><b>Handwritten additions (not cipher text):</b> “WHERE DID THIS $$ GO?!?”, “???”, “MORE MISSING $$$”, “!!!!”, “DOES NOT ADD UP!!”, “SKIMMING?”, “CAN I EVER TRUST T?”, several “?” marks, and orange highlighter over parts of lines 4, 14, 20 and 26. They belong to the fictional case (a character marking up a page they think is about money) and have nothing to do with the decoded text.</p>

<h2>4. How far to trust the reading</h2>
<ul>
<li><b>The key is certain.</b> It is the Wingdings 3 character map, not something I fitted. Every glyph class I had found matches a font character, including the four I could not place before: the open loop starting PENNSYLVANIA and PAUL (capital P, ↻), the bracket ⊔ (capital W), the corner arrow ┐↓ (“?”) and the double arrow ⇉ (capital I).</li>
<li><b>Inferred, not seen:</b> which of a/c/e each ⇒ is, and which of b/d each ⇐ is. They are chosen from the word.</li>
<li><b>The writer’s slips are frequent</b> (see the key section), so a doubtful word cannot always be settled by spelling. The reading shows the intended word, the “typed” row shows what is drawn, and the font rendering under each strip lets you compare glyph by glyph.</li>
<li>Lines 18, 24 (end) and 26 (middle) contain words that fit the glyphs but make no sense, or fit nothing. I list candidates instead of guessing.</li>
</ul>

<h2>5. Line by line</h2>
<p>For each line: the strip from the high-resolution scan; for lines under highlighter or marker, the same strip with only the red channel (highlighter fades, blue ink stays dark); my transcription rendered in the real Wingdings 3 font; the characters as typed (<code>⟨nbsp⟩</code> = non-breaking space); the reading; notes. “Earlier stages” shows the old low-resolution strip and my earlier readings.</p>
{blocks}

<h2>6. Encoder / decoder</h2>
<div id="enc"><p><b>Encode:</b> type text; it is shown in Wingdings 3 (case matters: capitals are different glyphs).</p>
<textarea id="encin">Pennsylvania mock trial is amazing. It is great for students</textarea>
<div id="encout"></div></div>
<p style="margin-top:18px"><b>Decode:</b> click the glyphs you see on the page (lowercase letters, the capitals that occur, punctuation, non-breaking space).</p>
<div id="pal"></div>
<p><button onclick="dec.push(' ');draw()">space</button> <button onclick="dec.pop();draw()">⌫ undo</button> <button onclick="dec.length=0;draw()">clear</button></p>
<div id="decglyphs"></div><div id="decout"></div>

<h2>7. Still open</h2>
<ul>
<li><b>Line 18:</b> ↘⇒◀⇒⇐ ⇒⇐⇐ → between “Also,” and “With”. The glyph families allow MATED/METED, ADD/EBB, G; no sensible phrase found.</li>
<li><b>Line 19:</b> the sense of “with the[y] said? We love that said? We love that you did this.”</li>
<li><b>Line 22:</b> drawn WEST (or REST/VAST/VERY with a turned triangle).</li>
<li><b>Line 24:</b> after “to the”: a squarish clockwise loop (capital P, or “@”), o, g, r, then →.</li>
<li><b>Line 26:</b> “may may ⊔↓▽⇒ ▷⇒⇐⇒ in your heart”: drawn W-i-s-e w-a-d-e.</li>
<li><b>Who wrote it (checked against the <a href="{PDFURL}">case packet</a>):</b> “Paul” is Paul W. Kaufman. The title page credits the case to “Jon Grode, Paul Kaufman, and the Mock Trial Executive Committee”, and page 3 says Grode and Kaufman have co-written the Pennsylvania problems since 2011, with Grode also adapting or writing the 2007–2010 problems. “Paul and I … going on two decades” fits Grode (2007–2027), so the writer is probably Jon Grode; the message itself is not signed.</li>
</ul>

<h2>8. How it was found</h2>
<h3>8.1 First pass: transcription and a failed attack</h3>
<p>I segmented the low-resolution page, transcribed 543 glyphs in 24 classes by eye and ran a substitution solver that scored text <i>without</i> word breaks. Only 7% of its output fell into common words, and one class (⇒) made up 22% of all glyphs, too many for a single English letter.</p>
<details class="big"><summary>First-pass glyph classes</summary>
<table><tr><th>glyph</th><th>code</th><th>description</th><th>count</th><th>share</th></tr>{grows}</table>
<p><a href="transcript.json">transcript.json</a>, <a href="transcript.txt">transcript.txt</a>, <a href="transcript_unicode.txt">transcript_unicode.txt</a>.</p></details>
<h3>8.2 Word-aware scoring and hidden sub-classes</h3>
<p>Treating gaps as word breaks and scoring with a word-aware 4-gram model put a plain substitution ~270 log-units above shuffled controls. Splitting ⇒ into three hidden letters (A, E, C) and ▲ into two (T, Y) helped beyond what controls gained. In hindsight these were the font’s a/c/e outline arrows and the turned t/y triangles.</p>
<table><tr><th>model</th><th>score</th><th>shuffled controls</th><th>gap</th><th>dictionary letters, real</th><th>…controls</th></tr>{evrows}</table>
<h3>8.3 Arrows as grid movements: ruled out</h3>
<p>576 movement models (direction from the glyph, step size from the style, several grid layouts) scored at most 86 log-units above their own shuffled controls, against ~270 for one letter per glyph. Examples:</p>
<table><tr><th>hypothesis</th><th>cells used</th><th>real</th><th>control mean</th><th>gap</th></tr>{walkrows}</table>
<h3>8.4 Close reading of the low-resolution scan</h3>
<p>Reading every line at high zoom turned the solver output into most of lines 1–16 and 21–23 (<a href="reading_lowres.txt">reading_lowres.txt</a>). Lines 17–20 and 24–26, three blacked-out stretches and the glyphs ↴ ↱ ⊔ ◯ stayed open.</p>
<h3>8.5 High-resolution scan and Wingdings 3 (this round)</h3>
<ul>
<li>Colour separation: in the red channel the orange highlighter is almost white and the blue ink stays dark, so the old “black bars” became readable (THAT YOU in line 20, OF in line 4, the words in line 26). A “blue minus red” map showed that no glyphs lie under the brown marker notes.</li>
<li>Line 17 read “… Wingding f?”. Arrows and triangles are exactly what the Wingdings 3 font contains, so I rendered its character map from the font file. Lowercase f g h i = ← → ↑ ↓, k l m = ↗ ↙ ↘, n o = ↔ ↕, p–z = triangles: the key I had built up by hand, letter for letter.</li>
<li>The font then explained the leftovers: ◯ = P (↻), ⊔ = W, ┐↓ = “?”, ⇉ = I, the U shape = M, ⇆ = D, the jog arrow = A, and ↘ / ↓ with a bar = full stop / comma.</li>
<li>Several old readings were my misreadings, not slips: “[I]T” is <i>It</i> with a capital I, “ADV ADVAGE” is ADVANTAGE with uneven spacing, “PAUL AND [?]” is PAUL AND I, and “S?I??I” is SAID?.</li>
</ul>

<h2>9. Files</h2>
<ul>
<li><a href="reading.txt">reading.txt</a>, <a href="reading.json">reading.json</a>: current reading, typed characters and notes per line.</li>
<li><a href="reading_lowres.txt">reading_lowres.txt</a>, <a href="reading_lowres.json">reading_lowres.json</a>: the earlier close reading of the low-resolution scan.</li>
<li><a href="higher-resolution.webp">higher-resolution.webp</a> (u/Latter-Milk719), <a href="original.png">original.png</a> (u/Tinman886).</li>
<li><a href="{PDFLOCAL}">{PDFLOCAL}</a>: the full 92-page case packet, <i>Commonwealth of Pennsylvania v. Tatum Fey</i> (<a href="{PDFURL}">original</a>). Exhibit 17 is <a href="{PDFLOCAL}#page=91">page 91</a>; the image there is a 667×1056 JPEG, smaller than the 1700×2200 Reddit scan this report uses.</li>
<li><code>img/hr/</code>: strips from the new scan, highlighter-removed strips, font renderings; <code>img/wingdings3_key.png</code>: key chart; <code>img/line_NN.png</code>: old strips.</li>
<li><code>work3/</code>: <code>lines.py</code> (line windows), <code>crop.py</code>, <code>bluemap.py</code> (colour separation), <code>font_chart.py</code>, <code>font_chart_hi.py</code>, <code>render_text.py</code> (Wingdings 3 renderings; need the font at <code>/System/Library/Fonts/Supplemental/Wingdings 3.ttf</code>), <code>candidates.py</code> (dictionary words that fit unclear glyph words), <code>reading_data.py</code>, <code>make_assets.py</code>, <code>build_index.py</code> (this page).</li>
<li><code>work/</code>, <code>work2/</code>: segmentation, solvers and movement tests from the earlier rounds (see their own comments; <code>work2/build_index.py</code> built the previous version of this page).</li>
<li>Credit: cipher image and puzzle by u/Tinman886 (<a href="{THREAD}">thread</a>); high-resolution scan by u/Latter-Milk719 (<a href="{HIRES}">comment</a>); case packet by the Young Lawyers Division of the Pennsylvania Bar Association (<a href="{PDFURL}">PDF</a>).</li></ul>
<script>
const SPR={json.dumps(SPR)};
const PAL={json.dumps(palette)};
function gimg(c){{const s=SPR[c];return s?'<img alt="'+(c==='\\u00a0'?'nbsp':c.replace(/"/g,'&quot;'))+'" src="data:image/png;base64,'+s+'">':null}}
function enc(){{const t=document.getElementById('encin').value;let h='';
  for(const c of t){{if(c==='\\n')h+='<br>';else if(c===' ')h+='<span class="gap"></span>';else{{const g=gimg(c);h+=g?g:'<span style="color:#999">'+c+'</span>'}}}}
  document.getElementById('encout').innerHTML=h}}
document.getElementById('encin').addEventListener('input',enc);enc();
const dec=[];
function draw(){{document.getElementById('decglyphs').innerHTML=dec.map(c=>c===' '?'<span class="gap"></span>':gimg(c)).join('');
  document.getElementById('decout').textContent=dec.map(c=>c==='\\u00a0'?'·':c).join('')}}
document.getElementById('pal').innerHTML=PAL.map((c,i)=>'<button data-i="'+i+'">'+gimg(c)+'<span>'+(c==='\\u00a0'?'nbsp':c)+'</span></button>').join('');
document.getElementById('pal').addEventListener('click',e=>{{const b=e.target.closest('button');if(b){{dec.push(PAL[+b.dataset.i]);draw()}}}});draw();
</script>
</body></html>'''
open('index.html','w').write(page); print(len(page))
