#!/usr/bin/env python3
"""Build chatelard-rune-poster/index.html from regions.py + style.css + explorer.js.

Run from anywhere:  python3 chatelard-rune-poster/work/build_report.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from regions import REG  # noqa: E402

ROOT = os.path.dirname(HERE)
style = open(os.path.join(HERE, "style.css"), encoding="utf-8").read()
explorer = open(os.path.join(HERE, "explorer.js"), encoding="utf-8").read()

style += """
.toc{background:#fff;border:1px solid var(--line);border-radius:8px;padding:10px 18px;margin:14px 0}
.toc ol{margin:.3em 0;padding-left:1.3em;columns:2;column-gap:2.5em}
@media (max-width:700px){.toc ol{columns:1}}
.toc li{margin:.15em 0}
.mirror{display:inline-block;transform:scaleX(-1)}
.tool textarea{width:100%;min-height:64px;font:15px/1.4 ui-monospace,Menlo,Consolas,monospace;padding:6px;border:1px solid var(--line);border-radius:6px}
.tool .out{background:#fbfbf8;border:1px solid var(--line);border-radius:6px;padding:8px 10px;min-height:2.2em;font-size:1.25rem;word-break:break-word;margin:4px 0 10px}
.tool .lbl{font-size:.78rem;text-transform:uppercase;letter-spacing:.06em;color:var(--mute);margin-top:6px}
.cmp td:first-child{font-weight:600;white-space:nowrap}
.read{font-size:1.06rem;line-height:1.6}
.read .de{color:#1f4f8f}
blockquote{margin:.6em 0;padding:.4em 1em;border-left:4px solid #ddd;background:#fff}
"""

GROUPS_JS = """const GROUPS = {
  border: {label:"Top border & corners", color:"var(--c-border)", hex:"#c77d00", on:true},
  title:  {label:"Title arc", color:"var(--c-title)", hex:"#8e44ad", on:true},
  script: {label:"Unknown cursive lines", color:"var(--c-zhpara)", hex:"#c0392b", on:true},
  latin:  {label:"German lines", color:"var(--c-latin)", hex:"#1f6fb2", on:true},
  runes:  {label:"Rune lines", color:"var(--c-runes)", hex:"#0f8f75", on:true},
  box:    {label:"Date box", color:"var(--c-symbol)", hex:"#e0a000", on:true},
  cols:   {label:"Side columns (German)", color:"var(--c-cols)", hex:"#d35400", on:true},
  lyrics: {label:"Side columns (Chinese)", color:"var(--c-lyrics)", hex:"#d6306f", on:true},
  bottom: {label:"Bottom rows & corners", color:"var(--c-bottom)", hex:"#6b7a89", on:true},
};
const IMG_W=1932, IMG_H=2700;
"""

TOOL_JS = r"""
// ---------- encoder / decoder
const RUNE = {a:"ᚨ",ä:"ᚨ",b:"ᛒ",c:"ᚲ",d:"ᛞ",e:"ᛖ",f:"ᚠ",g:"ᚷ",h:"ᚺ",i:"ᛁ",j:"ᛃ",k:"ᚲ",l:"ᛚ",m:"ᛗ",n:"ᚾ",o:"ᛟ",ö:"ᛟ",p:"ᛈ",q:"ᚲ",r:"ᚱ",s:"ᛊ",t:"ᛏ",u:"ᚢ",ü:"ᚢ",v:"ᚹ",w:"ᚹ",x:"ᚷ",y:"ᛁ",z:"ᛊ",ß:"ᛊᛊ"," ":" · "};
const RUNE_BACK = {"ᚨ":"a","ᛒ":"b","ᚲ":"k","ᛞ":"d","ᛖ":"e","ᚠ":"f","ᚷ":"g","ᚺ":"h","ᛁ":"i","ᛃ":"j","ᛚ":"l","ᛗ":"m","ᚾ":"n","ᛟ":"o","ᛈ":"p","ᚱ":"r","ᛊ":"s","ᛋ":"s","ᛏ":"t","ᚢ":"u","ᚹ":"w","ᚦ":"(ch)","ᛉ":"z","ᛜ":"ng","ᛇ":"ei","·":" ","᛫":" "};
function toRunes(t){ return [...t.toLowerCase()].map(c=>RUNE[c]!==undefined?RUNE[c]:c).join("").replace(/( · )+/g," · "); }
// German -> the writer's Latin alphabet (Unicode stand-ins for the hand-drawn letters)
function toWriter(t, swapVW){
  let s=t.toLowerCase();
  s=s.replace(/sch/g,"SÞ").replace(/ch/g,"Þ").replace(/ei/g,"ÆI").replace(/ss/g,"SS");
  const M={a:"Æ",ä:"Æ",e:"⊗E",o:"⊗E",ö:"⊗E",u:"U",ü:"Ü",i:"I",t:"‡",d:"ɟ",l:"Γ",h:"Ⱶ",m:"Ⱨ",z:"ʒ",f:"ᚠ",k:"K",c:"<",ß:"ß",n:"N",
           w:swapVW?"V":"W", v:swapVW?"W":"V"," ":" · "};
  let out=""; for(const c of s){ out+= (M[c]!==undefined?M[c]:c.toUpperCase()); }
  return out.replace(/( · )+/g," · ");
}
const WRITER_BACK=[["SÞ","sch"],["Þ","ch"],["⊗E","e/o"],["Œ","e/o"],["ÆI","ei"],["Æ","a"],["‡","t"],["ɟ","d"],["Γ","l"],["ℓ","l"],["Ⱶ","h"],["Ⱨ","m"],["ʒ","z"],["Ꞩ","z/s"],["ᚠ","f"],["∝","o"],["<","k"],["Ɛ","e"],["[H]","ch"],["I:","i"],["·"," "]];
function fromWriter(t){ let s=t; for(const [a,b] of WRITER_BACK) s=s.split(a).join(b); return s.toLowerCase(); }
function fromRunes(t, rtl){ let a=[...t]; if(rtl) a.reverse(); return a.map(c=>RUNE_BACK[c]!==undefined?RUNE_BACK[c]:c).join("").replace(/\s+/g," "); }
function upd(){
  const t=document.getElementById("enc-in").value, sw=document.getElementById("enc-sw").checked;
  document.getElementById("enc-w").textContent=toWriter(t,sw);
  const r=toRunes(t);
  document.getElementById("enc-r").textContent=r;
  document.getElementById("enc-rm").textContent=r;
  const d=document.getElementById("dec-in").value, rtl=document.getElementById("dec-rtl").checked;
  document.getElementById("dec-out").textContent = /[ᚠ-ᛰ]/.test(d) ? fromRunes(d, rtl) : fromWriter(d);
}
["enc-in","enc-sw","dec-in","dec-rtl"].forEach(id=>document.getElementById(id).addEventListener("input",upd));
upd();
"""

BODY = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Châtelard station poster: runes, mirror-script German and Chinese</title>
<style>__STYLE__</style>
</head>
<body>
<div class="wrap">

<h1>Poster found at Châtelard station: runes, mirror-script German and Chinese</h1>
<p class="sub">Source: r/codes post <a href="https://www.reddit.com/r/codes/comments/1m1lrps/found_placated_in_chatelard_a_moutain_train/">"Found placated in Chatelard, a moutain train station at the Switzerland-France border."</a> by u/nightcrawleress, 16 July 2025, flaired <i>Unsolved</i>. Two photos: the sheet taped to a wall, and a flat scan.</p>

<div class="verdict">
<p><b>Short answer:</b> this is not a cipher, and it can be read. It is a hand-lettered notice by the <b>same author</b> as the sheet in <a href="https://doranchak.github.io/misc-crypto-mysteries/weird-message-from-a-strange-guy/">"Weird message from a strange guy"</a> (r/codes, July 2026), which is already in this collection. The two sheets share the same frame, the same home-made alphabet, the same rune trick and the same Chinese song. Everything on the sheet is one of these:</p>
<p>1. <b>German in the writer's own alphabet</b> (Æ = A/E, ⊗E = E/O, ‡ = T, ɟ = D, Γ = L, Þ = CH, Ⱶ = H, Ⱨ = M, ʒ = Z…). The spelling is phonetic and the grammar broken, but the nine body lines read:</p>
<blockquote class="read"><span class="de">Wenn zu habe anrufen an Herrn Ménard Ludovic ab [Samstag 9. Sept. 2023] Knabenschiessen zu 10h28 sagen: „Jo, nach Kauf(t): Kompromiss des Frist drei Monat, die Partei(l) werden(k) sehn“ auf(t) Frau Li Verstand. Wiederruf(s)brief manchmal zu mehrere nächste drei Monat.</span><br>
"When [I] have to call Mr Ménard Ludovic — from Saturday 9 September 2023, the Knabenschiessen [weekend], at 10:28 — [they] say: 'Yes, after the purchase: a compromise on the deadline, three months; the parties will see' — on Mrs Li's understanding(?). Letter of revocation, sometimes, for several — the next three months."</blockquote>
<p>2. <b>Runes:</b> under every German line, the same line again in <b>mirror-image Elder Futhark written right to left</b>. Even "10h28" comes out as "8SH01". The runes add nothing new, but they confirm doubtful letters.</p>
<p>3. <b>Frame:</b> the date <b>Tuesday 22 April 2025</b> (2025 ÆPRIΓ 22 · ɟI:ÆNS‡ÆG = Dienstag, with the Mars sign ♂ for Tuesday), a number block (N' VD 240300406 · 1 + 800 € · P11.010…), and side columns carrying the author's fixed slogan, <i>"Aufrechterhaltung beruht … Es [ist] die Maximisierung der Kontinuität der Sache zu erreichen"</i>.</p>
<p>4. <b>Chinese:</b> the left column has lines of 敢问路在何方, the 1986 <i>Journey to the West</i> theme song. The right column is the writer's own verse riff on it, so OP's "gibberish" guess was wrong, and u/QuickSock8674 was right that they are Chinese characters.</p>
<p><b>Not read:</b> two lines in an unidentified cursive script under the title, the title's first and last words, part of the bottom border, and the middle of the date box. See <a href="#unresolved">Still unresolved</a>.</p>
</div>

<nav class="toc"><b>Contents</b>
<ol>
<li><a href="#explorer">Interactive explorer</a></li>
<li><a href="#transcript">Full transcript, in reading order</a></li>
<li><a href="#translation">Reading and translation of the German</a></li>
<li><a href="#key">The writer's alphabet and the rune copies</a></li>
<li><a href="#tool">Encoder / decoder</a></li>
<li><a href="#chinese">The Chinese columns</a></li>
<li><a href="#compare">Same author: comparison with "Weird message from a strange guy"</a></li>
<li><a href="#unresolved">Still unresolved</a></li>
<li><a href="#method">How this was read</a></li>
<li><a href="#sources">Sources and credits</a></li>
</ol></nav>

<h2 id="explorer">Interactive explorer</h2>
<p class="hint">Hover over any part of the sheet to see an enlarged crop, the glyphs as written, the reading and a translation. <b>Click</b> to pin a region (click again or press <kbd>Esc</kbd> to release). <kbd>←</kbd>/<kbd>→</kbd> step through the regions in reading order. Rune-line crops are mirrored automatically so that the runes read normally, left to right; untick "mirror crop" to see them as drawn.</p>
<div class="toolbar" id="toolbar"></div>
<div class="explorer">
  <div class="stage" id="stage">
    <img id="page" src="poster_scan.jpg" alt="The sheet: a gridded border of runes, Latin-like letters and Chinese, an arched title, two cursive lines, and nine pairs of German and rune lines">
    <svg id="ov" viewBox="0 0 1932 2700" preserveAspectRatio="none" aria-hidden="true">
      <defs>
        <mask id="spotmask" maskUnits="userSpaceOnUse" x="0" y="0" width="1932" height="2700">
          <rect x="0" y="0" width="1932" height="2700" fill="white"/>
          <g id="spothole"></g>
        </mask>
      </defs>
      <rect id="dim" x="0" y="0" width="1932" height="2700" fill="rgba(20,20,30,.55)" mask="url(#spotmask)" style="display:none"/>
      <g id="outlines"></g>
      <g id="activeg"></g>
    </svg>
    <canvas id="loupe" width="440" height="440"></canvas>
  </div>
  <aside class="panel" id="panel">
    <div class="hd">
      <span class="nm" id="p-name">Hover over the sheet</span>
      <span class="tag" id="p-tag" style="display:none"></span>
      <span class="conf na" id="p-conf" style="display:none"></span>
      <span class="pinmsg" id="p-pin"></span>
    </div>
    <canvas id="zoom" width="520" height="200"></canvas>
    <div class="zoomctl">
      <label><input type="checkbox" id="flip"> mirror crop (makes the rune lines read left→right)</label>
      <span id="p-dims"></span>
    </div>
    <div class="fld"><div class="k">As written (glyph transcription)</div><div class="v g big" id="p-glyphs">–</div></div>
    <div class="fld"><div class="k">Reading</div><div class="v big" id="p-reading">–</div></div>
    <div class="fld"><div class="k">English</div><div class="v" id="p-en">–</div></div>
    <div class="fld"><div class="k">Notes</div><div class="v small" id="p-notes">–</div></div>
    <div class="navrow">
      <button id="prev" title="previous (←)">◀</button>
      <select id="jump"></select>
      <button id="next" title="next (→)">▶</button>
    </div>
  </aside>
</div>

<h2 id="transcript">Full transcript, in reading order</h2>
<p class="hint">Hover over or click a row to highlight its area in the explorer. In "As written", <span class="g">·</span> separates words, <span class="g">N̲</span> is the writer's box-shaped N with a + inside, and (?) marks uncertain readings.</p>
<table id="tx">
  <thead><tr><th>#</th><th>Area</th><th>As written</th><th>Reading</th><th>English</th><th>Conf.</th></tr></thead>
  <tbody></tbody>
</table>

<h2 id="translation">Reading and translation of the German</h2>
<table>
<thead><tr><th>Line</th><th>As written</th><th>Normalised German</th><th>English</th></tr></thead>
<tbody>__TRANSROWS__</tbody>
</table>
<p>Read as one piece, the body looks like a <b>note about a phone call and a contract dispute</b>. The writer had to call a Mr Ménard Ludovic, timed to the Knabenschiessen weekend of 2023 (Saturday 9 September, 10:28). The quoted reply, "yes, after the purchase", proposes a compromise on a three-month notice period, "the parties will see". Then come Mrs Li, a letter of revocation (<i>Widerruf</i>), and "the next three months" again. The title would roughly be "[?] Französin auf Kontrakt" ("[?] Frenchwoman on contract"). The sheet itself is dated Tuesday 22 April 2025 and was found taped up at Châtelard in July 2025. Like the 2026 sheet's notes about selling a flat, it reads as the writer's personal paperwork turned into a poster, not as a puzzle with a hidden answer.</p>
<p class="small">Grammar caveat: the writer leaves out subjects and inflections ("Wenn zu habe anrufen", "drei Monat"). The English adds the minimum needed to make sense and marks guesses with (?). The name order "Ménard Ludovic" (surname first) is common on French forms. Nothing beyond what is written on the sheet was looked up about the people named.</p>

<h2 id="key">The writer's alphabet and the rune copies</h2>
<div class="two">
<div>
<h3>"Latin" letters (the big lettering)</h3>
<table class="key">
<thead><tr><th>Glyph</th><th>Value</th><th>Evidence on this sheet (and the 2026 sheet)</th></tr></thead>
<tbody>
<tr><td class="g">Æ</td><td>A, Ä; E in WÆNN and in ÆI = ei</td><td><span class="g">ⱵÆB⊗E</span> habe, <span class="g">ÆN̲RUᚠ⊗EN̲</span> anrufen, <span class="g">ɟRÆI</span> drei, <span class="g">WÆN̲N̲</span> wenn; dates <span class="g">ÆPRIΓ</span></td></tr>
<tr><td class="g">⊗E</td><td>E, O, Ö: a circled X fused with E, used for any mid vowel</td><td><span class="g">Ⱶ⊗ERN̲</span> Herrn, <span class="g">K⊗EⱧPR⊗EⱧISS</span> Kompromiss, <span class="g">Ⱨ⊗EN̲Æ‡</span> Monat, <span class="g">FRÆN̲Ꞩ⊗EꞨIN̲</span> Französin. The rune copies have ᛖ or ᛟ here.</td></tr>
<tr><td class="g">Ɛ</td><td>E (in the border columns and rows)</td><td><span class="g">ƐS</span> es, <span class="g">ɟƐR</span> der</td></tr>
<tr><td class="g">N̲</td><td>N (box-shaped, with a + or ↑ inside)</td><td><span class="g">WÆN̲N̲</span>, <span class="g">UN̲S⊗ER⊗ER</span></td></tr>
<tr><td class="g">‡</td><td>T (a stem with two crossbars, often an arrow on top)</td><td><span class="g">FRIS‡</span> Frist, <span class="g">KÆÜᚠ‡</span> kauft, <span class="g">ɟI:ÆNS‡ÆG</span> Dienstag</td></tr>
<tr><td class="g">ɟ</td><td>D (stem with hooked foot; also a c or ∂ with an arrow ascender)</td><td><span class="g">ɟRÆI</span> drei, <span class="g">ɟ⊗ES</span> des, <span class="g">ⱧÆN̲ÆRɟ</span> Ménard, <span class="g">ΓUɟ⊗EVIC</span> Ludovic</td></tr>
<tr><td class="g">Γ, ℓ</td><td>L (ℓ = with a loop)</td><td><span class="g">ΓUɟ⊗EVI<</span> Ludovic, <span class="g">ℓI</span> Li, <span class="g">ⱧÆNSÞⱧÆℓ</span> manchmal, <span class="g">ÆPRIΓ</span> April</td></tr>
<tr><td class="g">Þ</td><td>CH (stem with a triangular flag); S+Þ = SCH</td><td><span class="g">KN̲ÆB⊗EN̲SÞIÆß⊗EN̲</span> Knabenschiessen, <span class="g">ⱧÆNSÞⱧÆℓ</span> manchmal, <span class="g">N̲ÆÞ</span> nach</td></tr>
<tr><td class="g">[H]</td><td>CH (H between brackets; border columns)</td><td><span class="g">ÆUᚠRƐ[H]‡ƐR…</span> Aufrechter-, <span class="g">SƐ[H]Ɛ</span> Sache</td></tr>
<tr><td class="g">Ⱶ</td><td>H (stem with a barred box and an arrow ascender)</td><td><span class="g">ⱵÆB⊗E</span> habe, <span class="g">Ⱶ⊗ERN̲</span> Herrn, <span class="g">10Ⱶ28</span></td></tr>
<tr><td class="g">Ⱨ</td><td>M (bow-tie M)</td><td><span class="g">Ⱨ⊗EN̲Æ‡</span> Monat, <span class="g">K⊗EⱧPR⊗EⱧISS</span></td></tr>
<tr><td class="g">ʒ, Ꞩ</td><td>Z or S (ʒ is the S-rune with an arrow descender)</td><td><span class="g">ʒÜ</span> zu, <span class="g">FRÆN̲Ꞩ⊗EꞨIN̲</span> Französin, <span class="g">ʒ⊗EWI:Ɛ</span> sowie</td></tr>
<tr><td class="g">ß</td><td>SS / ß (a capital-B shape)</td><td><span class="g">…SÞIÆß⊗EN̲</span> -schiessen (the rune copy has two ᛊ)</td></tr>
<tr><td class="g">ᚠ</td><td>F (the fehu rune used as a letter)</td><td><span class="g">ÆN̲RUᚠ⊗EN̲</span> anrufen, <span class="g">BRIÆᚠ</span> Brief</td></tr>
<tr><td class="g">∝</td><td>O (diamond with two legs; border columns)</td><td><span class="g">K∝N̲‡I:NUI:‡Æ‡</span> Kontinuität</td></tr>
<tr><td class="g">X</td><td>X / G (the G-rune shape; NÆXTE = "nächste")</td><td><span class="g">N̲ÆX‡⊗E</span> nächste (rune copy ᚾᛖᚷᛏᛖ), <span class="g">ⱧÆXI:ⱧI:SI:ƐRUNG</span> Maximisierung</td></tr>
<tr><td class="g">&lt;, K</td><td>C / K</td><td><span class="g">ΓUɟ⊗EVI·&lt;</span> Ludovic, <span class="g">KÆÜᚠ‡</span> kauft</td></tr>
<tr><td class="g">V ↔ W</td><td>swapped, as a French speaker might</td><td><span class="g">VÆRɟÆN̲</span> werden, <span class="g">WÆRS‡ÆN̲ɟ</span> Verstand</td></tr>
<tr><td class="g">I:, ·I·</td><td>I (dots are decoration)</td><td><span class="g">FRI·S‡</span>, <span class="g">ɟRÆ·I</span></td></tr>
<tr><td class="g">↑ ↓</td><td>arrow-heads = ascenders and descenders</td><td>h, b, d, t get ↑ (as in lower-case handwriting); z gets ↓. This settles a question left open on the 2026 sheet, where ↑ had been taken as a possible T.</td></tr>
<tr><td class="g">·</td><td>word separator</td><td>everywhere</td></tr>
</tbody></table>
</div>
<div>
<h3>Rune lines: mirror copies</h3>
<p>Each rune line repeats the German line directly above it. It is written <b>right to left</b>, and every rune is drawn <b>mirror-image</b>, so the whole line is a mirror image of an ordinary left-to-right Futhark line. Flip it horizontally (the explorer does this) and it reads normally. The digits are mirrored too: "10h28" appears as "8SH01".</p>
<table class="key">
<thead><tr><th>Rune</th><th>Value</th><th>Seen in</th></tr></thead>
<tbody>
<tr><td class="g">ᚨ</td><td>A</td><td>HABE, ANRUFEN, MONAT</td></tr>
<tr><td class="g">ᛒ</td><td>B</td><td>HABE, BRIEF</td></tr>
<tr><td class="g">ᚲ</td><td>K / C</td><td>KOMPROMISS, LUDOWIK, KAUFT</td></tr>
<tr><td class="g">ᛞ</td><td>D</td><td>DES, DIE, DRAI, MANARD</td></tr>
<tr><td class="g">ᛖ</td><td>E</td><td>WENN, HERN, DES</td></tr>
<tr><td class="g">ᚠ</td><td>F</td><td>ANRUFEN, FRIST, FRAU</td></tr>
<tr><td class="g">ᚷ</td><td>G (and the writer's X)</td><td>SAGEN, NEGTE (= nächste)</td></tr>
<tr><td class="g">ᚺ</td><td>H</td><td>HABE, HERN, MHERER, 10H28</td></tr>
<tr><td class="g">ᛁ</td><td>I</td><td>DIE, FRIST, LI</td></tr>
<tr><td class="g">ᛃ</td><td>J</td><td>JE/JO (line 4)</td></tr>
<tr><td class="g">ᛚ</td><td>L (sometimes with a loop)</td><td>LUDOWIK, LI, PARTEIL, MANSHMAL</td></tr>
<tr><td class="g">ᛗ</td><td>M</td><td>MONAT, MANARD, MHERER</td></tr>
<tr><td class="g">ᚾ</td><td>N (looks like an X with an extra stave)</td><td>WENN, ANRUFEN, MONAT</td></tr>
<tr><td class="g">ᛟ</td><td>O (for the ⊗E letter where it means O)</td><td>KOMPROMISS, MONAT, LUDOWIK</td></tr>
<tr><td class="g">ᛈ</td><td>P</td><td>KOMPROMISS, PARTEIL</td></tr>
<tr><td class="g">ᚱ</td><td>R</td><td>ANRUFEN, HERN, DRAI</td></tr>
<tr><td class="g">ᛊ</td><td>S, and Z</td><td>DES, FRIST, ZU (ᛊᚢ), SEHN</td></tr>
<tr><td class="g">ᛏ</td><td>T</td><td>FRIST, MONAT, KAUFT</td></tr>
<tr><td class="g">ᚢ</td><td>U</td><td>ZU, ANRUFEN, FRAU</td></tr>
<tr><td class="g">ᚹ</td><td>W / V</td><td>WENN, WERSTAND, LUDOWIK</td></tr>
<tr><td class="g">ᚦ-like flag</td><td>CH</td><td>KNEBENS(CH)IESSEN, NA(CH)</td></tr>
</tbody></table>
<p class="small">Credit: u/ProblemsUnsolved transcribed all nine rune lines in the thread. u/razorhack spotted that "the lines of Futhark is transliterated over" ("Wænn thu ræde…"), and OP u/nightcrawleress noticed the right-to-left direction ("check the 10h28").</p>
</div>
</div>

<h2 id="tool">Encoder / decoder</h2>
<div class="two tool">
<div class="card">
<h3>German → the writer's two scripts</h3>
<textarea id="enc-in">Wenn zu habe anrufen an Herrn Menard Ludovic</textarea>
<label class="small"><input type="checkbox" id="enc-sw"> swap V/W (the writer does this in some words: VÆRɟÆN = werden)</label>
<div class="lbl">Writer's Latin alphabet (Unicode stand-ins)</div><div class="out g" id="enc-w"></div>
<div class="lbl">Elder Futhark, normal (left to right)</div><div class="out g" id="enc-r"></div>
<div class="lbl">As on the sheet: mirrored, right to left</div><div class="out g"><span class="mirror" id="enc-rm"></span></div>
</div>
<div class="card">
<h3>Decode runes or the writer's letters</h3>
<textarea id="dec-in">ᚹᛖᚾᚾ · ᛊᚢ · ᚺᚨᛒᛖ · ᚨᚾᚱᚢᚠᛖᚾ</textarea>
<label class="small"><input type="checkbox" id="dec-rtl"> my rune text is in the sheet's right-to-left order</label>
<div class="lbl">Plain letters</div><div class="out" id="dec-out"></div>
<p class="small">Paste runes (ᚠ–ᛰ) or the stand-in letters used on this page (Æ, ⊗E, ‡, ɟ, Γ, Þ, Ⱶ, Ⱨ, ʒ, Ꞩ…). Runes typed from the sheet left to right as they appear come out reversed, so tick the box to reverse them.</p>
</div>
</div>

<h2 id="chinese">The Chinese columns</h2>
<div class="two">
<div class="card">
<h3>Left column: the <i>Journey to the West</i> song</h3>
<p>The left column quotes <span class="zh">敢问路在何方</span> ("May I ask where the road is?"), the ending theme of CCTV's 1986 <i>Journey to the West</i> (lyrics by Yan Su, music by Xu Jingqing, sung by Jiang Dawei). It gives the first three lines of verse 1, from <span class="zh">你挑着担，我牵着马</span> ("you carry the load, I lead the horse"), then jumps to the last line of verse 2 (<span class="zh">一路豪歌向天涯</span>, "singing all the way to the ends of the earth", with its repeated <span class="zh">向天涯</span>). Only short fragments are quoted here because the lyrics are copyrighted.</p>
<p class="small">The 2026 sheet quotes the same song in the same place: there, the left column runs through verse 1 and the right column completes it.</p>
</div>
<div class="card">
<h3>Right column: the writer's own riff</h3>
<p class="zh" style="font-size:1.15rem">一番番春秋 一季季冬雨 春去冬来 送走以(一?)天 还是金元明天之(?)蜜甜 风风火火闯大国(?) 秋(?)</p>
<p>"Season upon season, spring and autumn; season after season, winter rain; spring goes and winter comes, seeing off a(nother) day; still the golden … tomorrow is honey-sweet; charging boldly through the great land(?) … autumn(?)"</p>
<p class="small"><span class="zh">一番番春秋</span> echoes the song's <span class="zh">一番番春秋冬夏</span>. <span class="zh">风风火火闯</span> is the start of <span class="zh">风风火火闯九州</span> from <span class="zh">好汉歌</span>, the theme of the 1998 <i>Water Margin</i> series. The rest is the writer's own, and the characters marked (?) are uncertain.</p>
</div>
</div>

<h2 id="compare">Same author: comparison with "Weird message from a strange guy"</h2>
<p>The collection's other sheet with runes <i>and</i> Chinese is <a href="https://doranchak.github.io/misc-crypto-mysteries/weird-message-from-a-strange-guy/">"Weird message from a strange guy"</a> (r/codes <a href="https://www.reddit.com/r/codes/comments/1v3em0s/">1v3em0s</a>, u/TheCrow_of_Judgment, July 2026). There, a man described as "a pretty weird guy" handed the sheet to the poster, who later added that "he's probably just traveling in Europe". Laid side by side, the two sheets are plainly <b>made by the same person to a fixed template</b>.</p>
<h3>What is the same</h3>
<table class="cmp">
<tbody>
<tr><td>Layout</td><td>Both have a ruled grid frame: a 3-row header (date / symbol group with a planet sign / weekday), 3×3 ornamental corner blocks (♀≡ and ᚹƎ cells around a centre symbol), three columns down each side, three rows along the bottom, and a body of alternating "Latin" and rune lines under an arched title.</td></tr>
<tr><td>Alphabet</td><td>Both use the same home-made letters: Æ, ⊗E, box-N, ‡ (T), ɟ (D), Γ (L), Þ (CH), Ⱶ (H), Ⱨ (M), Ꞩ/ʒ (Z/S), ᚠ (F), ∝ (O), and dots on I.</td></tr>
<tr><td>Rune trick</td><td>On both, every German line is repeated beneath it in mirror-image Elder Futhark, right to left, digits included ("35000 €" there, "10h28" here).</td></tr>
<tr><td>Fixed slogan</td><td>Word for word identical side columns: <i>Aufrechterhaltung beruht …</i> (far left), <i>Es die Maximisierung der Kontinui-</i> (inner left), <i>-tät es die Maximisierung der</i> (inner right), <i>Kontinuität der Sache zu erreiche</i> (far right).</td></tr>
<tr><td>Bottom formulas</td><td>Rows A ("… sei es auf persönlicher oder …") and C ("ƐΓΓƐR · … · ɟƐR · … · ʒ⊗EWI:Ɛ") are the same on both sheets. Only row B (the big letters) changes.</td></tr>
<tr><td>Chinese song</td><td>On both, the left Chinese column is <span class="zh">敢问路在何方</span>, the <i>Journey to the West</i> theme.</td></tr>
<tr><td>Date logic</td><td>Both header dates are real and match their weekdays and planet signs: Friday 13 March 2026 with ♀ (Venus = Friday) there, Tuesday 22 April 2025 with ♂ (Mars = Tuesday) here.</td></tr>
<tr><td>Content type</td><td>Both are fragmentary German about the writer's own affairs: money, contracts, deadlines. A woman named Li appears on both: "Frau Li" here, and a possible "LI · LI" signature by the date line there.</td></tr>
</tbody></table>
<h3>What is different</h3>
<table class="cmp">
<thead><tr><th></th><th>This sheet (Châtelard)</th><th>"Weird message from a strange guy"</th></tr></thead>
<tbody>
<tr><td>How found</td><td>Taped to a wall at Châtelard (Valais, Switzerland), a station on the Martigny–Chamonix line at the French border. Posted 16 July 2025.</td><td>Handed to the poster by a stranger. Posted 22 July 2026.</td></tr>
<tr><td>Date on sheet</td><td>Tuesday 22 April 2025 (written about 15 months earlier)</td><td>Friday 13 March 2026, plus Sunday 1 March 2026 in the Chinese sign-off</td></tr>
<tr><td>Header centre</td><td>Numbers: N' VD 240300406 · 1 + 800 € · P11.010.00002…5651</td><td>Words: GIBUÆUɟɟÆ · ꞨKÆɟ⊗EN (Schaden) · a rune row</td></tr>
<tr><td>Under the title</td><td>Two lines of an unidentified cursive script</td><td>A Chinese prose paragraph headed <span class="zh">结论</span> ("conclusion") that parallels the German</td></tr>
<tr><td>Body topic</td><td>A phone call to Mr Ménard Ludovic on the Knabenschiessen weekend (9 Sept 2023), "yes, after the purchase", a compromise on a 3-month deadline, the parties, Mrs Li, a letter of revocation</td><td>Selling a flat or house, house insurance, "damage", a guarantor and 35,000 €, wall and roof repairs, "the spectacular accident"</td></tr>
<tr><td>Bottom row B</td><td>UNS⊗ER⊗ER · ʒWÆI:Γ · PRÆS⊗EꞨ⊗ERIN (unresolved)</td><td>ÆUK · ɟÆN · SPÆ&lt;K‡ÆKU'ΓÆR · UNFÆΓ (auch den spektakulären Unfall)</td></tr>
<tr><td>Right Chinese column</td><td>The writer's own seasons verse, plus a borrowing from 好汉歌</td><td>The rest of the song's verse 1, then four-character idioms (乐极生悲, 物极必反 …)</td></tr>
<tr><td>Drawing</td><td>None. The body is clean, with a small date box in line 3.</td><td>A large circle with three inner circles, a triangle and black arrowheads (yin-yang-like) drawn over the text</td></tr>
<tr><td>Image quality</td><td>A 1932×2700 flat scan plus a wall photo: nearly every letter can be read</td><td>A single 1080×1490 photo, so several areas stayed unresolved</td></tr>
</tbody></table>
<h3>What this sharper copy adds to the 2026 reading</h3>
<ul class="tight">
<li><b>Arrows are ascenders and descenders, not letters.</b> Here ↑ sits on h, b, d and t, and ↓ on z, exactly where lower-case handwriting has them. The 2026 report wondered whether ↑ meant T.</li>
<li><b>The third header row is the weekday in words</b> (ɟI:ÆNS‡ÆG = Dienstag here, FRÆI‡ÆG = Freitag there). The second row holds the day's planet sign, so the 2026 group "ᛉ Γ ᚢ ♀" is "[?] + Venus/Friday".</li>
<li><b>Bottom row C</b> is the same formula on both sheets. This copy reads it ƐΓΓƐR · XI: · WƐÆU · ɟƐR · ⱵI:ΓI:Ꞩ · ʒ⊗EWI:Ɛ, which corrects two letters of the 2026 transcription, though the row still makes no sense to me.</li>
<li><b>The end of the far-left column</b> looks like Ɛ-R-[Ⱶ/Ⱨ]-⊗E-G, so "erhöh-" or "ermög-", rather than the 2026 guess "ERHOGL".</li>
</ul>

<h2 id="unresolved">Still unresolved</h2>
<ul class="tight">
<li><b>The two cursive lines under the title</b> (<span class="g">ψ̆Yˀ prén4n4́gΓ∝</span> / <span class="g">ϙſpu-Δrsſ δ4̄ ni)fo&lt;Arˈ</span>). They are in a third script: small cursive letters with accents, a ψ-like sign and a hooked apostrophe. A plain mirror doesn't help, and I found no convincing match in Greek, Coptic, Gothic, cursive Hebrew, Georgian or Cyrillic handwriting. On the 2026 sheet this space holds a Chinese paragraph, so these lines may be a gloss of the title in another language or script.</li>
<li><b>Title words 1 and 4:</b> <span class="g">ʒWÆI:Γ</span> (Z-W-E-I-L: "zwei/zweite"? a garbled "Schweiz"?) and <span class="g">K⊗EX‡RÆ‡</span> ("Kontrakt"?). The first also appears in bottom row B.</li>
<li><b>Bottom row B</b> <span class="g">PRÆS⊗EꞨ⊗ERIN</span>: a feminine noun in -in. Präsidentin and Professorin don't fit the letters exactly.</li>
<li><b>Bottom rows A (end) and C</b>, the same formulas as on the 2026 sheet, still unread there too.</li>
<li><b>The middle row of the date box</b> (three P/ᚹ shapes and a hooked J) and the symbol group <span class="g">B R ᚲ↗</span> next to the Mars sign.</li>
<li><b>Header numbers:</b> what "N' VD 240300406", "1 + 800 €" and the partly overwritten "P11.010.00002…5651" refer to. I didn't try to trace them.</li>
<li><b>Two small words in the body:</b> <span class="g">J⊗E</span> in line 4 ("jo" = yes, or "je") and <span class="g">ʒ⊗EⱵN̲</span> in line 7 ("sehn" or "zehn"). Neither changes the gist.</li>
</ul>

<h2 id="method">How this was read</h2>
<ul class="tight">
<li>I downloaded both gallery images from i.redd.it at full size and used the flat scan (1932×2700) for all reading. I found the text lines with an ink-density row profile, and enlarged every line pair, column and border cell 1.3–2.6×. I mirrored the rune lines horizontally to read them left to right.</li>
<li>Letter values come from words that can only be one thing: <i>Kompromiss</i>, <i>Frist</i>, <i>drei Monat</i>, <i>Knabenschiessen</i>, <i>Dienstag</i> (22 April 2025 was a Tuesday), <i>SÆMS‡ÆG</i> (9 September 2023 was a Saturday), <i>manchmal</i>. The rune copies confirmed each line letter by letter: D, T, CH, the ß and the V/W swap.</li>
<li>For the frame and the alphabet I compared this sheet region by region with the collection's earlier report on the 2026 sheet. The side-column slogan, rows A and C, the corner blocks, the Futhark mirroring and the song column all coincide.</li>
<li>I checked the dates with Python's calendar and the Knabenschiessen dates with zuerich.com and officeholidays.com. I identified the lyrics by eye and quote them only briefly.</li>
<li>Helper scripts are in <code>work/</code>: <code>regions.py</code> holds the transcription data, <code>build_report.py</code> builds this page, and <code>crop_tools.py</code> does the profiles and crops.</li>
</ul>

<h2 id="sources">Sources and credits</h2>
<ul class="tight">
<li>Post: <a href="https://www.reddit.com/r/codes/comments/1m1lrps/found_placated_in_chatelard_a_moutain_train/">r/codes 1m1lrps</a> by <b>u/nightcrawleress</b> (16 July 2025). The images are <code>poster_scan.jpg</code> (i.redd.it/unnj3d8gdadf1.jpg) and <code>src/poster_on_wall.jpg</code> (i.redd.it/qat2n9fgdadf1.jpg). The post and comment JSON came from the <a href="https://arctic-shift.photon-reddit.com/">Arctic Shift</a> and <a href="https://pullpush.io/">PullPush</a> archives and are kept in <code>src/</code>.</li>
<li>Thread contributors: <b>u/ProblemsUnsolved</b> (full rune transcription and first German reading), <b>u/razorhack</b> (the Futhark lines transliterate the Latin ones), <b>u/QuickSock8674</b> (the side characters are Chinese, 一番番春…), <b>u/ggfishzx</b>, and OP's notes on reading direction and the "10h28" format. One comment was removed and is not recoverable from either archive.</li>
<li>Sibling sheet: <a href="https://doranchak.github.io/misc-crypto-mysteries/weird-message-from-a-strange-guy/">"Weird message from a strange guy"</a> (r/codes 1v3em0s by <b>u/TheCrow_of_Judgment</b>; there, u/Business_Bananana identified the song, u/sebiroth spotted the right-to-left Futhark, and u/Acradimus posted a translation).</li>
<li>Knabenschiessen: <a href="https://www.zuerich.com/en/node/155821">zuerich.com — "Knabenschiessen – a Tradition in Zurich"</a>; <a href="https://www.officeholidays.com/holidays/switzerland/zurich/knabenschiessen">officeholidays.com — Knabenschiessen dates</a>.</li>
</ul>

<footer>Region coordinates in the explorer are pixels of poster_scan.jpg (1932×2700). Built by work/build_report.py.</footer>
</div>

<script>
"use strict";
__GROUPS__
const REG = __REG__;
__EXPLORER__
__TOOL__
</script>
</body>
</html>
"""

# rows of the translation table (from the German-line regions)
import html  # noqa: E402

rows = []
for r in REG:
    if r["g"] != "latin":
        continue
    n = r["id"][3:]
    rows.append(f"<tr><td>{n}</td><td class=\"g\">{html.escape(r['glyphs'])}</td><td>{html.escape(r['reading'])}</td><td>{html.escape(r['en'])}</td></tr>")

out = (BODY.replace("__STYLE__", style)
       .replace("__TRANSROWS__", "\n".join(rows))
       .replace("__GROUPS__", GROUPS_JS)
       .replace("__REG__", json.dumps(REG, ensure_ascii=False, indent=0))
       .replace("__EXPLORER__", explorer)
       .replace("__TOOL__", TOOL_JS))
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(out)
print("wrote", os.path.join(ROOT, "index.html"), len(out), "bytes,", len(REG), "regions")
