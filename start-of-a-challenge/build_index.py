#!/usr/bin/env python3
"""Build index.html from data/chain.json (run solve.py first).  Everything the page needs is
embedded, so it works from file:// as well as on GitHub Pages."""
import base64
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, 'data', 'chain.json')))
ww = d['wrong_way']
png_head = open(os.path.join(HERE, 'images', '77726f6e6720776179.png'), 'rb').read()[:ww['png_bytes']]

page_data = {
    'jab': d['jab_grid'], 'digits': d['digits'], 'groups': d['digit_groups'], 'url1': d['url1'],
    'frameGrid': d['frame']['grid'], 'qr': d['frame']['qr'],
    'wwBits': ww['bits'], 'decoyB64': ww['decoy_b64'], 'decoy': ww['decoy'],
    'runs': ww['runs'], 'hex': d['hex_string'], 'b15': d['base15_string'], 'triples': d['triples'],
    'codes': d['codes'], 'b64': d['base64'], 'ctext': d['caesar_text'], 'plain': d['plaintext'],
    'ioc': d['evidence']['ioc_by_period'], 'hexVals': d['evidence']['hex_values'],
    'pngHead': base64.b64encode(png_head).decode(),
}

HTML = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Start of a challenge (r/codes): JAB Code → QR → fake Ecosia → ¤ PNG → base 15 → Base64 → Caesar</title>
<style>
:root{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;
  --accent:#7a3e9d;--blue:#2a6f97;--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;
  --bad:#b42318;--bad-soft:#fde8e6;--series-1:#257de0;--ref:#666666;--hi:#e8590c;--hi-soft:rgba(232,89,12,.22);
  --cell-on:#1f2328;--cell-off:#ffffff;--cell-line:#c9c4b8;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
@media (prefers-color-scheme:dark){:root{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;
  --soft:#22272c;--accent:#c79be3;--blue:#6db3dc;--good:#6cc08b;--good-soft:#1c3025;--warn:#e0b050;--warn-soft:#3a3018;
  --bad:#f07a6e;--bad-soft:#3a1f1c;--series-1:#338ced;--ref:#9c9c9c;--hi:#ff8a3d;--hi-soft:rgba(255,138,61,.3);
  --cell-on:#e6e8ea;--cell-off:#1b1f23;--cell-line:#3a424a}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header,main,footer{max-width:1120px;margin:0 auto;padding:0 16px}
header{padding-top:28px}
footer{padding:30px 16px 50px;color:var(--muted);font-size:13px}
h1{font-size:27px;margin:0 0 4px;letter-spacing:-.01em;line-height:1.25}
h2{font-size:21px;margin:0 0 8px}
h3{font-size:16px;margin:22px 0 6px}
.sub{color:var(--muted);font-size:14px}
section{margin-top:40px}
a{color:var(--blue)}
.status{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:12px}
.muted{color:var(--muted)} .small{font-size:13px}
code{font-family:var(--mono);background:var(--soft);padding:1px 5px;border-radius:4px;font-size:13px;word-break:break-all}
blockquote{margin:0;background:var(--panel);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:8px;padding:10px 18px;font-size:17px}
.verdict{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:6px 22px 10px}
.verdict li{margin:8px 0}
.note{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px;margin:10px 0}
.tablewrap{overflow-x:auto}
table{border-collapse:collapse;background:var(--panel);border:1px solid var(--line);border-radius:8px;overflow:hidden;font-size:14px;width:100%}
th,td{padding:6px 12px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}
tr:last-child td{border-bottom:0}
td.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
td.m{font-family:var(--mono);font-size:13px;word-break:break-all}
td.mono{white-space:nowrap}
.pill{display:inline-block;font:600 11px var(--mono);border-radius:4px;padding:1px 6px;border:1px solid;white-space:nowrap}
.pill.no{color:var(--bad);border-color:var(--bad);background:var(--bad-soft)}
.pill.ok{color:var(--good);border-color:var(--good);background:var(--good-soft)}
.pill.maybe{color:var(--warn);border-color:var(--warn);background:var(--warn-soft)}
.two{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:18px;align-items:start}
@media (max-width:820px){.two{grid-template-columns:minmax(0,1fr)}}
figure{margin:0}
figure img{max-width:100%;height:auto;border:1px solid var(--line);border-radius:8px;background:#fff}
figcaption{font-size:13px;color:var(--muted);margin-top:4px}
.pipe{display:flex;align-items:stretch;gap:8px;flex-wrap:wrap;margin:12px 0}
.box{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:8px 12px;flex:1 1 150px;min-width:140px}
.box b{display:block;font-size:11px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted)}
.box .v{font:600 13px var(--mono);word-break:break-all}
.box.end{border:2px solid var(--good)} .box.end b{color:var(--good)}
.box.open{border:2px dashed var(--warn)} .box.open b{color:var(--warn)}
.arrow{align-self:center;font-size:18px;color:var(--muted)}
.mono{font-family:var(--mono)}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 16px}
.seg{display:inline-flex;border:1px solid var(--line);border-radius:8px;overflow:hidden;margin:6px 0 10px;flex-wrap:wrap}
.seg button{border:0;border-right:1px solid var(--line);background:var(--panel);color:var(--ink);padding:5px 12px;font-size:13px;cursor:pointer}
.seg button:last-child{border-right:0}
.seg button.on{background:var(--soft);font-weight:700}
.vizwrap{display:flex;gap:20px;flex-wrap:wrap;align-items:flex-start}
.readout{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px 14px;min-width:220px;flex:1;font-size:14px}
canvas{image-rendering:pixelated;border:1px solid var(--line);border-radius:6px;background:#fff;max-width:100%}
.swatch{display:inline-block;width:14px;height:14px;border:1px solid var(--cell-line);border-radius:3px;vertical-align:-2px;margin-right:4px}
.digits span{padding:1px 2px;border-radius:3px;margin-right:1px;font-family:var(--mono)}
.digits span:nth-child(odd){background:var(--soft)}
.digits{line-height:2.1;word-break:break-all}
.digits span i{display:block;font-style:normal;font-size:11px;color:var(--muted);text-align:center;line-height:1}
.digits span{display:inline-block;text-align:center;min-width:1.9em}
textarea,input[type=text],input[type=number],select{font:13px var(--mono);background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:6px 8px}
textarea{width:100%;min-height:70px}
button.act{font:600 13px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;background:var(--accent);color:#fff;border:0;border-radius:6px;padding:6px 12px;cursor:pointer}
button.act.alt{background:var(--soft);color:var(--ink);border:1px solid var(--line)}
.layer{margin:8px 0}
.layer .lab{font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted);margin-bottom:2px}
.layer .val{font:12.5px var(--mono);background:var(--soft);border-radius:6px;padding:6px 8px;max-height:120px;overflow:auto;word-break:break-all;white-space:pre-wrap}
#msg span{cursor:pointer;border-radius:3px}
#msg span:hover{background:var(--hi-soft)}
#msg span.sel{background:var(--hi);color:#fff}
.trace td{font-family:var(--mono);font-size:13px}
.trace .hi{background:var(--hi);color:#fff;border-radius:3px;padding:0 3px}
.trace .k{color:var(--muted);font-size:11px;text-transform:uppercase;letter-spacing:.04em;font-family:-apple-system,BlinkMacSystemFont,sans-serif;white-space:nowrap}
.cells{display:flex;gap:6px;flex-wrap:wrap}
.cell{border:1px solid var(--line);border-radius:6px;padding:3px 6px;text-align:center;background:var(--panel);min-width:2.6em}
.cell.hi{border-color:var(--hi);background:var(--hi-soft)}
.cell small{display:block;color:var(--muted);font-size:10.5px}
.tilde{font:12px/1.2 var(--mono);white-space:pre;overflow:auto;max-height:170px;background:var(--soft);border-radius:6px;padding:6px 8px;color:var(--muted)}
svg text{font-family:-apple-system,BlinkMacSystemFont,sans-serif}
.legend{font-size:13px;color:var(--muted)}
</style>
</head>
<body>
<header>
<h1>“Start of a challenge”: from a colour barcode to a Caesar-shifted farewell</h1>
<div class="sub">r/codes, 2020–2022: <a href="https://www.reddit.com/r/codes/comments/ffj2k8/start_of_a_challenge_i_have_been_set/">ffj2k8</a> (original poster’s account since deleted) ·
<a href="https://www.reddit.com/r/codes/comments/kn20ox/continuation_to/">kn20ox</a>,
<a href="https://www.reddit.com/r/codes/comments/onb6dg/no_idea_what_the_means_in_the_textfile/">onb6dg</a>,
<a href="https://www.reddit.com/r/codes/comments/uq4lwv/encryption_with_tons_of_steps_driving_me_insane/">uq4lwv</a> by u/Heyhey37</div>
<div class="status">Decoded to the end of everything the puzzle maker published. The last line promises “one little step” more, which never appeared.</div>
</header>
<main>

<section id="result">
<h2>Result</h2>
<p>The colourful square is not a doctored QR code. It is a <b>JAB Code</b>, an 8-colour 2-D barcode. Following it through eight more layers ends at this message from the puzzle maker:</p>
<blockquote id="finalmsg"></blockquote>
<div class="pipe" id="pipe"></div>
<ul class="verdict">
<li><b>Every step reproduces from archived originals.</b> The Discord links in the threads have expired, but archive.org kept <code>Decode_Me.zip</code>, <code>frame.png</code>, the fake Ecosia page and the 85,759-byte “wrong way” PNG. <code>solve.py</code> rebuilds the whole chain from those files.</li>
<li><b>The ¤ step:</b> after the PNG’s end marker come 1,634 runs of the byte <code>0xA4</code> (¤ in Windows‑1252), separated by spaces. Each run length is an ASCII code. Together they spell a hex string, which decodes to <b>3-digit base‑15 numbers</b>. Those are the character codes of a Base64 text, and that text decodes to the Caesar-shifted message (shift back 7).</li>
<li><b>Credit:</b> the JAB, decimal and QR steps were solved on Reddit in March 2020. In July 2021 u/EZice counted the ¤ runs and saw that they were hex digits; those Reddit comments were later deleted, but archive.org kept them. The base‑15 and Caesar steps were then found in a Discord server: the creator confirmed base 15 was used somewhere, a solver wrote their own converter, and that solver’s cousin recognised the Caesar shift. u/Heyhey37 posted that work in 2022. I worked the base‑15 step out from the numbers alone before finding those threads (<a href="#why15">how</a>).</li>
<li><b>“One little step until.”</b> I looked for that last step in every file and through every simple extraction of the message. <a href="#open">Nothing more is hidden</a> in anything that survives. The published chain ends here.</li>
</ul>
<div class="note">The second image attached to the request is a 299-byte re-save of the 14×16 picture, and the ¤ data is missing from it. Use the archive.org original (<a href="images/77726f6e6720776179.png">images/77726f6e6720776179.png</a>, 85,759 bytes). In a text editor it shows the ¤ characters the commenters describe.</div>
</section>

<section id="steps">
<h2>The chain, step by step</h2>

<h3>1 · Decode_Me.zip → Good job.png</h3>
<p>The starting file (<a href="https://cdn.discordapp.com/attachments/374241501301047307/686292467347357696/Decode_Me.zip">Discord link</a>, archived 2022-05-15) is a <b>RAR5 archive named .zip</b>. It holds <code>Good job.png</code> and a macOS <code>__MACOSX</code> sidecar. The sidecar is only a Chrome download-quarantine tag (download time 0x5e64a852 = 2020‑03‑08 08:09 UTC). The PNG is byte-identical to the image in the 2020 Reddit post and to the <code>Good_job.png</code> u/Heyhey37 re-uploaded in 2022. Nothing follows its end marker.</p>

<h3>2 · JAB Code → 204 digits</h3>
<div class="vizwrap">
<div>
<div class="seg" id="jabmode"><button data-m="col" class="on">colours</button><button data-m="R">R channel</button><button data-m="G">G channel</button><button data-m="B">B channel</button></div><br>
<canvas id="jab" width="375" height="375"></canvas>
</div>
<div class="readout" style="max-width:520px">
<div id="jabinfo" class="mono small">hover a module</div>
<p class="small">300×300 px = 25×25 modules of 12 px, each one of the 8 corners of the RGB cube. The corner patterns are JAB finder patterns, not QR finders. Switching to a single channel shows that no RGB plane is a QR code either. That was my first guess, and u/Willox25565 identified the format on Reddit.</p>
<div id="jabcounts" class="small"></div>
<p class="small">Scanning it (u/Willox25565 in 2020; u/Heyhey37 with <a href="https://jabcode.org/scan">jabcode.org/scan</a> in 2022) gives the same 204 digits both times. I could not run the JAB reference decoder in this session. Two independent scans two years apart agree digit for digit, and the URL they spell points to a real file uploaded the same weekend, so the reading is safe.</p>
</div>
</div>

<h3>3 · Decimal ASCII → URL of frame.png</h3>
<p>Printable ASCII is 32–126, so a code that starts with <code>1</code> has three digits and any other code has two. That makes the split unambiguous (u/DanielG75 did this in 2020):</p>
<div class="digits" id="digits"></div>
<p class="mono small" id="url1"></p>
<details><summary class="small">Try your own digits</summary>
<input type="text" id="decin" style="width:100%" value="104116116112115"> <div class="mono small" id="decout"></div></details>

<h3>4 · frame.png → Wi-Fi QR code</h3>
<div class="two">
<div>
<div class="vizwrap">
<figure><canvas id="frameraw" width="231" height="231"></canvas><figcaption>as published: dark = rgb(252,255,255)</figcaption></figure>
<figure><canvas id="framefix" width="231" height="231"></canvas><figcaption>recoloured: anything not pure white → black</figcaption></figure>
</div>
</div>
<div class="readout">
<p>A 33×33 QR code (version 4) whose dark modules are drawn in almost-white blue (u/DanielG75). GIMP 2.10.10 metadata gives the last save as <span class="mono">2020-03-07 20:42:33 UTC</span>, 36 seconds before the Discord upload.</p>
<table class="small" id="qrtab"></table>
</div>
</div>

<h3>5 · ecosia-b.glitch.me → HTML comment</h3>
<p>The Wi-Fi “password” is a URL. The page there (archived 2022-05-15; Glitch now answers 410) looked like Ecosia’s home page. Its source starts with this comment:</p>
<blockquote class="mono" style="font-size:13px;white-space:pre-wrap" id="ecocomment"></blockquote>
<p class="small">I compared the page with archive.org captures of the real ecosia.org from 7–9 March 2020 (same build: <code>2c237d1b0aead56cee15.js</code>). Apart from the comment and re-indentation, the only differences are the creator’s own session state: “Trees you planted: 1”, “Add Ecosia to Chrome”, and a notification-banner dismissal at 1583609850055 ms (2020‑03‑07 19:37 UTC). Nothing else is hidden there. I did not copy the page into this folder; it is a clone of a real company’s site.</p>

<h3>6 · 77726f6e6720776179.png: a decoy in the pixels</h3>
<div class="vizwrap">
<canvas id="ww" width="196" height="224"></canvas>
<div class="readout">
<p>The file name is hex for <b>“wrong way”</b>. The 14×16 = 224 pixels, read as bits (black = 1), are 28 ASCII characters:</p>
<p class="mono" id="wwb64"></p>
<p>That Base64 decodes to <b id="wwdecoy"></b> Both the name and the pixels say this isn’t the path.</p>
</div>
</div>

<h3>7 · the ¤ trailer → hex → base 15 → Base64 → Caesar</h3>
<p>The PNG ends at byte 191, but the file runs to 85,759 bytes. The extra 85,568 bytes are two line feeds, then 1,634 runs of <code>0xA4</code> (shown as ¤) separated by spaces. The start of the trailer:</p>
<div class="tilde" id="tilde"></div>
<p><b>Click any letter of the message</b> to follow it back through every layer to the ¤ runs:</p>
<div class="panel"><div id="msg" class="mono" style="font-size:15px;line-height:1.9"></div></div>
<div class="tablewrap" style="margin-top:10px"><table class="trace" id="trace"></table></div>
</section>

<section id="why15">
<h2>How the base‑15 step shows itself</h2>
<p>u/Heyhey37’s group had a hint from the creator that base 15 was used somewhere. I didn’t see that hint until later. Here is how the numbers reveal the step without it.</p>
<div class="two">
<div>
<h3>Read as hex, the triples look like shifted Base64</h3>
<p class="small">Reading each 3-digit group as hex gives 271 values from 51 to 130, plus a final 10 (a line feed). Their index of coincidence jumps at every multiple of 4 (≈0.10 vs ≈0.03). That is the fingerprint of Base64 over ASCII text. Every repeated 4-gram also sits at the same offset mod 4: <code>FtjtMm</code> at 94, 130, 146 and <code>MK</code> ten times at 0 mod 4. So the values are one fixed substitution of a Base64 string, with no running key.</p>
<div id="iocchart"></div>
</div>
<div>
<h3>The substitution is c + ⌊c/15⌋</h3>
<p class="small">No constant shift turns the values into valid Base64 (the best, −4, leaves 20 bad characters). The values keep ASCII order, but the gap grows: <code>I</code> 73→77, <code>Y</code> 89→94, <code>a</code> 97→103, <code>z</code> 122→130. That is exactly v = c + ⌊c/15⌋, and it is what you get when a <b>base‑15</b> number such as <code>058</code> (5·15+8 = 83 = <code>S</code>) is misread as hex (5·16+8 = 88). The 816-digit string never uses the digit <code>f</code>, which confirms it.</p>
<div id="stairchart"></div>
</div>
</div>
<p class="small">Statistics agree too. Per column mod 4, the values have 10/13/22/18 distinct symbols with IoC 0.13/0.11/0.07/0.09. Base64 of 203 bytes of ordinary English prose gives about 11/13/22/17 and 0.14/0.10/0.06/0.08, while Base64 of hex, of decimal digits or of random bytes looks clearly different.</p>
<h3>The Caesar step</h3>
<p class="small">The Base64 decodes to readable punctuation and spacing around scrambled words (<code>aopz</code> = “this”). All 26 shifts:</p>
<div class="tablewrap"><table id="caesartab"></table></div>
</section>

<section id="tool">
<h2>Encoder / decoder</h2>
<div class="two">
<div class="panel">
<h3 style="margin-top:4px">Decode a ¤ file</h3>
<p class="small">Choose a PNG or text file with ¤ runs after it (or in it), or use the archived original. The tool takes the run lengths as ASCII, decodes the hex, reads base 15, decodes the Base64 and undoes the Caesar shift. The shift is guessed from English letter frequencies, and you can override it.</p>
<p><input type="file" id="decfile"> <button class="act alt" id="decorig">use the archived original</button></p>
<p class="small">Caesar shift back: <input type="number" id="decshift" min="0" max="25" style="width:4.5em"> <span id="decshiftnote" class="muted"></span></p>
<div id="decout2"></div>
</div>
<div class="panel">
<h3 style="margin-top:4px">Encode your own</h3>
<p class="small">Builds the same layers in reverse and appends them to the 14×16 decoy PNG, just as the puzzle maker did.</p>
<textarea id="encin">Meet me where the trees are planted.</textarea>
<p class="small">Caesar shift forward: <input type="number" id="encshift" value="7" min="0" max="25" style="width:4.5em">
<button class="act" id="encgo">encode</button> <button class="act alt" id="encdl" disabled>download PNG</button></p>
<div id="encout"></div>
</div>
</div>
</section>

<section id="open">
<h2>“One little step until”: what else I checked</h2>
<p>The message says the decoding still isn’t finished. In 2022 u/Heyhey37 asked “until what?!” and wondered if the sentence itself hides something. Here is everything I checked:</p>
<div class="tablewrap"><table>
<tr><th>Place</th><th>What is there</th><th></th></tr>
<tr><td>Hidden-text tricks on the final message (and on its Caesar form)</td><td>Every-<i>k</i>th letter for k = 2–39 at all offsets, first/last/second letters of words, word lengths as letters, all 26 extra shifts. Nothing scores like English beyond chance 5–8-letter fragments.</td><td><span class="pill no">nothing</span></td></tr>
<tr><td>Base64 layer</td><td>Canonical: the 2 spare bits in the last group are zero and there is no padding. Re-encoding the decoded text gives the same 271 characters.</td><td><span class="pill no">nothing</span></td></tr>
<tr><td>Base‑15 layer</td><td>Every triple starts with 0 and the digit <code>f</code> never appears. The only non-Base64 code is the closing line feed (00a).</td><td><span class="pill no">nothing</span></td></tr>
<tr><td>¤ trailer</td><td>Exactly two empty lines, then 1,634 runs of 48–97 ¤ (ASCII <code>0</code>–<code>9</code>, <code>a</code>). There are no stray bytes and no newline at the end.</td><td><span class="pill no">nothing</span></td></tr>
<tr><td>Pixels of the wrong-way PNG</td><td>Pure black and white, holding only the 28-byte decoy. The PNG has only IHDR, pHYs, IDAT and IEND chunks.</td><td><span class="pill no">nothing</span></td></tr>
<tr><td>frame.png</td><td>After the QR payload: terminator, then standard <code>EC 11</code> filler. The EXIF thumbnail is the same pale QR, and the ICC profile is GIMP’s stock sRGB.</td><td><span class="pill no">nothing</span></td></tr>
<tr><td>JAB Code / Decode_Me.zip</td><td>The digits spell exactly the URL. The archive holds one PNG plus a quarantine tag, and the Reddit copy has no extra bytes.</td><td><span class="pill no">nothing</span></td></tr>
<tr><td>ecosia-b.glitch.me</td><td>Only the comment. Archive.org has no other files from the project (favicon and robots.txt were 404).</td><td><span class="pill no">nothing</span></td></tr>
<tr><td>Same Discord channel</td><td>A third upload, <code>783208651992465446/unknown.png</code>, dates from 2020‑12‑01 (four weeks before the second Reddit thread). Archive.org only caught it as a 404 in 2025, so whether it was a further step is unknown.</td><td><span class="pill maybe">lost</span></td></tr>
</table></div>
<p>The plainest reading: the creator wrote the message for whoever got this far and never published the step it promises. If anything came next, it was on the creator’s Discord. The only lead left is the lost December 2020 upload.</p>
</section>

<section id="discord">
<h2>Discord traces</h2>
<p>No server name, channel name or invite link survives in any public source I could reach. All that is left are four channel IDs from attachment URLs. Each ID encodes its creation time.</p>
<div class="tablewrap"><table>
<tr><th>Channel ID</th><th>Created (UTC)</th><th>What was posted there</th></tr>
<tr><td class="mono">374241501301047307</td><td class="mono">2017-10-29</td><td><code>Decode_Me.zip</code>, the puzzle’s starting file (2020-03-08)</td></tr>
<tr><td class="mono">630438938464485387</td><td class="mono">2019-10-06</td><td>The creator’s later files: <code>frame.png</code> (2020-03-07), the “wrong way” PNG (2020-03-08), and a lost <code>unknown.png</code> (2020-12-01)</td></tr>
<tr><td class="mono">885527599013576735</td><td class="mono">2021-09-09</td><td>u/Heyhey37’s 2022 re-upload of <code>Good_job.png</code></td></tr>
<tr><td class="mono">975604624478322758</td><td class="mono">2022-05-16 03:44</td><td>The 2022 step-4 explanation screenshot, posted six hours after the channel was created (possibly a discussion thread)</td></tr>
</table></div>
<p>The only description of the server is u/Heyhey37’s in 2022: “Someone I know posted on a Discord the encrypted message for people to solve.” The 2020 poster said only that they had been “set a challenge.”</p>
<p class="small muted">Searched in December 2026:</p>
<ul class="small muted">
<li><b>Discord’s public widget lookup:</b> all four IDs return “Unknown Guild”. So none is also a server ID, or the server has been deleted; Discord gives the same answer either way. Without membership there is no public way to get from a channel ID to its server.</li>
<li><b>The web:</b> no hits for the IDs, the Glitch address or the zip name.</li>
<li><b>All four Reddit threads:</b> checked in two Reddit archives plus archive.org’s same-day copies. The four deleted comments in the 2021 thread were by u/EZice and are pure decoding. The earliest archived copy of the 2022 post has no invite that was later edited out.</li>
<li><b>The posters’ Reddit histories:</b> nothing about this server.</li>
<li><b>The Glitch project:</b> its owner page and API are gone and were never archived.</li>
<li><b>Archived Discord message links containing these IDs:</b> the archive.org scan timed out on their side, so that check is inconclusive.</li>
</ul>
<p>The best remaining lead is u/Heyhey37, who knows the creator and was still active on Reddit in 2026.</p>
</section>

<section id="timeline">
<h2>Timeline</h2>
<div class="tablewrap"><table>
<tr><th>UTC</th><th>Event</th><th>Source</th></tr>
<tr><td class="mono">2020-03-07 19:37</td><td>Creator saves Ecosia’s home page for the fake site</td><td>banner timestamp in the page</td></tr>
<tr><td class="mono">2020-03-07 20:42</td><td>frame.png saved in GIMP 2.10.10; uploaded to Discord 36 s later</td><td>PNG tIME / Discord ID</td></tr>
<tr><td class="mono">2020-03-08 08:09</td><td>JAB image downloaded in Chrome and packed into Decode_Me (RAR)</td><td>quarantine tag</td></tr>
<tr><td class="mono">2020-03-08 18:31</td><td>“wrong way” PNG uploaded</td><td>Discord ID</td></tr>
<tr><td class="mono">2020-03-08 19:21</td><td>Decode_Me.zip uploaded (another channel)</td><td>Discord ID</td></tr>
<tr><td class="mono">2020-03-08 21:01</td><td>r/codes ffj2k8: “it is a QR code but i think edited”</td><td>Reddit</td></tr>
<tr><td class="mono">2020-03-09</td><td>u/Willox25565: JAB Code + digits; u/DanielG75: digits → URL, light-blue QR → Wi-Fi string</td><td>Reddit</td></tr>
<tr><td class="mono">2020-12-01 05:51</td><td>Unknown third upload in the creator’s channel (lost)</td><td>Discord ID</td></tr>
<tr><td class="mono">2020-12-30</td><td>u/Heyhey37 continues (kn20ox); u/NickSB2013: open the image in a text editor; u/Gemini_0525: count the ¤ per line</td><td>Reddit</td></tr>
<tr><td class="mono">2021-07-19</td><td>onb6dg “no idea what the ¤ means”; archive.org captures the wrong-way PNG</td><td>Reddit / Wayback</td></tr>
<tr><td class="mono">2021-07-19</td><td>u/EZice counts the ¤ runs in onb6dg and notes they are hex values for 0–9 and a (comments later deleted)</td><td>Wayback copies of the comments</td></tr>
<tr><td class="mono">2021–22</td><td>On Discord: the creator confirms base 15 is used, a solver writes a converter, and their cousin spots the Caesar</td><td>onb6dg edit, uq4lwv</td></tr>
<tr><td class="mono">2022-05-15</td><td>uq4lwv: full write-up, asks what the last step is; archive.org captures the site, frame.png and Decode_Me.zip minutes later</td><td>Reddit / Wayback</td></tr>
<tr><td class="mono">2025-08-18</td><td>ecosia-b.glitch.me answers 410 (Glitch hosting shut down)</td><td>Wayback</td></tr>
</table></div>
</section>

<section id="sources">
<h2>Sources and credits</h2>
<ul class="small">
<li>r/codes <a href="https://www.reddit.com/r/codes/comments/ffj2k8/start_of_a_challenge_i_have_been_set/">ffj2k8</a> “Start of a challenge i have been set.” (2020-03-08, poster’s account deleted). Comments by u/Willox25565 (JAB Code, digits) and u/DanielG75 (decimal → URL; light-blue QR → Wi-Fi string).</li>
<li>r/codes <a href="https://www.reddit.com/r/codes/comments/kn20ox/continuation_to/">kn20ox</a> “Continuation to …” by u/Heyhey37 (2020-12-30). Comments by u/NickSB2013 and u/Gemini_0525.</li>
<li>r/codes <a href="https://www.reddit.com/r/codes/comments/onb6dg/no_idea_what_the_means_in_the_textfile/">onb6dg</a> “no idea what the ¤ means in the textfile” by u/Heyhey37 (2021-07-19), later edited with the base‑15 and Caesar result. Comments by u/EZice (deleted; <a href="https://web.archive.org/web/20210719154049/https://old.reddit.com/r/codes/comments/onb6dg/no_idea_what_the_means_in_the_textfile/h5rhl9g/">archived copy</a> with the ¤ counts) and u/AwwThisProgress.</li>
<li>r/codes <a href="https://www.reddit.com/r/codes/comments/uq4lwv/encryption_with_tons_of_steps_driving_me_insane/">uq4lwv</a> “Encryption with tons of steps …” by u/Heyhey37 (2022-05-15), with u/notbnot. It links the <a href="images/step4-explanation-2022.png">step‑4 explanation screenshot</a> by the Discord solver.</li>
<li>Archived files (Wayback Machine): <a href="https://web.archive.org/web/20220515120312/https://cdn.discordapp.com/attachments/374241501301047307/686292467347357696/Decode_Me.zip">Decode_Me.zip</a>, <a href="https://web.archive.org/web/20220515120412/https://cdn.discordapp.com/attachments/630438938464485387/685950690560180290/frame.png">frame.png</a>, <a href="https://web.archive.org/web/20220515120311/https://ecosia-b.glitch.me/">ecosia-b.glitch.me</a>, <a href="https://web.archive.org/web/20210719154348/https://cdn.discordapp.com/attachments/630438938464485387/686279955247530006/77726f6e6720776179.png">77726f6e6720776179.png</a>. Reddit text via the Arctic Shift archive.</li>
<li>JAB Code: <a href="https://jabcode.org/">jabcode.org</a> (Fraunhofer SIT; ISO/IEC 23634).</li>
</ul>
<h3>Files in this folder</h3>
<ul class="small">
<li><code>images/Good_job.png</code>: JAB Code (same bytes as the Reddit image and the zip content)</li>
<li><code>images/frame.png</code>, <code>images/77726f6e6720776179.png</code>: archived originals (the latter with its ¤ trailer)</li>
<li><code>images/step4-explanation-2022.png</code>: 2022 Discord explanation linked from uq4lwv</li>
<li><code>data/Decode_Me.zip</code> (a RAR5 archive), <code>data/reddit_posts.json</code>, <code>data/reddit_comments.json</code>, <code>data/chain.json</code></li>
<li><code>solve.py</code>: rebuilds every layer from these files (standard library only); <code>build_index.py</code>: writes this page</li>
</ul>
</section>
</main>
<footer>Report built from archived originals; all decoding runs in this page or in solve.py.</footer>

<script>
const D = __DATA__;
const $ = id => document.getElementById(id);
const esc = s => s.replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));

/* ---------- result ---------- */
$('finalmsg').textContent = D.plain;
const pipe = [
  ['Decode_Me.zip','RAR5 → Good job.png'],['JAB Code','204 digits'],['decimal ASCII','…/frame.png'],
  ['QR (pale blue)','WIFI:…P:ecosia-b.glitch.me'],['fake Ecosia','&lt;!-- comment --&gt; → PNG'],
  ['PNG trailer','1,634 runs of ¤'],['run lengths','ASCII hex'],['hex','3-digit base 15'],
  ['base 15','Base64 text'],['Base64','Caesar text'],['shift −7','message'],['?','“one little step”']];
$('pipe').innerHTML = pipe.map((p,i)=>`${i?'<span class="arrow">→</span>':''}<div class="box${i==pipe.length-2?' end':''}${i==pipe.length-1?' open':''}"><b>${p[0]}</b><span class="v">${p[1]}</span></div>`).join('');

/* ---------- JAB ---------- */
const COL = {K:[0,0,0],B:[0,0,255],G:[0,255,0],C:[0,255,255],R:[255,0,0],M:[255,0,255],Y:[255,255,0],W:[255,255,255]};
const CNAME = {K:'black',B:'blue',G:'green',C:'cyan',R:'red',M:'magenta',Y:'yellow',W:'white'};
let jabMode = 'col';
function drawJab(){
  const c = $('jab'), x = c.getContext('2d'), s = 15;
  for (let r=0;r<25;r++) for (let q=0;q<25;q++){
    const k = D.jab[r][q], rgb = COL[k];
    let f;
    if (jabMode==='col') f = `rgb(${rgb})`;
    else { const v = rgb['RGB'.indexOf(jabMode)]; f = v ? '#fff' : '#111'; }
    x.fillStyle = f; x.fillRect(q*s, r*s, s, s);
  }
}
document.querySelectorAll('#jabmode button').forEach(b => b.onclick = () => {
  document.querySelectorAll('#jabmode button').forEach(o => o.classList.toggle('on', o===b));
  jabMode = b.dataset.m; drawJab();
});
$('jab').onmousemove = e => {
  const rect = e.target.getBoundingClientRect(), sc = 375/rect.width;
  const q = Math.floor((e.clientX-rect.left)*sc/15), r = Math.floor((e.clientY-rect.top)*sc/15);
  if (r<0||r>24||q<0||q>24) return;
  const k = D.jab[r][q];
  $('jabinfo').innerHTML = `row ${r}, col ${q}: <span class="swatch" style="background:rgb(${COL[k]})"></span>${CNAME[k]} = (R,G,B) bits ${COL[k].map(v=>v?1:0).join('')}`;
};
drawJab();
const cnt = {}; D.jab.join('').split('').forEach(k => cnt[k]=(cnt[k]||0)+1);
$('jabcounts').innerHTML = 'Module colours: ' + Object.keys(COL).map(k=>`<span class="swatch" style="background:rgb(${COL[k]})"></span>${cnt[k]}`).join(' &nbsp; ');

/* ---------- decimal ---------- */
function decSplit(s){ const out=[]; let i=0; s=s.replace(/\D/g,'');
  while(i<s.length){ const n = s[i]==='1'?3:2; out.push(s.slice(i,i+n)); i+=n; } return out; }
$('digits').innerHTML = D.groups.map(g=>`<span>${g}<i>${esc(String.fromCharCode(+g))}</i></span>`).join('');
$('url1').textContent = '→ ' + D.url1;
$('decin').oninput = () => { const g = decSplit($('decin').value); $('decout').textContent = g.map(x=>String.fromCharCode(+x)).join(''); };
$('decin').oninput();

/* ---------- frame.png ---------- */
function drawFrame(id, fix){
  const c = $(id), x = c.getContext('2d'), s = 7, n = D.frameGrid.length;
  x.fillStyle = '#fff'; x.fillRect(0,0,c.width,c.height);
  for (let r=0;r<n;r++) for (let q=0;q<n;q++) if (D.frameGrid[r][q]==='#'){
    x.fillStyle = fix ? '#000' : 'rgb(252,255,255)'; x.fillRect(q*s,r*s,s,s);
  }
}
drawFrame('frameraw', false); drawFrame('framefix', true);
const qr = D.qr;
$('qrtab').innerHTML = [
  ['version / EC level / mask', `${qr.version} / ${qr.ecl} / ${qr.mask}`],
  ['ECI', `${qr.eci} (UTF-8)`], ['payload (byte mode)', esc(qr.payload)],
  ['Wi-Fi fields', 'T:nopass · S:(empty SSID) · P:https://ecosia-b.glitch.me/ · H:true (hidden network)'],
  ['after payload', `terminator ${qr.terminator}, then ${qr.pad_bytes.join(' ')}`]
].map(r=>`<tr><td class="small muted">${r[0]}</td><td class="m">${r[1]}</td></tr>`).join('');
$('ecocomment').textContent = 'Nice! You thought of inspecting the fake Ecosia.org page. To keep decoding you need this image \nI believe in you :D\nhttps://cdn.discordapp.com/attachments/630438938464485387/686279955247530006/77726f6e6720776179.png';

/* ---------- wrong-way pixels ---------- */
(function(){
  const c = $('ww'), x = c.getContext('2d'), s = 14;
  for (let i=0;i<224;i++){ const r = Math.floor(i/14), q = i%14;
    x.fillStyle = D.wwBits[i]==='1' ? '#111' : '#fff'; x.fillRect(q*s,r*s,s,s);
    x.strokeStyle = '#ccc'; x.strokeRect(q*s+.5,r*s+.5,s-1,s-1); }
  const bytes = []; for (let i=0;i<224;i+=8) bytes.push(D.wwBits.slice(i,i+8));
  $('wwb64').innerHTML = bytes.map(b=>`<span title="${b}">${esc(String.fromCharCode(parseInt(b,2)))}</span>`).join('');
  $('wwdecoy').textContent = '“' + D.decoy + '”';
})();

/* ---------- trailer + trace ---------- */
$('tilde').textContent = '\n\n' + D.runs.slice(0,40).map(n=>'¤'.repeat(n)).join(' ') + ' …';
$('msg').innerHTML = D.plain.split('').map((ch,i)=>`<span data-i="${i}">${esc(ch)}</span>`).join('');
function trace(i){
  document.querySelectorAll('#msg span').forEach(s=>s.classList.toggle('sel', +s.dataset.i===i));
  const g = Math.floor(i/3), b0 = 3*g, c0 = 4*g, nC = Math.min(4, D.b64.trim().length - c0);
  const bytesIdx = [b0,b0+1,b0+2].filter(k=>k<D.plain.length);
  const cells = (arr, hi) => `<div class="cells">${arr.map((a,k)=>`<div class="cell${hi&&hi(k)?' hi':''}">${a}</div>`).join('')}</div>`;
  const chars = [], trip = [], hexp = [], runs = [];
  for (let k=0;k<nC;k++){
    const j = c0+k, t = D.triples[j];
    chars.push(`${esc(D.b64[j])}<small>${D.codes[j]}</small>`);
    trip.push(`${t}<small>base 15</small>`);
    const hx = [], rn = [];
    for (let d=0; d<3; d++){ const p = 3*j+d; hx.push(D.hex.slice(2*p,2*p+2)); rn.push(D.runs[2*p]+','+D.runs[2*p+1]); }
    hexp.push(`${hx.join(' ')}<small>hex → ${t}</small>`);
    runs.push(`${rn.join(' · ')}<small>¤ run lengths</small>`);
  }
  const hiByte = k => b0+k===i;
  const rows = [
    ['message', cells(bytesIdx.map(k=>esc(D.plain[k])), hiByte)],
    ['Caesar text (+7)', cells(bytesIdx.map(k=>esc(D.ctext[k])), hiByte)],
    ['bytes', cells(bytesIdx.map(k=>D.ctext.charCodeAt(k).toString(2).padStart(8,'0')), hiByte)],
    [`Base64 group ${g}`, cells(chars)],
    ['base‑15 triples', cells(trip)],
    ['hex pairs → digits', cells(hexp)],
    ['¤ run lengths (ASCII)', cells(runs)],
  ];
  $('trace').innerHTML = rows.map(r=>`<tr><td class="k">${r[0]}</td><td>${r[1]}</td></tr>`).join('') +
    `<tr><td class="k">where</td><td class="small muted">message byte ${i} · Base64 chars ${c0}–${c0+nC-1} · ¤ runs ${24*g+1}–${24*g+6*nC} of ${D.runs.length}</td></tr>`;
}
$('msg').onclick = e => { const s = e.target.closest('span'); if (s) trace(+s.dataset.i); };
trace(0);

/* ---------- charts ---------- */
(function(){
  const w = 460, h = 200, pl = 40, pb = 28, ps = Object.keys(D.ioc).map(Number), max = 0.11;
  const bw = (w-pl-10)/ps.length;
  let s = `<svg viewBox="0 0 ${w} ${h}" width="100%" role="img" aria-label="Index of coincidence by period">`;
  [0,0.05,0.1].forEach(v=>{ const y = h-pb-(v/max)*(h-pb-10);
    s += `<line x1="${pl}" x2="${w-10}" y1="${y}" y2="${y}" stroke="var(--line)"/><text x="${pl-6}" y="${y+4}" text-anchor="end" font-size="11" fill="var(--muted)">${v.toFixed(2)}</text>`; });
  ps.forEach((p,k)=>{ const v = D.ioc[p], bh = (v/max)*(h-pb-10), x = pl+k*bw+3, y = h-pb-bh;
    s += `<rect x="${x}" y="${y}" width="${bw-6}" height="${bh}" rx="2" fill="${p%4===0?'var(--hi)':'var(--series-1)'}"><title>period ${p}: ${v}</title></rect>`;
    s += `<text x="${x+(bw-6)/2}" y="${h-pb+14}" text-anchor="middle" font-size="11" fill="var(--muted)">${p}</text>`; });
  s += `<text x="${pl+(w-pl)/2}" y="${h-2}" text-anchor="middle" font-size="11" fill="var(--muted)">period (orange = multiple of 4)</text></svg>`;
  $('iocchart').innerHTML = s;
  // staircase: extra = v - c against c
  const W = 460, H = 200, L = 40, B = 28;
  const seen = {}; D.codes.forEach(c=>{ if (c!==10) seen[c] = c + Math.floor(c/15); });
  const xs = c => L + (c-40)/(130-40)*(W-L-10), ys = e => H-B-(e/9)*(H-B-10);
  let t = `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="Extra amount added versus true character code">`;
  [0,3,6,9].forEach(e=>{ t += `<line x1="${L}" x2="${W-10}" y1="${ys(e)}" y2="${ys(e)}" stroke="var(--line)"/><text x="${L-6}" y="${ys(e)+4}" text-anchor="end" font-size="11" fill="var(--muted)">+${e}</text>`; });
  let path = ''; for (let c=40;c<=130;c++){ const e = Math.floor(c/15); path += (c===40?'M':'L') + xs(c) + ' ' + ys(e) + ' L' + xs(c+1) + ' ' + ys(e) + ' '; }
  t += `<path d="${path}" fill="none" stroke="var(--ref)" stroke-dasharray="3 3"/>`;
  Object.entries(seen).forEach(([c,v])=>{ c=+c; t += `<circle cx="${xs(c)}" cy="${ys(v-c)}" r="3.5" fill="var(--hi)"><title>${String.fromCharCode(c)} = ${c} → read as hex ${v} (+${v-c})</title></circle>`; });
  [48,65,97,122].forEach(c=>{ t += `<text x="${xs(c)}" y="${H-B+14}" text-anchor="middle" font-size="11" fill="var(--muted)">${String.fromCharCode(c)} ${c}</text>`; });
  t += `<text x="${L+(W-L)/2}" y="${H-2}" text-anchor="middle" font-size="11" fill="var(--muted)">true code c (dashed: ⌊c/15⌋)</text></svg>`;
  $('stairchart').innerHTML = t + `<div class="legend">Each dot is one of the ${Object.keys(seen).length} distinct Base64 characters: hex reading minus true code.</div>`;
})();

/* ---------- Caesar ---------- */
function caesar(s,k){ return s.replace(/[a-z]/g,c=>String.fromCharCode((c.charCodeAt(0)-97+k+26)%26+97)).replace(/[A-Z]/g,c=>String.fromCharCode((c.charCodeAt(0)-65+k+26)%26+65)); }
const EN = [8.2,1.5,2.8,4.3,12.7,2.2,2.0,6.1,7.0,0.15,0.77,4.0,2.4,6.7,7.5,1.9,0.095,6.0,6.3,9.1,2.8,0.98,2.4,0.15,2.0,0.074];
function chi(s){ const c = new Array(26).fill(0); let n = 0;
  for (const ch of s.toLowerCase()) { const k = ch.charCodeAt(0)-97; if (k>=0&&k<26){c[k]++;n++;} }
  if (!n) return 1e9; let x = 0; for (let k=0;k<26;k++){ const e = EN[k]/100*n; x += (c[k]-e)**2/e; } return x; }
function bestShift(s){ let b = 0, bv = 1e18; for (let k=0;k<26;k++){ const v = chi(caesar(s,-k)); if (v<bv){bv=v;b=k;} } return b; }
$('caesartab').innerHTML = '<tr><th>back</th><th>χ² vs English</th><th>text</th></tr>' +
  Array.from({length:26},(_,k)=>k).map(k=>{ const t = caesar(D.ctext,-k);
    return `<tr${k===7?' style="background:var(--good-soft)"':''}><td class="n">${k}</td><td class="n">${chi(t).toFixed(0)}</td><td class="m">${esc(t.slice(0,90))}…</td></tr>`; }).join('');

/* ---------- decoder ---------- */
function b64decode(s){ s = s.replace(/\s+/g,''); s += '='.repeat((4-s.length%4)%4);
  const bin = atob(s); return new TextDecoder().decode(Uint8Array.from(bin, c=>c.charCodeAt(0))); }
function runsFromBytes(u8){
  // skip a PNG if present
  let start = 0;
  if (u8[0]===0x89 && u8[1]===0x50){ for (let i=8;i<u8.length-8;i++){ if (u8[i]===0x49&&u8[i+1]===0x45&&u8[i+2]===0x4E&&u8[i+3]===0x44){ start = i+8; break; } } }
  const runs = []; let n = 0, any = false;
  for (let i=start;i<u8.length;i++){ const b = u8[i];
    if (b===0xA4){ n++; any = true; }
    else if (b===0x20 || b===0x0A || b===0x0D){ if (n){ runs.push(n); n = 0; } }
  }
  if (n) runs.push(n);
  return any ? runs : null;
}
function layer(lab, val){ return `<div class="layer"><div class="lab">${lab}</div><div class="val">${esc(val)}</div></div>`; }
function decodeRuns(runs, shift){
  let html = layer(`${runs.length} ¤ runs`, runs.slice(0,60).join(' ') + (runs.length>60?' …':''));
  try {
    const hex = runs.map(n=>String.fromCharCode(n)).join(''); html += layer('runs as ASCII (hex)', hex);
    const b15 = hex.match(/../g).map(p=>String.fromCharCode(parseInt(p,16))).join(''); html += layer('hex decoded (base 15)', b15);
    const body = b15.replace(/\n+$/,''); const tr = body.match(/.{1,3}/g);
    const b64 = tr.map(t=>String.fromCharCode(parseInt(t,15))).join(''); html += layer('base‑15 triples → characters (Base64)', b64);
    const ct = b64decode(b64.trim()); html += layer('Base64 decoded', ct);
    const k = (shift===null||shift===undefined||isNaN(shift)) ? bestShift(ct) : shift;
    $('decshift').value = k; $('decshiftnote').textContent = (shift===null?'(guessed)':'');
    html += layer(`Caesar, back ${k}`, caesar(ct,-k));
  } catch(err){ html += `<div class="note">Stopped: ${esc(String(err.message||err))}</div>`; }
  return html;
}
let lastRuns = null;
$('decorig').onclick = () => { lastRuns = D.runs; $('decout2').innerHTML = decodeRuns(lastRuns, null); };
$('decfile').onchange = e => { const f = e.target.files[0]; if (!f) return;
  f.arrayBuffer().then(buf => { const r = runsFromBytes(new Uint8Array(buf));
    if (!r){ $('decout2').innerHTML = '<div class="note">No ¤ (0xA4) bytes found in that file.</div>'; return; }
    lastRuns = r; $('decout2').innerHTML = decodeRuns(r, null); }); };
$('decshift').oninput = () => { if (lastRuns) $('decout2').innerHTML = decodeRuns(lastRuns, parseInt($('decshift').value,10)); };

/* ---------- encoder ---------- */
let encBlob = null;
$('encgo').onclick = () => {
  const msg = $('encin').value, k = ((parseInt($('encshift').value,10)||0)%26+26)%26;
  const ct = caesar(msg, k);
  const bytes = new TextEncoder().encode(ct);
  let bin = ''; bytes.forEach(b=>bin+=String.fromCharCode(b));
  const b64 = btoa(bin).replace(/=+$/,'');
  const b15 = (b64 + '\n').split('').map(c=>c.charCodeAt(0).toString(15).padStart(3,'0')).join('') + '\n';
  const hex = Array.from(b15).map(c=>c.charCodeAt(0).toString(16).padStart(2,'0')).join('');
  const runs = Array.from(hex).map(c=>c.charCodeAt(0));
  const trailer = new Uint8Array(2 + runs.reduce((a,n)=>a+n,0) + runs.length - 1);
  trailer[0] = 10; trailer[1] = 10; let p = 2;
  runs.forEach((n,i)=>{ if (i){ trailer[p++] = 0x20; } for (let j=0;j<n;j++) trailer[p++] = 0xA4; });
  const head = Uint8Array.from(atob(D.pngHead), c=>c.charCodeAt(0));
  encBlob = new Blob([head, trailer], {type:'image/png'});
  $('encdl').disabled = false;
  $('encout').innerHTML = layer(`Caesar +${k}`, ct) + layer('Base64 (no padding)', b64) + layer('base 15 (3 digits per character)', b15) +
    layer('hex', hex) + layer(`¤ runs (${runs.length})`, runs.join(' ')) +
    `<p class="small muted">PNG size: ${head.length + trailer.length} bytes. Check: ${decodeRuns(runs, k).includes(esc(msg).slice(0,20)) ? 'decodes back correctly ✓' : 'round trip differs'}</p>`;
};
$('encdl').onclick = () => { if (!encBlob) return; const a = document.createElement('a');
  a.href = URL.createObjectURL(encBlob); a.download = '77726f6e6720776179.png'; a.click(); };
$('encgo').onclick();
</script>
</body>
</html>
'''

html = HTML.replace('__DATA__', json.dumps(page_data, separators=(',', ':')))
open(os.path.join(HERE, 'index.html'), 'w').write(html)
print('wrote index.html', len(html), 'bytes')
