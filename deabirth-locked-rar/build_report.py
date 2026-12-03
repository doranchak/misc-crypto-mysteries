"""Build index.html for the DEABIRTH - REAL 'why not.txt' report.

Needs analysis.json (analyze.py), mash_tests.json (mash_tests.py) and
layout_tests.json. Embeds the raw UTF-16 code units of the file as numbers,
because lone surrogates cannot be written into a UTF-8 page.

Run: /opt/homebrew/bin/python3.11 -I build_report.py
"""
import json, os, struct, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
A = json.load(open(os.path.join(HERE, "analysis.json")))
M = json.load(open(os.path.join(HERE, "mash_tests.json")))
L = json.load(open(os.path.join(HERE, "layout_tests.json")))

raw = open(os.path.join(HERE, "source", "why-not.txt"), "rb").read()
units = list(struct.unpack("<%dH" % ((len(raw) - 2) // 2), raw[2:]))
lines, cur = [], []
for u in units:
    cur.append(u)
    if cur[-2:] == [13, 10]:
        lines.append(cur[:-2]); cur = []
lines.append(cur)

# Unicode names for every code point the page may show
names = {}
def add(cp):
    try:
        names["%X" % cp] = unicodedata.name(chr(cp))
    except ValueError:
        pass
for line in lines:
    i = 0
    while i < len(line):
        u = line[i]
        if 0xD800 <= u <= 0xDBFF and i + 1 < len(line) and 0xDC00 <= line[i + 1] <= 0xDFFF:
            add(0x10000 + ((u - 0xD800) << 10) + (line[i + 1] - 0xDC00)); i += 2; continue
        if 0xDC00 <= u <= 0xDFFF:
            add(0x1D400 + (u - 0xDC00))
        elif not (0xD800 <= u <= 0xDBFF):
            add(u)
        i += 1
for cp in list(range(0xFF01, 0xFF5F)) + list(range(0x1D49C, 0x1D4D0)) + [
        0x212C, 0x2130, 0x2131, 0x210B, 0x2110, 0x2112, 0x2133, 0x211B, 0x212F, 0x210A, 0x2134]:
    add(cp)

ARCHIVE = {
    "outer": {"name": "D E A B I R T H - R E A L.rar", "bytes": 3546152, "format": "RAR 4, not encrypted",
              "files": [
                  ["DEABIRTH - REAL.exe", 3423232, "2015-07-27 14:24", "no", "the game (not run or examined)"],
                  ["Doctor Notes.txt", 1520, "2015-07-27 14:17", "no", "the game's instructions: the only button is Y"],
                  ["why ask why.rar", 396859, "2015-07-27 14:56", "no", "stored archive, below"],
              ]},
    "inner": {"name": "why ask why.rar", "format": "RAR 4, file data encrypted, names visible",
              "files": [
                  ["10887522_548015668667369_7439858866578097432_2.png", 15642, "2015-07-22 12:43", "yes", "DBC3AC30"],
                  ["for questions heated.mp3", 385476, "2015-07-22 21:58", "yes", "83F78115"],
                  ["why not.txt", 2100, "2015-07-27 14:44", "yes", "707231F9"],
              ]},
}

DATA = {
    "lines": lines,
    "names": names,
    "analysis": {k: A[k] for k in ("file", "mash_plain", "row_share", "english_home_share",
                                   "mash_freq", "styles", "style_bits", "bit_reads",
                                   "caesar_best", "caesar_null_p95", "caesar_null_max",
                                   "entities_plain", "script_plain", "block_hits",
                                   "script_pairs", "script_orphans", "tail")},
    "mash_tests": M,
    "layouts": L,
    "archive": ARCHIVE,
}

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DEABIRTH - REAL: the locked RAR's “why not.txt”, decoded</title>
<style>
:root{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;--accent:#b4532a;--good:#1f6f43;--good-soft:#e1f1e7;--warn:#c2410c;--warn-soft:#fde7d9;--mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
--c-ascii:#667085;--c-full:#257de0;--c-acc:#00a27f;--c-look:#e76624;--c-script:#8b5cf6;--c-orphan:#d92d20;--c-tib:#b7791f;--c-ent:#475467}
@media (prefers-color-scheme: dark){:root{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;--soft:#22272c;--accent:#e8895c;--good:#6cc08b;--good-soft:#1c3025;--warn:#f0915a;--warn-soft:#3a2418;
--c-ascii:#9aa4af;--c-full:#5aa2f0;--c-acc:#2fc6a1;--c-look:#f08a4b;--c-script:#a78bfa;--c-orphan:#f97066;--c-tib:#e0b050;--c-ent:#a3adb8}}
*{box-sizing:border-box} body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.58 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header,main{max-width:1080px;margin:0 auto;padding:0 24px} header{padding-top:28px} main{padding-bottom:80px}
h1{font-size:26px;margin:0 0 4px} h1 .sub{display:block;font-size:14px;font-weight:400;color:var(--muted);margin-top:4px}
h2{font-size:20px;margin:0 0 6px} h3{font-size:16px;margin:18px 0 4px} section{margin-top:36px} a{color:var(--accent)} p{margin:6px 0 10px}
.status{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:6px 10px;font-weight:600;margin-top:10px}
.plain{font:600 17px/1.7 var(--mono);background:var(--panel);border:1px solid var(--line);border-left:5px solid var(--accent);border-radius:8px;padding:14px 20px;margin:12px 0;white-space:pre-wrap}
.mono{font-family:var(--mono)} .muted{color:var(--muted)} .small{font-size:13px} .wrap{word-break:break-all;white-space:pre-wrap}
ul{margin:6px 0 10px;padding-left:22px} li{margin:4px 0}
.callout{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 18px;margin:12px 0}
.callout.key{border-left:5px solid var(--good)}
table.t{border-collapse:collapse;background:var(--panel);border:1px solid var(--line);width:100%;font-size:14px}
table.t th,table.t td{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
table.t th{background:var(--soft);font-size:12px;color:var(--muted);font-weight:600}
td.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
pre.blob{font:13px/1.5 var(--mono);background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 14px;overflow-x:auto;white-space:pre-wrap;word-break:break-all;margin:8px 0}
.scroll{overflow-x:auto}
figure.photo{margin:10px 0} figure.photo img{max-width:100%;border:1px solid var(--line);border-radius:8px;background:#fff} figure.photo figcaption{font-size:13px;color:var(--muted)}
.two{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:18px} @media(max-width:820px){.two{grid-template-columns:1fr}}
/* file explorer */
.toolbar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:8px 0}
.seg button,.btn{font:13px -apple-system,BlinkMacSystemFont,sans-serif;background:var(--panel);color:var(--ink);border:1px solid var(--line);padding:5px 10px;cursor:pointer}
.seg button:first-child{border-radius:6px 0 0 6px} .seg button:last-child{border-radius:0 6px 6px 0} .seg button+button{border-left:none}
.seg button.on{background:var(--ink);color:var(--bg);border-color:var(--ink)} .btn{border-radius:6px} .btn:hover,.seg button:hover{border-color:var(--accent)}
.legend{display:flex;gap:14px;flex-wrap:wrap;font-size:12px;color:var(--muted);margin:4px 0 8px}
.legend span{display:inline-flex;align-items:center;gap:5px} .legend i{display:inline-block;width:11px;height:11px;border-radius:3px}
.explorer{display:grid;grid-template-columns:minmax(0,1fr) 280px;gap:14px;align-items:start} @media(max-width:860px){.explorer{grid-template-columns:1fr}}
.lines{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:8px 0;overflow-x:auto}
.ln{display:grid;grid-template-columns:44px minmax(0,1fr) 150px;gap:8px;padding:3px 10px;border-bottom:1px dashed var(--line);align-items:start}
.ln:last-child{border-bottom:none} .ln .no{color:var(--muted);font:12px/1.9 var(--mono);text-align:right} .ln .tag{font-size:11.5px;color:var(--muted);line-height:1.5;padding-top:3px}
.glyphs{font:17px/1.7 var(--mono);word-break:break-all;white-space:pre-wrap}
.g{cursor:pointer;border-radius:3px;padding:0 1px} .g:hover,.g.sel{outline:2px solid var(--accent);outline-offset:-1px}
.k-ascii{color:var(--c-ascii)} .k-full{color:var(--c-full)} .k-acc{color:var(--c-acc)} .k-look{color:var(--c-look);font-weight:600}
.k-script{color:var(--c-script)} .k-orphan{color:var(--c-orphan);background:var(--warn-soft)} .k-tib{color:var(--c-tib)} .k-ent{color:var(--c-ent)}
.glyphs.hex{font:12px/1.8 var(--mono)} .glyphs.hex .g{margin-right:4px}
.panel{position:sticky;top:12px;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 14px;font-size:13.5px}
.panel .big{font:44px/1.2 var(--mono);text-align:center;min-height:56px} .panel dl{display:grid;grid-template-columns:86px 1fr;gap:3px 8px;margin:8px 0 0} .panel dt{color:var(--muted)} .panel dd{margin:0;font-family:var(--mono);font-size:12.5px;word-break:break-word}
/* keyboard heat map */
.kbd{display:inline-block;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px 12px}
.krow{display:flex;gap:4px;margin:4px 0} .kk{width:38px;height:38px;border-radius:6px;border:1px solid var(--line);display:flex;flex-direction:column;align-items:center;justify-content:center;font:13px/1.1 var(--mono)}
.kk small{font-size:10px;opacity:.75}
/* chunk strip */
.strip{font:16px/2.1 var(--mono);background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:8px 12px;margin:8px 0;overflow-x:auto;white-space:nowrap}
.strip .rl{display:inline-block;width:58px;color:var(--muted);font-size:12px}
.chunk{display:inline-block;border-radius:5px;padding:0 3px;margin:0 2px 0 0;border:1px solid transparent}
.c-up{background:rgba(37,125,224,.13)} .c-lo{background:rgba(139,92,246,.14)} .c-dg{background:rgba(0,162,127,.15)}
.c-blk{border-color:var(--accent)!important} .orph{color:var(--c-orphan);text-decoration:underline wavy;text-underline-offset:3px}
.cov{display:grid;grid-template-columns:repeat(26,1fr);gap:3px;margin:6px 0} .cov div{text-align:center;font:12px/1.6 var(--mono);border-radius:4px;background:var(--soft)}
.cov div.hit{background:rgba(139,92,246,.22)} .cov div b{display:block;font-weight:400;font-size:10px;color:var(--muted)}
.bar{height:16px;border-radius:3px;background:var(--c-full);display:inline-block;vertical-align:middle}
textarea{width:100%;min-height:110px;font:14px/1.5 var(--mono);background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:8px;padding:8px 10px}
select,input[type=number],input[type=text]{font:13px -apple-system,sans-serif;background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:4px 6px}
.out{font:16px/1.6 var(--mono);background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 12px;min-height:44px;white-space:pre-wrap;word-break:break-all}
</style>
</head>
<body>
<header>
<h1>DEABIRTH - REAL: the locked RAR's “why not.txt”
<span class="sub">r/codes post by <a href="https://www.reddit.com/user/pulpcat/">u/pulpcat</a>, 11 July 2021: <a href="https://www.reddit.com/r/codes/comments/ohzet1/a_tiny_indie_game_had_secret_locked_rar_with_this/">“A tiny indie game had secret locked rar with this text file!”</a> · game: <a href="https://love-merchant-dead-ghost.itch.io/deabirth-real">D E A B I R T H - R E A L</a> by LOVE MERCHANT DEAD GHOST (itch.io, 2015)</span></h1>
<div class="status">Explained: no hidden message. All 24 lines of the 2,100-byte file are accounted for.</div>
</header>
<main>

<section>
<div class="callout key">
<p><b>Answer.</b> The only words in the file are the game's own tagline and the phrase “a new something”. Both are copied from its itch.io page:</p>
<div class="plain">Whats the difference between a Game and a Nightmare anyway?
--a new something--</div>
<p>Everything else is Unicode decoration, and each block can be traced to where it came from:</p>
<ul>
<li><b>Lines 4–6</b>: random keyboard mashing (<span class="mono">asdf… ;lk… jkas…</span>) with each letter swapped for a random look-alike: fullwidth <span class="mono">ｆ</span>, accented <span class="mono">å</span>, Cyrillic <span class="mono">ѕ</span>, Cherokee <span class="mono">Ꮷ</span>, Greek <span class="mono">ϻ</span>, Armenian <span class="mono">յ</span>, NKo <span class="mono">߀</span>…</li>
<li><b>Line 7</b>: the tagline again, in fullwidth “vaporwave” letters written as HTML entities (<span class="mono">&amp;#xff37;&amp;#xff48;…</span>), with one typo: “diffrence”.</li>
<li><b>Lines 8–11</b>: a script-font alphabet (<span class="mono">𝒜ℬ𝒞… 𝒶𝒷𝒸… 0–9</span>) chopped into in-order runs and pasted around. The editor cut some characters in half, leaving 36 broken half-characters (they show as “�”). The halves spell nothing.</li>
<li><b>Lines 12–22</b>: six Tibetan subjoined letters, each with its own code point as a label (<span class="mono">ྑ 0F91 · ྒ 0F92 · … ྖ</span>), copied from a Unicode chart.</li>
</ul>
<p>Mash or a real cipher? An English substitution solver that cracks planted English controls finds nothing in lines 4–6. Of their keys, 59% are on the home row (English: 33%). Common letters e, h, u, w and y never appear. The text doesn't read on Dvorak, Colemak or the Russian layout, or shifted one key over.</p>
</div>
<p class="small muted">Thread context: u/YefimShifrin decoded the HTML-entity line in the comments, and u/pulpcat recognised it as the tagline. Nobody explained the rest. The post's other line, “V sbyybjrq gur ehyrf &lt;3”, is ROT13 for “I followed the rules &lt;3”: the poster's own note, not part of the file.</p>
</section>

<section>
<h2>Where the file comes from</h2>
<p>The game's itch.io download (pay what you want, $0 allowed) is a 3.5 MB RAR. Alongside the game it holds a second archive, <span class="mono">why ask why.rar</span>. That archive is password-protected, but its file list is readable. <b>“why not.txt” is inside it</b>: same size (2,100 bytes) and same CRC-32 (<span class="mono">707231F9</span>) as the file u/pulpcat shared. So the posted file is the exact, unaltered file from the locked archive. The password was not needed for this report and was not looked for. The archive's other two files (a PNG and an MP3) were not shared in the thread and were not examined.</p>
<div class="two">
<div class="scroll"><table class="t" id="tOuter"></table></div>
<div class="scroll"><table class="t" id="tInner"></table></div>
</div>
<p class="small muted">The file pairs with the archive name: “why ask why?” / “why not”. Encoding: UTF-16 LE with a byte-order mark and Windows CRLF line ends. That's 1,049 code units, 36 of them unpaired surrogate halves, which a strict UTF-16 decoder rejects (Python's <span class="mono">decode('utf-16')</span> raises an error).</p>
<figure class="photo"><img src="source/reddit-screenshot.png" alt="Screenshot of the text file posted to Reddit, showing look-alike letters, HTML entities, broken script letters and Tibetan marks" style="max-width:542px"><figcaption>The image in the original post (Reddit would not accept the text itself).</figcaption></figure>
</section>

<section>
<h2>Line-by-line explorer</h2>
<p>Each line of the real file, with every character colour-coded by type. Click a character to see its code point, name, and the plain letter it stands for. Switch views to fold everything to plain letters or to see the raw UTF-16 code units.</p>
<div class="toolbar"><div class="seg" id="viewSeg"><button data-v="glyph" class="on">As written</button><button data-v="plain">Folded to plain letters</button><button data-v="hex">UTF-16 code units</button></div></div>
<div class="legend">
<span><i style="background:var(--c-ascii)"></i>plain ASCII</span><span><i style="background:var(--c-full)"></i>fullwidth Latin</span><span><i style="background:var(--c-acc)"></i>accented Latin</span><span><i style="background:var(--c-look)"></i>look-alike from another script</span><span><i style="background:var(--c-script)"></i>math-script letter</span><span><i style="background:var(--c-orphan)"></i>half of a broken surrogate pair</span><span><i style="background:var(--c-tib)"></i>Tibetan</span>
</div>
<div class="explorer">
<div class="lines" id="lines"></div>
<div class="panel" id="panel"><div class="big" id="pBig">·</div><div class="muted small" id="pHint">Click any character.</div><dl id="pDl"></dl></div>
</div>
</section>

<section>
<h2>Lines 4–6: keyboard mash in look-alike letters</h2>
<p>Map each look-alike back to the letter it imitates, using Unicode's <a href="https://www.unicode.org/Public/security/latest/confusables.txt">confusables table</a> where it lists one. That gives 164 keystrokes:</p>
<pre class="blob" id="mashPlain"></pre>
<p>The same letter is drawn in different ways at random: <span class="mono">a</span> appears in 8 different forms and <span class="mono">s</span> in 2. So the look-alikes are cosmetic, as in online “weird text” generators, and the choice of form carries no key or message. (Reading fullwidth vs. other forms as bits gives only noise; see the tests below.)</p>
<div class="scroll"><table class="t" id="tStyles"></table></div>
<h3>Where the keys sit on a QWERTY keyboard</h3>
<div class="two">
<div><div class="kbd" id="kbd"></div><p class="small muted">Darker = more keystrokes. Home-row keys <span class="mono">a s d f j k l ;</span> make up 97 of 164.</p></div>
<div>
<table class="t" id="tGeo"></table>
<p class="small muted">The English figures come from 2,000 random 164-letter passages of Wikipedia text. Only 1% of passages reach 49% home-row keys. The mash has 59%, and its other keys are mostly the ones next to the home row (p o i r [ ] m n v c). That is how two hands drumming on a keyboard look.</p>
</div></div>
</section>

<section>
<h2>Line 7: the tagline in fullwidth HTML entities</h2>
<pre class="blob" id="entRaw"></pre>
<p>Decoding the entities gives fullwidth letters (<span class="mono">ｆｕｌｌｗｉｄｔｈ</span>). Folding those to ASCII gives:</p>
<div class="plain" id="entPlain"></div>
<p class="small muted">It opens with <span class="mono">&amp;#xfeff;</span> (a byte-order mark written as an entity), and every word gap is a no-break space plus a space. Both are typical of copying text out of a fancy-text website. “diffrence” has lost an <i>e</i>. Line 1 spells it correctly, so this line was typed separately.</p>
</section>

<section>
<h2>Lines 8–11: a script alphabet chopped up and pasted around</h2>
<p>Math-script letters such as <span class="mono">𝒶</span> (U+1D4B6) are outside the Basic Multilingual Plane, so UTF-16 stores each one as two code units: <span class="mono">D835</span> + a low half (<span class="mono">DCB6</span>). A few script letters (<span class="mono">ℬ ℰ ℱ ℋ ℐ ℒ ℳ ℛ ℯ ℊ ℴ</span>) are single old letterlike symbols instead. In these four lines, 36 code units have lost their partner. 30 are low halves without <span class="mono">D835</span> and 6 are lone <span class="mono">D835</span>s. An editor that moves the cursor one code unit at a time does exactly this when you copy, paste or overtype across the middle of a letter. For example, <span class="mono">𝓂 1 \uDCB3</span> is <span class="mono">𝓂𝒳</span> with the <span class="mono">D835</span> of 𝒳 overtyped by “1”.</p>
<p>Fold each letter (and each orphan low half, which in this file always belongs to <span class="mono">D835</span>) to plain text and split it wherever the alphabet order breaks. What's left is a pile of in-order runs:</p>
<div id="strips"></div>
<div class="legend"><span><i class="c-up" style="background:rgba(37,125,224,.35)"></i>A–Z run</span><span><i style="background:rgba(139,92,246,.35)"></i>a–z run</span><span><i style="background:rgba(0,162,127,.35)"></i>0–9 run</span><span><i style="border:1px solid var(--accent)"></i>the block <span class="mono">𝒽𝒾𝒿𝓀𝓁𝓂1𝒳𝒴𝒵234567𝓃ℴ</span>, pasted once per line</span><span><span class="orph">x</span> = orphan half (would-be letter)</span><span>· = lone <span class="mono">D835</span></span></div>
<p>Every run is a slice of <span class="mono">ABC…Z</span>, <span class="mono">abc…z</span> or <span class="mono">0…9</span>. Between them, the four lines contain the complete set of capitals, small letters and digits:</p>
<div id="coverage"></div>
<p>The only things that aren't plain alphabet slices are repeats: <span class="mono">XYZ</span> pasted 8 more times outside the block (once as <span class="mono">XYYZ</span>), a stray <span class="mono">K</span> 11 times, and the 18-character block pasted once into each line. The orphan halves, read in order, are <span class="mono" id="orphanRead"></span>. They are just the letters that happened to sit at the cut points (the first letter of each pasted <span class="mono">XYZ</span> or block), not a message.</p>
</section>

<section>
<h2>Lines 12–22: Tibetan subjoined letters with their code points</h2>
<div class="scroll"><table class="t" id="tTail"></table></div>
<p class="small muted">Each glyph is followed by its own code point in hex. The last one (U+0F96) has no label, so the listing just stops. These are combining marks that normally hang under another Tibetan letter. On their own they render as small marks on a dotted circle, which is why they look like hieroglyphs in the screenshot. Copied from a Unicode chart; no number hides anything.</p>
</section>

<section>
<h2>Readings tested and ruled out</h2>
<div class="scroll"><table class="t" id="tTests"></table></div>
</section>

<section>
<h2>Encoder / decoder</h2>
<div class="two">
<div>
<h3>Decode “why not”-style text</h3>
<p class="small muted">Paste text, or load the original file. HTML entities are decoded. Fullwidth, accented, math-script and look-alike letters are folded to plain ASCII. Broken surrogate halves are marked <span class="orph">x</span> (the letter they would be with D835).</p>
<textarea id="decIn" spellcheck="false" placeholder="Paste text here"></textarea>
<div class="toolbar"><button class="btn" id="decLoad">Load the original why not.txt</button><label class="btn">Open a .txt…<input type="file" id="decFile" accept=".txt,text/plain" style="display:none"></label><span class="small muted" id="decInfo"></span></div>
<div class="out" id="decOut"></div>
<p class="small muted" id="decStats"></p>
</div>
<div>
<h3>Encode text in the same styles</h3>
<textarea id="encIn" spellcheck="false">Whats the difference between a Game and a Nightmare anyway?</textarea>
<div class="toolbar">
<select id="encStyle">
<option value="look">look-alike letters (lines 4–6)</option>
<option value="ent">fullwidth HTML entities (line 7)</option>
<option value="full">fullwidth letters</option>
<option value="script">math-script letters (lines 8–11)</option>
<option value="glitch">math-script, cut in half (glitch)</option>
</select>
<label class="small">seed <input type="number" id="encSeed" value="2015" style="width:76px"></label>
<button class="btn" id="encDl">Download as UTF-16 .txt</button>
</div>
<div class="out" id="encOut"></div>
<p class="small muted">The download writes UTF-16 LE with a BOM, as the original was, so broken halves survive (UTF-8 cannot hold them). Round trip: paste the output into the decoder.</p>
</div>
</div>
</section>

<section>
<h2>Method and files</h2>
<ul class="small">
<li><a href="source/why-not.txt">source/why-not.txt</a>: the file as posted (2,100 bytes, CRC-32 707231F9, identical to the entry in the game's locked archive). <a href="source/reddit-screenshot.png">source/reddit-screenshot.png</a>: the post image.</li>
<li><a href="analyze.py">analyze.py</a>: reads the raw UTF-16 code units (keeping lone surrogates), splits the lines, folds look-alikes and runs the per-line checks → <a href="analysis.json">analysis.json</a>.</li>
<li><a href="mash_tests.py">mash_tests.py</a>: monoalphabetic-substitution solver (simulated annealing on English letter quadgrams) with planted English controls and shuffled nulls, plus QWERTY geometry → <a href="mash_tests.json">mash_tests.json</a>. <a href="layout_tests.py">layout_tests.py</a>: keyboard-layout re-reads → <a href="layout_tests.json">layout_tests.json</a>.</li>
<li><a href="build_report.py">build_report.py</a> writes this page. The game archive was listed with 7-Zip. Only the text files were extracted. The game was not run.</li>
</ul>
</section>
</main>

<script>
const DATA = __DATA__;
const A = DATA.analysis, MT = DATA.mash_tests;
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const hex = (n, w=4) => n.toString(16).toUpperCase().padStart(w, '0');

// ---------------------------------------------------------------- folding
const LOOK = {0x251:'a',0x13E7:'d',0x501:'d',0x455:'s',0x199:'k',0x3F3:'j',0x575:'j',0x26D:'l',0x3C1:'p',0x7C0:'0',0x43B:'n',0x509:'n',0x3FB:'m',
  0x430:'a',0x435:'e',0x43E:'o',0x440:'p',0x441:'c',0x445:'x',0x443:'y',0x4BB:'h',0x456:'i',0x458:'j',0x51B:'q',0x51D:'w',0x3BD:'v',0x3C5:'u',0x262:'G'};
function fold(cp){
  if (LOOK[cp] !== undefined) return LOOK[cp];
  if (cp === 0xA0 || cp === 0x3000) return ' ';
  if (cp === 0xFEFF) return '';
  const s = String.fromCodePoint(cp).normalize('NFKD').replace(/\p{M}/gu, '');
  return s || String.fromCodePoint(cp);   // a bare combining mark (the Tibetan letters) stays as is
}
function klass(cp){
  if (cp >= 0xFF01 && cp <= 0xFF5E) return 'full';
  if (cp >= 0xC0 && cp <= 0xFF) return 'acc';
  if (LOOK[cp] !== undefined) return 'look';
  if ((cp >= 0x1D400 && cp <= 0x1D7FF) || [0x212C,0x2130,0x2131,0x210B,0x2110,0x2112,0x2133,0x211B,0x212F,0x210A,0x2134].includes(cp)) return 'script';
  if (cp >= 0x0F00 && cp <= 0x0FFF) return 'tib';
  return 'ascii';
}
// split a code-unit array into items, keeping orphans
function items(us){
  const out = []; let i = 0;
  while (i < us.length){
    const u = us[i];
    if (u >= 0xD800 && u <= 0xDBFF && i+1 < us.length && us[i+1] >= 0xDC00 && us[i+1] <= 0xDFFF){
      const cp = 0x10000 + ((u - 0xD800) << 10) + (us[i+1] - 0xDC00);
      out.push({units:[u, us[i+1]], cp, kind:'pair', k: klass(cp)}); i += 2; continue;
    }
    if (u >= 0xD800 && u <= 0xDBFF) out.push({units:[u], cp:null, kind:'lone-high', k:'orphan'});
    else if (u >= 0xDC00 && u <= 0xDFFF) out.push({units:[u], cp:null, would:0x1D400 + (u - 0xDC00), kind:'lone-low', k:'orphan'});
    else out.push({units:[u], cp:u, kind:'bmp', k: klass(u)});
    i++;
  }
  return out;
}
const itemPlain = it => it.kind === 'lone-low' ? fold(it.would) : it.kind === 'lone-high' ? '·' : fold(it.cp);
const unescapeNum = s => s.replace(/&#x([0-9a-f]+);/gi, (_, h) => String.fromCodePoint(parseInt(h, 16)))
                          .replace(/&#(\d+);/g, (_, d) => String.fromCodePoint(+d));
function unitsOf(str){ const a = []; for (let i = 0; i < str.length; i++) a.push(str.charCodeAt(i)); return a; }

// ---------------------------------------------------------------- explorer
const TAGS = {0:'game tagline (plain)',2:'subtitle from the itch.io page',3:'keyboard mash, look-alike letters',4:'keyboard mash, look-alike letters',5:'keyboard mash, look-alike letters',
  6:'tagline as fullwidth HTML entities',7:'script alphabet, chopped',8:'script alphabet, chopped',9:'script alphabet, chopped',10:'script alphabet, chopped'};
for (let i = 11; i <= 21; i++) TAGS[i] = (i % 2) ? 'Tibetan subjoined letter' : 'its code point';
let view = 'glyph';
function renderLines(){
  const box = $('lines'); box.innerHTML = '';
  DATA.lines.forEach((us, li) => {
    const row = document.createElement('div'); row.className = 'ln';
    const no = document.createElement('div'); no.className = 'no'; no.textContent = li + 1;
    const g = document.createElement('div'); g.className = 'glyphs' + (view === 'hex' ? ' hex' : '');
    const tag = document.createElement('div'); tag.className = 'tag'; tag.textContent = TAGS[li] || (us.length ? '' : '(blank)');
    if (view === 'plain' && li === 6){
      const s = unescapeNum(String.fromCharCode(...us));
      g.textContent = [...s].map(c => fold(c.codePointAt(0))).join('');
      g.className += ' k-ascii';
    } else {
      items(us).forEach(it => {
        const sp = document.createElement('span'); sp.className = 'g k-' + (li === 6 && view !== 'hex' ? 'ent' : it.k);
        if (view === 'hex') sp.textContent = it.units.map(u => hex(u)).join(' ');
        else if (view === 'plain') sp.textContent = itemPlain(it);
        else sp.textContent = it.kind === 'pair' || it.kind === 'bmp' ? String.fromCodePoint(it.cp) : '�';
        if (it.k === 'tib' && view === 'glyph') sp.textContent = '◌' + sp.textContent;
        sp.onclick = () => { document.querySelectorAll('.g.sel').forEach(e => e.classList.remove('sel')); sp.classList.add('sel'); showPanel(it, li); };
        g.appendChild(sp);
      });
    }
    row.append(no, g, tag); box.appendChild(row);
  });
}
function showPanel(it, li){
  const dl = $('pDl'); $('pHint').textContent = 'Line ' + (li + 1);
  let rows = [['code units', it.units.map(u => hex(u)).join(' ')]];
  if (it.kind === 'lone-high'){
    $('pBig').textContent = '�';
    rows.push(['what', 'lone high surrogate: its low half was cut away']);
  } else if (it.kind === 'lone-low'){
    $('pBig').textContent = '�';
    rows.push(['what', 'lone low surrogate: its D835 was cut away']);
    rows.push(['with D835', 'U+' + hex(it.would, 5) + ' ' + String.fromCodePoint(it.would)]);
    rows.push(['name', DATA.names[hex(it.would, 1)] || '?']);
    rows.push(['stands for', fold(it.would)]);
  } else {
    $('pBig').textContent = (it.k === 'tib' ? '◌' : '') + String.fromCodePoint(it.cp);
    rows.push(['code point', 'U+' + hex(it.cp, it.cp > 0xFFFF ? 5 : 4)]);
    rows.push(['name', DATA.names[hex(it.cp, 1)] || '?']);
    rows.push(['type', {ascii:'ASCII',full:'fullwidth Latin',acc:'accented Latin',look:'look-alike from another script',script:'math-script letter',tib:'Tibetan'}[it.k]]);
    rows.push(['stands for', JSON.stringify(fold(it.cp))]);
  }
  dl.innerHTML = rows.map(([a, b]) => `<dt>${esc(a)}</dt><dd>${esc(b)}</dd>`).join('');
}
document.querySelectorAll('#viewSeg button').forEach(b => b.onclick = () => {
  document.querySelectorAll('#viewSeg button').forEach(x => x.classList.toggle('on', x === b)); view = b.dataset.v; renderLines();
});
renderLines();

// ---------------------------------------------------------------- archive tables
function archTable(id, arc, inner){
  const h = inner ? ['file', 'bytes', 'modified', 'encrypted', 'CRC-32'] : ['file', 'bytes', 'modified', 'encrypted', 'note'];
  $(id).innerHTML = `<tr><th colspan="5">${esc(arc.name)} <span style="font-weight:400">(${esc(arc.format)})</span></th></tr><tr>${h.map(x => `<th>${x}</th>`).join('')}</tr>` +
    arc.files.map(f => `<tr${f[0] === 'why not.txt' ? ' style="background:var(--good-soft)"' : ''}><td class="mono small" style="word-break:break-all">${esc(f[0])}</td><td class="num">${f[1].toLocaleString('en')}</td><td class="small">${f[2]}</td><td>${f[3]}</td><td class="small mono">${esc(f[4])}</td></tr>`).join('');
}
archTable('tOuter', DATA.archive.outer, false); archTable('tInner', DATA.archive.inner, true);

// ---------------------------------------------------------------- mash
(function(){
  const t = A.mash_plain.join(' / ');
  $('mashPlain').innerHTML = esc(t).replace(/(asdf|adsf|;lk|;ld|jkas|lkm|lkg|lkd)/g, '<mark style="background:var(--warn-soft);color:inherit">$1</mark>');
  const st = A.styles;
  $('tStyles').innerHTML = '<tr><th>letter</th><th>forms used (count)</th><th>letter</th><th>forms used (count)</th></tr>' +
    (() => { const ks = Object.keys(st); const half = Math.ceil(ks.length / 2); let h = '';
      for (let i = 0; i < half; i++){ h += '<tr>' + [ks[i], ks[i + half]].map(k => k === undefined ? '<td></td><td></td>' :
        `<td class="mono"><b>${k}</b></td><td class="mono">${Object.entries(st[k]).map(([g, n]) => `<span title="U+${hex(g.codePointAt(0))}" style="font-size:17px">${esc(g)}</span><span class="muted small">×${n}</span>`).join(' &nbsp;')}</td>`).join('') + '</tr>'; }
      return h; })();
  // keyboard heat map
  const rows = ['1234567890-=', 'qwertyuiop[]', "asdfghjkl;'", 'zxcvbnm,./'], off = [0, 18, 28, 46];
  const f = A.mash_freq, max = Math.max(...Object.values(f));
  $('kbd').innerHTML = rows.map((r, i) => `<div class="krow" style="margin-left:${off[i]}px">` + [...r].map(c => {
    const n = f[c] || 0, a = n / max;
    return `<div class="kk" style="background:rgba(231,102,36,${(0.08 + 0.85 * a).toFixed(2)});${a > 0.55 ? 'color:#fff' : ''}">${esc(c)}${n ? `<small>${n}</small>` : ''}</div>`; }).join('') + '</div>').join('');
  const g = MT.geometry;
  const pct = x => (100 * x).toFixed(0) + '%';
  $('tGeo').innerHTML = `<tr><th>measure</th><th>mash</th><th>English text</th></tr>
   <tr><td>home-row share</td><td class="num"><b>${pct(g.mash_home)}</b></td><td class="num">${pct(g.english_home_mean)} (99th pct ${pct(g.english_home_p99)})</td></tr>
   <tr><td>letters e, h, u, w, y, b</td><td class="num"><b>0</b></td><td class="num">≈ 28% of letters</td></tr>
   <tr><td>t (2nd commonest English letter)</td><td class="num"><b>1</b></td><td class="num">≈ 9%</td></tr>
   <tr><td>hand alternation</td><td class="num">${pct(g.mash_alt)}</td><td class="num">${pct(g.english_alt_mean)}</td></tr>
   <tr><td>mean key-to-key distance</td><td class="num">${g.mash_step.toFixed(2)} keys</td><td class="num">${g.english_step_mean.toFixed(2)}; shuffled mash ${g.shuffle_step_mean.toFixed(2)}</td></tr>`;
})();

// ---------------------------------------------------------------- entities
$('entRaw').textContent = String.fromCharCode(...DATA.lines[6]);
$('entPlain').textContent = A.entities_plain.replace(/ {2,}/g, ' ');

// ---------------------------------------------------------------- script strips
(function(){
  const succ = (a, b) => /[A-Z]/.test(a) && /[A-Z]/.test(b) || /[a-z]/.test(a) && /[a-z]/.test(b) || /[0-9]/.test(a) && /[0-9]/.test(b) ? b.charCodeAt(0) === a.charCodeAt(0) + 1 : false;
  const cls = c => /[A-Z]/.test(c) ? 'c-up' : /[a-z]/.test(c) ? 'c-lo' : /[0-9]/.test(c) ? 'c-dg' : '';
  const BLOCK = [0xDCBD,0xD835,0xDCBE,0xD835,0xDCBF,0xD835,0xDCC0,0xD835,0xDCC1,0xD835,0xDCC2,0x31,0xDCB3,0xD835,0xDCB4,0xD835,0xDCB5,0x32,0x33,0x34,0x35,0x36,0x37,0xD835,0xDCC3,0x2134,0xD835];
  let html = '', counts = {}, orphans = [];
  for (let li = 7; li <= 10; li++){
    const us = DATA.lines[li];
    // mark which unit indices are inside the block
    let bstart = -1;
    for (let i = 0; i + BLOCK.length <= us.length; i++) if (BLOCK.every((v, j) => us[i + j] === v)){ bstart = i; break; }
    let pos = 0; const its = items(us).map(it => { const r = Object.assign({}, it, {u0: pos}); pos += it.units.length; return r; });
    // group into runs
    const runs = []; let cur = null;
    its.forEach(it => {
      const c = itemPlain(it), inBlk = bstart >= 0 && it.u0 >= bstart && it.u0 < bstart + BLOCK.length;
      if (c.trim() && c !== '·') counts[c] = (counts[c] || 0) + 1;
      if (it.kind === 'lone-low') orphans.push(c);
      const prev = cur && cur.items.length ? itemPlain(cur.items[cur.items.length - 1]) : null;
      if (cur && cur.blk === inBlk && (inBlk || (prev && succ(prev, c)))) cur.items.push(it);
      else { cur = {items: [it], blk: inBlk}; runs.push(cur); }
    });
    html += `<div class="strip"><span class="rl">line ${li + 1}</span>` + runs.map(r => {
      const first = itemPlain(r.items.find(x => x.kind !== 'lone-high') || r.items[0]);
      return `<span class="chunk ${r.blk ? 'c-blk' : cls(first)}">` + r.items.map(it => {
        const c = itemPlain(it);
        return it.kind === 'lone-low' ? `<span class="orph" title="orphan low half ${hex(it.units[0])}">${esc(c)}</span>` : it.kind === 'lone-high' ? '<span class="orph" title="lone D835">·</span>' : esc(c === ' ' ? '␠' : c);
      }).join('') + '</span>';
    }).join('') + '</div>';
  }
  $('strips').innerHTML = html;
  const cov = alph => '<div class="cov">' + [...alph].map(c => `<div class="${counts[c] ? 'hit' : ''}">${c}<b>${counts[c] || 0}</b></div>`).join('') + '</div>';
  $('coverage').innerHTML = cov('ABCDEFGHIJKLMNOPQRSTUVWXYZ') + cov('abcdefghijklmnopqrstuvwxyz') + '<div class="cov" style="grid-template-columns:repeat(26,1fr)">' + [...'0123456789'].map(c => `<div class="${counts[c] ? 'hit' : ''}">${c}<b>${counts[c] || 0}</b></div>`).join('') + '</div>' +
    '<p class="small muted">Each cell: the character and how many times it occurs in lines 8–11 (orphan halves counted as the letter they would be). All 62 are present.</p>';
  $('orphanRead').textContent = orphans.join('');
})();

// ---------------------------------------------------------------- tail
$('tTail').innerHTML = '<tr><th>line</th><th>glyph</th><th>code point</th><th>Unicode name</th><th>label on the next line</th></tr>' +
  A.tail.map((t, i) => `<tr><td class="num">${12 + 2 * i}</td><td style="font-size:22px">◌${t.glyph}</td><td class="mono">U+${t.cp}</td><td class="small">${esc(t.name)}</td><td class="mono">${t.label ? esc(t.label) + (t.label_matches ? ' ✓ same' : '') : '<span class="muted">(none: file ends)</span>'}</td></tr>`).join('');

// ---------------------------------------------------------------- tests
(function(){
  const c = MT.controls, n = MT.shuffled_nulls;
  const rows = [
    ['Monoalphabetic substitution of English (lines 4–6, 22 symbols)', `Annealing solver, English quadgrams. Mash best ${MT.mash.per_quad.toFixed(2)} per quadgram; shuffled mash ${Math.min(...n).toFixed(2)} … ${Math.max(...n).toFixed(2)}; planted English controls ${c.map(x => x.per_quad.toFixed(2)).join(', ')} (recovered ${c.map(x => Math.round(100 * x.char_acc) + '%').join(', ')}). The mash scores just above the shuffled nulls (repeated rolls like asdf help a little) and far below English. Its "best" output: <span class="mono small">${esc(MT.mash.best_text.slice(0, 60))}…</span>`, 'no'],
    ['Caesar shifts and Atbash on the folded letters', `All 26 shifts scored by English word hits: best ${A.caesar_best[0].hits} (shift ${A.caesar_best[0].shift}); shuffled letters reach ${A.caesar_null_p95} at the 95th percentile, ${A.caesar_null_max} at most.`, 'no'],
    ['Typed on another keyboard layout', Object.entries(DATA.layouts).filter(([k]) => k !== 'qwerty').map(([k, v]) => `${esc(k)}: <span class="mono small">${esc(v.slice(0, 44))}…</span>`).join('<br>'), 'no'],
    ['Glyph style as a hidden bit channel (fullwidth = 1, other = 0)', Object.entries(A.bit_reads).map(([k, v]) => `${esc(k)}: <span class="mono small">${esc(v)}</span>`).join('<br>'), 'no'],
    ['Orphan surrogate halves as a message', `In order: <span class="mono">${esc(document.getElementById('orphanRead').textContent)}</span>. Only h, X, K, J, d, P, U, mostly K and X, all at cut points.`, 'no'],
    ['Order of the script-alphabet runs (lines 8–11)', 'Every run is an in-order slice of A–Z, a–z or 0–9, plus repeated XYZ / K / block pastes. No letter falls outside a run.', 'no'],
    ['Tibetan code-point labels', 'Each label equals the glyph\'s own code point, U+0F91 … U+0F95, consecutive; the last glyph is unlabeled.', 'no'],
    ['HTML entity line', 'Fullwidth copy of the tagline (one typo). Already noted in the thread by u/YefimShifrin.', 'tagline'],
  ];
  $('tTests').innerHTML = '<tr><th>reading</th><th>result</th><th>message?</th></tr>' + rows.map(r => `<tr><td>${r[0]}</td><td class="small">${r[1]}</td><td>${r[2]}</td></tr>`).join('');
})();

// ---------------------------------------------------------------- decoder
let loadedUnits = null;
function decodeUnits(us){
  // decode numeric entities first if the text has them
  let s = String.fromCharCode(...us);
  if (/&#x?[0-9a-f]+;/i.test(s)) us = unitsOf(unescapeNum(s));
  const its = items(us); const cnt = {};
  const html = its.map(it => {
    cnt[it.k] = (cnt[it.k] || 0) + 1;
    const c = itemPlain(it);
    if (it.kind === 'lone-low') return `<span class="orph" title="orphan ${hex(it.units[0])}">${esc(c)}</span>`;
    if (it.kind === 'lone-high') return '<span class="orph" title="lone high surrogate">·</span>';
    return esc(c);
  }).join('');
  const label = {ascii:'ASCII',full:'fullwidth',acc:'accented',look:'look-alike',script:'math-script',orphan:'broken halves',tib:'Tibetan'};
  return {html, stats: Object.entries(cnt).map(([k, v]) => `${label[k] || k}: ${v}`).join(' · ')};
}
function runDecode(){
  const us = loadedUnits || unitsOf($('decIn').value);
  const r = decodeUnits(us); $('decOut').innerHTML = r.html; $('decStats').textContent = r.stats;
}
$('decIn').addEventListener('input', () => { loadedUnits = null; $('decInfo').textContent = ''; runDecode(); });
$('decLoad').onclick = () => {
  loadedUnits = [].concat(...DATA.lines.map((l, i) => i < DATA.lines.length - 1 ? l.concat([13, 10]) : l));
  $('decIn').value = String.fromCharCode(...loadedUnits); $('decInfo').textContent = 'original file loaded (' + loadedUnits.length + ' code units)'; runDecode();
};
$('decFile').onchange = e => {
  const f = e.target.files[0]; if (!f) return;
  const rd = new FileReader();
  rd.onload = () => {
    const b = new Uint8Array(rd.result); let us = [];
    if (b[0] === 0xFF && b[1] === 0xFE) for (let i = 2; i + 1 < b.length; i += 2) us.push(b[i] | (b[i + 1] << 8));
    else if (b[0] === 0xFE && b[1] === 0xFF) for (let i = 2; i + 1 < b.length; i += 2) us.push((b[i] << 8) | b[i + 1]);
    else us = unitsOf(new TextDecoder('utf-8').decode(b));
    loadedUnits = us; $('decIn').value = String.fromCharCode(...us); $('decInfo').textContent = f.name + ': ' + us.length + ' code units'; runDecode();
  };
  rd.readAsArrayBuffer(f);
};

// ---------------------------------------------------------------- encoder
function rng(seed){ let s = (seed >>> 0) || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }
const POOL = {a:'ɑàãäåâáａ',b:'ｂ',c:'ｃс',d:'Ꮷԁｄ',e:'ｅеè',f:'ｆ',g:'ｇɢ',h:'ｈһ',i:'ìïíｉі',j:'ϳյｊ',k:'ƙｋ',l:'ɭｌ',m:'ϻｍ',n:'лԉｎ',o:'òｏо߀',p:'ρｐр',q:'ｑԛ',r:'ｒ',s:'ѕｓ',t:'ｔ',u:'ｕυ',v:'ｖν',w:'ｗԝ',x:'ｘх',y:'ｙу',z:'ｚ'};
const SCRIPT_EXC = {B:0x212C,E:0x2130,F:0x2131,H:0x210B,I:0x2110,L:0x2112,M:0x2133,R:0x211B,e:0x212F,g:0x210A,o:0x2134};
function toScript(c){
  if (SCRIPT_EXC[c]) return String.fromCodePoint(SCRIPT_EXC[c]);
  if (/[A-Z]/.test(c)) return String.fromCodePoint(0x1D49C + c.charCodeAt(0) - 65);
  if (/[a-z]/.test(c)) return String.fromCodePoint(0x1D4B6 + c.charCodeAt(0) - 97);
  return c;
}
const toFull = c => c === ' ' ? ' ' : (c.charCodeAt(0) >= 0x21 && c.charCodeAt(0) <= 0x7E ? String.fromCharCode(c.charCodeAt(0) + 0xFEE0) : c);
let encUnits = [];
function runEncode(){
  const t = $('encIn').value, st = $('encStyle').value, R = rng(+$('encSeed').value);
  let out = '';
  if (st === 'look') out = [...t].map(c => { if (/[A-Z]/.test(c)) return toFull(c); const p = POOL[c]; if (!p) return c; const a = [...p]; return a[Math.floor(R() * a.length)]; }).join('');
  else if (st === 'full') out = [...t].map(toFull).join('');
  else if (st === 'ent') out = '&#xfeff;' + [...t].map(c => c === ' ' ? '&#xa0; ' : '&#x' + toFull(c).charCodeAt(0).toString(16) + ';').join('');
  else {
    out = [...t].map(toScript).join('');
    if (st === 'glitch'){
      const us = unitsOf(out), keep = [];
      for (let i = 0; i < us.length; i++){
        const hi = us[i] >= 0xD800 && us[i] <= 0xDBFF;
        if (hi && R() < 0.25){ if (R() < 0.5) { keep.push(us[i + 1]); } else { keep.push(us[i]); } i++; continue; }
        keep.push(us[i]);
      }
      out = String.fromCharCode(...keep);
    }
  }
  encUnits = unitsOf(out);
  $('encOut').textContent = out;
}
['encIn', 'encStyle', 'encSeed'].forEach(id => $(id).addEventListener('input', runEncode));
$('encDl').onclick = () => {
  const b = new Uint8Array(2 + 2 * encUnits.length); b[0] = 0xFF; b[1] = 0xFE;
  encUnits.forEach((u, i) => { b[2 + 2 * i] = u & 255; b[3 + 2 * i] = u >> 8; });
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([b], {type: 'text/plain'})); a.download = 'encoded.txt'; a.click();
};
runEncode();
$('decLoad').click();
</script>
</body>
</html>
"""

out = HTML.replace("__DATA__", json.dumps(DATA, ensure_ascii=True))
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(out)
print("wrote index.html", len(out), "bytes")
