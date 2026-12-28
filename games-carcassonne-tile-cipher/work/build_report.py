"""Build index.html for the "Games - Cipher puzzle" (r/codes 1qx0nwf) report.

Run decode.py first (it writes results/tiles.json, hint_tiles.json, results.json).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
tiles = json.loads((ROOT / "results/tiles.json").read_text())
hint = json.loads((ROOT / "results/hint_tiles.json").read_text())
res = json.loads((ROOT / "results/results.json").read_text())
thread = json.loads((ROOT / "results/thread.json").read_text())

DATA = json.dumps(dict(tiles=tiles, hint=hint, key=res["key"], plaintext=res["plaintext"]), separators=(",", ":"))

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

thread_rows = "\n".join(
    f'<tr><td class="mono small" style="white-space:nowrap">{c["time"][:16].replace("T", " ")}</td><td>u/{esc(c["author"])}</td>'
    f'<td>{esc(c["text"])}' + "".join(f' <a href="{esc(l)}">[link]</a>' for l in c["links"] if "reddit.com" not in l) +
    (' <span class="muted small">(spoiler-tagged)</span>' if c["has_spoiler"] else "") + "</td></tr>"
    for c in thread["comments"])

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Games – Cipher puzzle (u/anon00f): Carcassonne tiles read by their field / non-field edges</title>
<style>
:root{--bg:#f8faf5;--panel:#fff;--ink:#1f2a1d;--muted:#5f6b5a;--line:#dfe6d8;--soft:#eef3e8;
  --accent:#3b6d1f;--blue:#1f5fa8;--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;--red:#c0392b;
  --mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header,main{max-width:1180px;margin:0 auto;padding:0 22px}
header{padding-top:28px}
h1{font-size:27px;margin:0 0 4px;letter-spacing:-.01em}
.sub{color:var(--muted);font-size:14px}
h2{font-size:21px;margin:0 0 8px}
h3{font-size:16px;margin:18px 0 6px}
section{margin-top:40px}
a{color:var(--blue)}
.status{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:12px}
.muted{color:var(--muted)} .small{font-size:13px}
code,.mono{font-family:var(--mono);font-size:13px}
code{background:var(--soft);padding:1px 5px;border-radius:4px}
.answer{background:#fff;border:1px solid var(--line);border-left:5px solid var(--accent);border-radius:8px;padding:14px 20px;margin-top:16px}
.answer .pt{font:600 22px/1.45 Georgia,"Times New Roman",serif;color:#1c2b12}
.answer .raw{font-family:var(--mono);font-size:14px;color:var(--muted);word-break:break-all;margin-top:6px}
nav.toc{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 16px;margin-top:22px}
nav.toc ol{margin:4px 0;padding-left:22px;columns:2;column-gap:30px}
@media (max-width:700px){nav.toc ol{columns:1}}
.twocol{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:22px;align-items:start}
@media (max-width:820px){.twocol{grid-template-columns:1fr}}
.card{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 14px}
.note{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px}
figure{margin:0} figure img{max-width:100%;height:auto;border:1px solid var(--line);border-radius:6px;display:block}
figcaption{font-size:13px;color:var(--muted);margin-top:4px}
table{border-collapse:collapse;background:var(--panel);border:1px solid var(--line);font-size:14px}
th,td{padding:4px 8px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}
th{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}
td.L{font:700 18px var(--mono);color:var(--accent);text-align:center}
td.na{color:#aab3a4;text-align:center}
.vizwrap{position:relative;max-width:1136px}
.vizwrap img{width:100%;display:block;border-radius:6px}
.vizwrap svg{position:absolute;left:0;top:0;width:100%;height:100%}
#tip{position:absolute;pointer-events:none;background:rgba(20,30,20,.93);color:#fff;font:13px var(--mono);padding:5px 8px;border-radius:5px;display:none;white-space:nowrap;z-index:3}
.ctl{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;margin:8px 0}
.ctl label{font-size:14px}
textarea,input[type=text]{width:100%;font:14px var(--mono);border:1px solid var(--line);border-radius:6px;padding:6px 8px;background:#fff}
button,select{font:13px -apple-system,Segoe UI,sans-serif;border:1px solid #a9bd9a;background:#f0f6ea;border-radius:5px;padding:4px 10px;cursor:pointer}
button.on{background:#3b6d1f;color:#fff;border-color:#3b6d1f}
.out{font:14px var(--mono);background:var(--soft);border-radius:6px;padding:8px 10px;word-break:break-all;min-height:2em}
.strip{display:flex;flex-wrap:wrap;gap:3px;margin:6px 0}
.strip span{font:700 17px var(--mono);border:1px solid var(--line);background:#fff;border-radius:4px;padding:1px 5px;cursor:pointer;color:var(--accent)}
.strip span.sel{background:#ffe9a8;border-color:#c99a00}
.grid{border-collapse:separate;border-spacing:4px;border:none;background:none}
.grid td{border:1px solid var(--line);border-radius:6px;background:#fff;text-align:center;padding:3px 4px;width:74px;vertical-align:top}
.grid td.empty{background:#2c3328;border-color:#2c3328}
.grid td b{display:block;font:700 18px var(--mono);color:var(--accent)}
.grid td i{display:block;font:11px var(--mono);color:var(--muted);font-style:normal}
.grid td svg{display:block;margin:0 auto}
.tiles{display:flex;flex-wrap:wrap;gap:4px}
.tiles .t{display:flex;flex-direction:column;align-items:center;font:12px var(--mono);color:var(--muted)}
.tiles .t b{font-size:15px;color:var(--accent)}
.tiles .t.bad b{color:var(--red)}
.builder{display:flex;gap:18px;align-items:center;flex-wrap:wrap}
.builder .pad{display:grid;grid-template-columns:44px 96px 44px;grid-template-rows:34px 96px 34px;gap:4px;align-items:center;justify-items:center}
.big{font:700 44px var(--mono);color:var(--accent);min-width:60px;text-align:center}
ul.tight li{margin:2px 0}
</style>
</head>
<body>
<header>
<h1>“Games – Cipher puzzle”: a message spelled in Carcassonne tiles</h1>
<div class="sub">r/codes post <a href="https://www.reddit.com/r/codes/comments/1qx0nwf/games_cipher_puzzle/">1qx0nwf</a> by <a href="https://www.reddit.com/user/anon00f/">u/anon00f</a>, 5 February 2026 (image only, no text). Solved in the thread on 14 February 2026 by <a href="https://www.reddit.com/user/didoaja/">u/didoaja</a>. Report written 26 December 2026.</div>
<div class="status">SOLVED: confirmed by the creator in the thread; the method below reproduces all 42 tiles and the creator’s “HINT” image</div>
<div class="answer">
  <div class="pt">“These are the games we play, we are the names they say”</div>
  <div class="raw">THESEARETHEGAMESWEPLAYWEARETHENAMESTHEYSAY</div>
  <p style="margin:8px 0 0">This is a line from the hook of <b>Pusha T, “The Games We Play”</b> (album <i>DAYTONA</i>, 2018). u/didoaja found it and asked whether the puzzle was <a href="https://genius.com/Pusha-t-the-games-we-play-lyrics">referencing the song by Pusha T</a>. The creator answered “Nicely done!” and marked the post “[Solved] by u/didoaja”.</p>
  <p style="margin:8px 0 0"><b>Method:</b> each of the 42 lit tiles is one letter, read left to right and top to bottom. Leave every tile as it lies. Do <i>not</i> rotate it, and do <i>not</i> sort the tiles by picture type. For each side (N, E, S, W), ask only one thing: is there <b>field</b> on that side, or a <b>road or city</b>? Roads and cities count the same. The four answers make a 4-bit code, and each code stands for one letter (simple substitution). For example, field above and below with road or city on the left and right means <b>E</b>, field on three sides with road or city on the West means <b>T</b>, and road or city on all four sides means <b>W</b>. The two meeples mark the letters that need more than the 16 plain codes. The tile with the blue meeple has the code for M but stands for <b>L</b>. The tile with the red meeple has the code for E but stands for <b>N</b>.</p>
</div>
<nav class="toc"><b>Contents</b>
<ol>
<li><a href="#images">Original images</a></li>
<li><a href="#viz">Visualizer: hover the tiles</a></li>
<li><a href="#transcription">Transcription (6 × 10 board, 42 tiles)</a></li>
<li><a href="#key">Full key table</a></li>
<li><a href="#hint">The creator’s “HINT” image</a></li>
<li><a href="#tool">Encoder / decoder</a></li>
<li><a href="#how">How it was found</a></li>
<li><a href="#thread">The Reddit thread</a></li>
<li><a href="#sources">Sources &amp; credits</a></li>
<li><a href="#open">Open questions</a></li>
<li><a href="#files">Files</a></li>
</ol></nav>
</header>
<main>

<section id="images">
<h2>1. Original images</h2>
<div class="twocol">
<figure><a href="img/games-cipher-puzzle.png"><img src="img/games-cipher-puzzle-web.jpg" alt="Carcassonne board: 42 brightly lit tiles of roads, cities and fields on a darkened background board, with a blue and a red meeple"></a>
<figcaption>The puzzle, <a href="https://i.redd.it/wqcv2k0kbrhg1.png">i.redd.it/wqcv2k0kbrhg1.png</a> (1920 × 1180). The 42 lit tiles carry the message. The darkened tiles around them are the rest of the board and are not read.</figcaption></figure>
<figure><a href="img/op-hint-imgur-zytouRL.jpg"><img src="img/op-hint-imgur-zytouRL.jpg" alt="Four lit Carcassonne tiles in a row on a dark board, a red meeple on the third tile"></a>
<figcaption>The creator’s “HINT” image, posted 13 Feb 2026 (<a href="https://imgur.com/a/zytouRL">imgur.com/a/zytouRL</a>). Read with the same rule, the four tiles spell <b>HINT</b> (see <a href="#hint">§5</a>).</figcaption></figure>
</div>
</section>

<section id="viz">
<h2>2. Visualizer</h2>
<p class="small muted">Hover over a tile to see its edges, its code and its letter. Click a letter in the plaintext strip to highlight every tile that stands for that letter. Bars on a tile’s sides mark the <b style="color:#e8590c">road/city</b> sides. Field sides get no bar.</p>
<div class="ctl">
<label><input type="checkbox" id="cLet" checked> letters</label>
<label><input type="checkbox" id="cBar" checked> road/city edge bars</label>
<label><input type="checkbox" id="cCode"> 4-bit codes</label>
<label><input type="checkbox" id="cNum"> tile numbers</label>
<button id="clearSel">clear highlight</button>
</div>
<div class="strip" id="strip"></div>
<div class="vizwrap" id="vizwrap"><img src="img/games-cipher-puzzle-web.jpg" alt="puzzle with overlay"><svg id="vizsvg" viewBox="0 0 1920 1180"></svg><div id="tip"></div></div>
</section>

<section id="transcription">
<h2>3. Transcription</h2>
<p>The board is 10 columns × 6 rows of 171-px tiles. 42 cells are lit and 18 are dark. In each cell below you see a sketch of the tile’s four sides as they lie (grey = road, tan = city, green = field), its code in N E S W order (1 = road or city, 0 = field) and its letter. Read row by row:</p>
<div style="overflow-x:auto"><table class="grid" id="tgrid"></table></div>
<p class="mono small" id="tlin" style="word-break:break-all"></p>
</section>

<section id="key">
<h2>4. Full key table</h2>
<p>Code bits are in the order <b>N E S W</b>, with 1 = road or city on that side and 0 = field. The message uses 13 different characters, and the creator’s HINT image adds a 14th (I). Codes and meeple combinations that never appear are marked “—”, because nothing in the puzzle shows which letter they stand for.</p>
<div class="twocol">
<div>
<h3>Code → letter (all 16 codes)</h3>
<table id="ktab"><thead><tr><th>code</th><th>sides with road/city</th><th>tile</th><th>plain</th><th>+ blue meeple</th><th>+ red meeple</th><th>× in msg</th></tr></thead><tbody></tbody></table>
</div>
<div>
<h3>Letter → code (all 26 letters)</h3>
<table id="ltab"><thead><tr><th>letter</th><th>code</th><th>tile</th><th>× in msg</th><th>tile numbers</th></tr></thead><tbody></tbody></table>
</div>
</div>
</section>

<section id="hint">
<h2>5. The creator’s “HINT” image</h2>
<p>On 13 February u/YefimShifrin asked for more clues, and the creator replied with a link titled <b>HINT</b> to the four-tile picture below. Read with the same rule, it spells its own title. H, N and T match the key above. The second tile has road/city on N, E and W, a code that does not occur in the main puzzle, so it gives one new key entry, <b>I = 1101</b>. The red meeple stands on a tile with city on the West and road on the East, the same code as E. That gives <b>N</b>, just as the red meeple’s tile does in the main puzzle. The creator’s earlier “Ice” puzzle had a hint picture that spelled “HiNt” in the same way.</p>
<div class="vizwrap" style="max-width:960px"><img src="img/op-hint-imgur-zytouRL.jpg" alt="hint image with overlay"><svg id="hviz" viewBox="0 0 1920 925"></svg></div>
<table style="margin-top:10px"><thead><tr><th>tile</th><th>N E S W</th><th>code</th><th>meeple</th><th>letter</th></tr></thead><tbody id="htab"></tbody></table>
</section>

<section id="tool">
<h2>6. Encoder / decoder</h2>
<div class="twocol">
<div class="card">
<h3 style="margin-top:4px">Encode text into tiles</h3>
<textarea id="encIn" rows="2">These are the games we play, we are the names they say</textarea>
<div class="small muted" style="margin:4px 0">Only the 14 known letters can be encoded (A E G H I L M N P R S T W Y). Any other letter is shown as a red “?” tile.</div>
<div class="out" id="encCodes"></div>
<div class="tiles" id="encTiles" style="margin-top:8px"></div>
</div>
<div class="card">
<h3 style="margin-top:4px">Build a tile</h3>
<p class="small muted" style="margin:0 0 6px">Click the side buttons to switch each side between field and road/city, then pick a meeple.</p>
<div class="builder">
<div class="pad">
<span></span><button id="bN">N</button><span></span>
<button id="bW">W</button><span id="bTile"></span><button id="bE">E</button>
<span></span><button id="bS">S</button><span></span>
</div>
<div><select id="bMeep"><option value="">no meeple</option><option value="blue">blue meeple</option><option value="red">red meeple</option></select>
<div class="mono small" id="bCode" style="margin-top:8px"></div></div>
<div class="big" id="bLet"></div>
</div>
<h3>Decode a list of tiles</h3>
<p class="small muted" style="margin:0 0 4px">Enter tokens separated by spaces. A token is either 4 bits (N E S W, 1 = road or city) or 4 letters from F/R/C. You can add <code>+blue</code>/<code>+red</code> (or <code>b</code>/<code>r</code>). Example: <code>FFFC CRRF 0101 FRRC 0101</code></p>
<textarea id="decIn" rows="2">FFFC CRRF FCFR FRRC FRFR 1011 1010 0101 0001 1110 0101 1001 1011 0110 0101 0111 1111 0101 0011 0110+blue 1011 1100</textarea>
<div class="out" id="decOut"></div>
</div>
</div>
</section>

<section id="how">
<h2>7. How it was found</h2>
<h3>What the thread gave</h3>
<ul class="tight">
<li>The picture is a Carcassonne board. 42 tiles are lit and the rest of the board is darkened. A blue meeple and a red meeple stand on two of the lit tiles.</li>
<li>The creator’s hints, in order: “simple substitution, no spaces”, “42 characters total, 13 different characters”, “First word is THESE”, no tricky reading direction, “Every E is the same, find out how” / “There are 11”, “No rotating needed” / “don’t rotate tiles”, the blue and red meeples do play a role, and the HINT image.</li>
<li>The 42 lit tiles give exactly 42 characters, read in normal row order.</li>
</ul>
<h3>Why matching pictures fails</h3>
<p>The obvious approach is to give every tile <i>picture</i> its own letter. If tiles only count as the same when they look identical, “THESE” gives 7 E’s, which is what u/YefimShifrin guessed (see u/didoaja’s numbered <a href="img/didoaja-numbered-imgur-MTGYWJn.jpg">screenshot</a>). If you rotate the tiles so that equal tile types line up, as u/didoaja did (<a href="img/didoaja-rotated-imgur-71GNtT3.jpg">screenshot</a>), you get 12. The creator answered “There are 11”, “Every E is the same, find out how” and “don’t rotate tiles”. So the letter depends on how the tile lies, but not on the picture itself.</p>
<h3>The rule</h3>
<p>Compare the five tiles of THESE: <code>T</code> has city on W only; <code>H</code> has city on N with a road on E and S; <code>E</code> (tile 3) has road on W and city on E; <code>S</code> has city on W with a road on E and S; <code>E</code> (tile 5) is a straight road W–E. The two E tiles look different, but both have <b>field on N and S</b> and something that is not field on E and W. Treat every side as one bit, field or not field, and the 42 tiles fall into exactly 13 groups. These groups are exactly the 13 letters of the Pusha T line, with no conflict at all:</p>
<ul class="tight">
<li>The 11 E’s are five straight W–E roads, three road-into-city tiles, the two-city-caps tile (15), the city band running W–E (18) and the city-W / road-E tile (38). All have the code <code>0101</code>. The only straight W–E road that is not an E is tile 31, which has the red meeple on it.</li>
<li>The four T’s are two one-sided city caps on the West (1, 36) and two road dead-ends on the West (9, 28). All have the code <code>0001</code>.</li>
<li>The six A’s are six tiles in five different designs: city caps with a bent road (6, 21, 32) or a straight road (13), a three-sided city (25) and a T-junction (41). All have the code <code>1011</code>.</li>
<li>M = <code>0110</code> covers a city corner (14) and a road bend (33). The road bend with the blue meeple (20) has the same code but is L.</li>
</ul>
<p>These are only 16 codes, too few for 26 letters, so the two meeples mark the extra letters L and N, which occur once each. Because each meeple appears only once, the thread cannot tell us whether the meeple colours matter. The HINT image shows the red meeple again on a <code>0101</code> tile, and again it reads N.</p>
<h3>Checks</h3>
<ul class="tight">
<li>Length 42, 13 distinct characters and 11 E’s, all as the creator said. It starts with THESE and has no spaces.</li>
<li>Within the 13 groups, every tile of a group decodes to the same letter, and no letter comes from two groups. Out of 42 tiles, 40 are explained by the 4-bit rule alone, and the 2 meeple tiles are the exceptions.</li>
<li>The creator’s separate HINT picture decodes to “HINT”. Three of its four letters come from key entries already found in the main puzzle.</li>
<li>The plaintext is a real line, the hook of Pusha T’s “The Games We Play”. This fits the post title “Games” and the solver’s identification, which the creator confirmed.</li>
<li>The side readings come from pixel colours (<code>work/decode.py</code>): a road is a grey-white stripe crossing the middle third of a side, a city is tan masonry, and a field is green. All 168 sides were classified without manual corrections.</li>
</ul>
</section>

<section id="thread">
<h2>8. The Reddit thread</h2>
<p class="small muted">Taken from a saved copy of the page (reddit.com itself was not reachable from here). Times are UTC. AutoModerator’s notice is omitted.</p>
<div style="overflow-x:auto"><table><thead><tr><th>time</th><th>user</th><th>comment</th></tr></thead><tbody>
""" + thread_rows + r"""
</tbody></table></div>
</section>

<section id="sources">
<h2>9. Sources &amp; credits</h2>
<ul class="tight">
<li>Puzzle and hints: <a href="https://www.reddit.com/user/anon00f/">u/anon00f</a>, <a href="https://www.reddit.com/r/codes/comments/1qx0nwf/games_cipher_puzzle/">“Games - Cipher puzzle”</a>, r/codes, 5–14 Feb 2026. Image: <a href="https://i.redd.it/wqcv2k0kbrhg1.png">i.redd.it/wqcv2k0kbrhg1.png</a>. HINT image: <a href="https://imgur.com/a/zytouRL">imgur.com/a/zytouRL</a>.</li>
<li>Solved by <a href="https://www.reddit.com/user/didoaja/">u/didoaja</a> (14 Feb 2026), who identified the plaintext as Pusha T’s <a href="https://genius.com/Pusha-t-the-games-we-play-lyrics">“The Games We Play”</a>. Their working images were <a href="https://imgur.com/a/MTGYWJn">imgur.com/a/MTGYWJn</a> and <a href="https://imgur.com/a/71GNtT3">imgur.com/a/71GNtT3</a>.</li>
<li><a href="https://www.reddit.com/user/YefimShifrin/">u/YefimShifrin</a> asked the questions that drew out the key hints (reading direction, number of E’s, the meeples’ role, more clues) and later wrote “I can see how it works now. Very nice!”.</li>
<li>Song: Pusha T, “The Games We Play”, <i>DAYTONA</i> (GOOD Music / Def Jam, 25 May 2018). Only the one line used as the puzzle’s plaintext is quoted here.</li>
<li>Tile and meeple art: the board game <i>Carcassonne</i> (Klaus-Jürgen Wrede, Hans im Glück, 2000).</li>
<li>The same creator’s earlier picture cipher in this collection: <a href="../ice-cipher-puzzle/">“Ice – Cipher puzzle”</a> (r/codes 1mlj4r1). It also hides a message in what look like decorative shapes and also uses a hint image that spells “HINT”.</li>
<li>Reconstruction of the rule, the key table, decoder, visualizer and this report: this collection, 26 Dec 2026. The thread confirms the plaintext but never explains the method. The rule above is the one that fits every tile.</li>
</ul>
</section>

<section id="open">
<h2>10. Open questions</h2>
<ul class="tight">
<li><b>How the meeples work.</b> The thread fits two readings: (a) a meeple, of any colour, switches its tile to a second alphabet; (b) blue and red are separate modifiers. One blue and one red example cannot tell them apart. The creator’s full 26-letter key was never posted.</li>
<li><b>Unused codes.</b> No tile in the message has the codes <code>0000</code> (all field, e.g. a monastery), <code>1000</code>, <code>0100</code> or <code>0010</code> (road/city on one side only, other than W). Their letters (from B C D F J K O Q U V X Z) are unknown.</li>
</ul>
</section>

<section id="files">
<h2>11. Files</h2>
<ul class="tight">
<li><a href="img/games-cipher-puzzle.png">img/games-cipher-puzzle.png</a>: the original puzzle image (with <a href="img/games-cipher-puzzle-web.jpg">a smaller JPEG</a> for this page)</li>
<li><a href="img/op-hint-imgur-zytouRL.jpg">img/op-hint-imgur-zytouRL.jpg</a>: the creator’s HINT image</li>
<li><a href="img/didoaja-numbered-imgur-MTGYWJn.jpg">img/didoaja-numbered-imgur-MTGYWJn.jpg</a>, <a href="img/didoaja-rotated-imgur-71GNtT3.jpg">img/didoaja-rotated-imgur-71GNtT3.jpg</a>: u/didoaja’s working images</li>
<li><a href="work/decode.py">work/decode.py</a>: crops the lit tiles, classifies each side from pixel colours, finds the meeples and decodes the puzzle and the HINT image</li>
<li><a href="work/build_report.py">work/build_report.py</a>: builds this page</li>
<li><a href="results/results.json">results/results.json</a> (plaintext and key), <a href="results/tiles.json">results/tiles.json</a> (42 tiles with box, sides, code and letter), <a href="results/hint_tiles.json">results/hint_tiles.json</a>, <a href="results/thread.json">results/thread.json</a> (the thread’s comments)</li>
</ul>
</section>
<p class="small muted" style="margin:40px 0 30px">Report for the misc-crypto-mysteries collection.</p>
</main>

<script>
const D = __DATA__;
const KEY = D.key;
const COLORS = {F:'#7cbf3f', R:'#f4f1ea', C:'#c9a15d', X:'#8a6a3a'};
const NAMES = {F:'field', R:'road', C:'city'};

// --- tile sketch -------------------------------------------------------
function tileSVG(edges, meeple, s){
  s = s || 56;
  const h = s/2, w = s*0.17;
  let g = `<svg width="${s}" height="${s}" viewBox="0 0 ${s} ${s}"><rect x="0.5" y="0.5" width="${s-1}" height="${s-1}" rx="3" fill="#8fcf4f" stroke="#5c8c2e"/>`;
  const sides = ['N','E','S','W'];
  let roads = 0;
  sides.forEach((d,k)=>{
    const t = edges[k];
    if (t === 'C' || t === 'X'){
      const col = t === 'C' ? COLORS.C : COLORS.X;
      const r = s*0.30;
      const cx = d==='E'? s : d==='W'? 0 : h, cy = d==='S'? s : d==='N'? 0 : h;
      g += `<path d="M ${d==='N'||d==='S'? (cx-r)+' '+cy : cx+' '+(cy-r)} A ${r} ${r} 0 0 ${d==='N'||d==='E'?0:1} ${d==='N'||d==='S'? (cx+r)+' '+cy : cx+' '+(cy+r)} Z" fill="${col}" stroke="#7a5a2a" stroke-width="1"/>`;
    } else if (t === 'R'){
      roads++;
      const x1 = d==='E'? s : d==='W'? 0 : h, y1 = d==='S'? s : d==='N'? 0 : h;
      g += `<line x1="${x1}" y1="${y1}" x2="${h}" y2="${h}" stroke="#6b6b66" stroke-width="${w+2}" stroke-linecap="round"/><line x1="${x1}" y1="${y1}" x2="${h}" y2="${h}" stroke="${COLORS.R}" stroke-width="${w}" stroke-linecap="round"/>`;
    }
  });
  if (roads === 1 || roads >= 3) g += `<rect x="${h-s*0.09}" y="${h-s*0.09}" width="${s*0.18}" height="${s*0.18}" fill="#b5532a" stroke="#5a2a10"/>`;
  if (meeple) g += `<circle cx="${h}" cy="${h}" r="${s*0.15}" fill="${meeple==='blue'?'#2350c8':'#d62a2a'}" stroke="#111" stroke-width="1"/>`;
  return g + '</svg>';
}
const codeOf = e => [...e].map(c => c==='F' ? '0' : '1').join('');
const keyFor = (code, meep) => KEY[code + (meep ? '+'+meep : '')];
const sidesTxt = code => { const s=[...'NESW'].filter((d,k)=>code[k]==='1'); return s.length? s.join(', ') : '(none)'; };
const genericEdges = code => [...code].map(b => b==='1' ? 'X' : 'F').join('');

// --- visualizer --------------------------------------------------------
const NS = 'http://www.w3.org/2000/svg';
const svg = document.getElementById('vizsvg'), tip = document.getElementById('tip'), wrap = document.getElementById('vizwrap');
let selLetter = null;
function drawViz(){
  const showL = cLet.checked, showB = cBar.checked, showC = cCode.checked, showN = cNum.checked;
  let h = '';
  D.tiles.forEach(t=>{
    const [x0,y0,x1,y1] = t.box, s = x1-x0, cx=(x0+x1)/2, cy=(y0+y1)/2;
    const sel = selLetter && t.letter === selLetter;
    h += `<g class="tile" data-i="${t.i}">`;
    h += `<rect x="${x0+2}" y="${y0+2}" width="${s-4}" height="${s-4}" fill="${sel?'rgba(255,214,0,0.35)':'rgba(0,0,0,0)'}" stroke="${sel?'#ffd400':'rgba(255,255,255,0.55)'}" stroke-width="${sel?7:2}"/>`;
    if (showB){
      [...t.code].forEach((b,k)=>{
        if (b!=='1') return;
        const L = s*0.5, T = 14;
        const r = k===0? [cx-L/2, y0+4, L, T] : k===1? [x1-4-T, cy-L/2, T, L] : k===2? [cx-L/2, y1-4-T, L, T] : [x0+4, cy-L/2, T, L];
        h += `<rect x="${r[0]}" y="${r[1]}" width="${r[2]}" height="${r[3]}" rx="4" fill="#e8590c" fill-opacity="0.85" stroke="#fff" stroke-width="2"/>`;
      });
    }
    if (showL) h += `<text x="${cx}" y="${cy+30}" text-anchor="middle" font-family="Menlo,monospace" font-weight="700" font-size="84" fill="#fff" stroke="#1d2b12" stroke-width="7" paint-order="stroke">${t.letter}</text>`;
    if (showC) h += `<text x="${cx}" y="${y1-26}" text-anchor="middle" font-family="Menlo,monospace" font-weight="700" font-size="26" fill="#ffe680" stroke="#000" stroke-width="5" paint-order="stroke">${t.code}${t.meeple? (t.meeple==='blue'?'+b':'+r') : ''}</text>`;
    if (showN) h += `<text x="${x0+24}" y="${y0+40}" font-family="Menlo,monospace" font-weight="700" font-size="26" fill="#fff" stroke="#000" stroke-width="5" paint-order="stroke">${t.i}</text>`;
    h += `</g>`;
  });
  svg.innerHTML = h;
}
['cLet','cBar','cCode','cNum'].forEach(id => document.getElementById(id).addEventListener('change', drawViz));
document.getElementById('clearSel').onclick = () => { selLetter = null; drawStrip(); drawViz(); };
svg.addEventListener('mousemove', e=>{
  const g = e.target.closest('g.tile'); if (!g){ tip.style.display='none'; return; }
  const t = D.tiles[+g.dataset.i - 1];
  const desc = [...'NESW'].map((d,k)=>d+'='+NAMES[t.edges[k]]).join(' ');
  tip.innerHTML = `#${t.i} (row ${t.r+1}, col ${t.c+1})<br>${desc}<br>code ${t.code}${t.meeple? ' + '+t.meeple+' meeple' : ''} &rarr; <b>${t.letter}</b>`;
  const rc = wrap.getBoundingClientRect();
  let x = e.clientX - rc.left + 14, y = e.clientY - rc.top + 14;
  if (x > rc.width - 290) x -= 300;
  tip.style.left = x+'px'; tip.style.top = y+'px'; tip.style.display='block';
});
svg.addEventListener('mouseleave', ()=> tip.style.display='none');
svg.addEventListener('click', e=>{ const g=e.target.closest('g.tile'); if(!g) return; const t=D.tiles[+g.dataset.i-1]; selLetter = selLetter===t.letter? null : t.letter; drawStrip(); drawViz(); });
function drawStrip(){
  const st = document.getElementById('strip');
  st.innerHTML = [...D.plaintext].map((ch,i)=>`<span data-l="${ch}" title="tile ${i+1}" class="${ch===selLetter?'sel':''}">${ch}</span>`).join('');
  st.querySelectorAll('span').forEach(sp => sp.onclick = () => { selLetter = selLetter===sp.dataset.l ? null : sp.dataset.l; drawStrip(); drawViz(); });
}
drawStrip(); drawViz();

// --- transcription grid ---------------------------------------------
(function(){
  const map = {}; D.tiles.forEach(t => map[t.r+','+t.c] = t);
  let h = '';
  for (let r=0;r<6;r++){
    h += '<tr>';
    for (let c=0;c<10;c++){
      const t = map[r+','+c];
      if (!t){ h += '<td class="empty"></td>'; continue; }
      h += `<td title="tile ${t.i}: N=${NAMES[t.edges[0]]} E=${NAMES[t.edges[1]]} S=${NAMES[t.edges[2]]} W=${NAMES[t.edges[3]]}"><i>#${t.i}</i>${tileSVG(t.edges, t.meeple, 50)}<i>${t.code}${t.meeple?(t.meeple==='blue'?'+b':'+r'):''}</i><b>${t.letter}</b></td>`;
    }
    h += '</tr>';
  }
  document.getElementById('tgrid').innerHTML = h;
  document.getElementById('tlin').textContent = D.tiles.map(t => t.edges + (t.meeple?'+'+t.meeple:'') + '=' + t.letter).join('  ');
})();

// --- key tables --------------------------------------------------------
(function(){
  const cnt = {}, where = {};
  D.tiles.forEach(t => { cnt[t.letter]=(cnt[t.letter]||0)+1; (where[t.letter]=where[t.letter]||[]).push(t.i); });
  let h = '';
  for (let v=0; v<16; v++){
    const code = v.toString(2).padStart(4,'0');
    const p = KEY[code], b = KEY[code+'+blue'], r = KEY[code+'+red'];
    const n0 = D.tiles.filter(t=>t.code===code && !t.meeple).length, nm = D.tiles.filter(t=>t.code===code && t.meeple).length;
    const n = n0 ? (nm ? n0+' + '+nm+' meeple' : ''+n0) : (nm ? nm+' meeple' : '');
    const cell = x => x ? `<td class="L">${x}</td>` : '<td class="na">—</td>';
    h += `<tr><td class="mono">${code}</td><td>${sidesTxt(code)}</td><td>${tileSVG(genericEdges(code), '', 34)}</td>${cell(p)}${cell(b)}${cell(r)}<td>${n||''}</td></tr>`;
  }
  document.querySelector('#ktab tbody').innerHTML = h;
  const inv = {}; Object.entries(KEY).forEach(([k,L]) => inv[L] = k);
  h = '';
  for (const L of 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'){
    const k = inv[L];
    if (!k){ h += `<tr><td class="L">${L}</td><td class="na" colspan="2">not used, code unknown</td><td></td><td></td></tr>`; continue; }
    const [code, meep] = k.split('+');
    const note = L==='I' ? ' <span class="small muted">(HINT image only)</span>' : '';
    h += `<tr><td class="L">${L}</td><td class="mono">${code}${meep?' + '+meep+' meeple':''}${note}</td><td>${tileSVG(genericEdges(code), meep||'', 34)}</td><td>${cnt[L]||''}</td><td class="mono small">${(where[L]||[]).join(' ')}</td></tr>`;
  }
  document.querySelector('#ltab tbody').innerHTML = h;
})();

// --- hint image ----------------------------------------------------------
(function(){
  let h = '', rows = '';
  D.hint.forEach((t,k)=>{
    const [x0,y0,x1,y1] = t.box, s=x1-x0, cx=(x0+x1)/2, cy=(y0+y1)/2;
    [...t.code].forEach((b,j)=>{
      if (b!=='1') return;
      const L=s*0.5, T=20;
      const r = j===0? [cx-L/2, y0+6, L, T] : j===1? [x1-6-T, cy-L/2, T, L] : j===2? [cx-L/2, y1-6-T, L, T] : [x0+6, cy-L/2, T, L];
      h += `<rect x="${r[0]}" y="${r[1]}" width="${r[2]}" height="${r[3]}" rx="5" fill="#e8590c" fill-opacity="0.85" stroke="#fff" stroke-width="3"/>`;
    });
    h += `<rect x="${x0+3}" y="${y0+3}" width="${s-6}" height="${y1-y0-6}" fill="none" stroke="rgba(255,255,255,.7)" stroke-width="3"/>`;
    h += `<text x="${cx}" y="${cy+50}" text-anchor="middle" font-family="Menlo,monospace" font-weight="700" font-size="150" fill="#fff" stroke="#1d2b12" stroke-width="10" paint-order="stroke">${t.letter}</text>`;
    rows += `<tr><td>${k+1}</td><td class="mono">${t.edges}</td><td class="mono">${t.code}</td><td>${t.meeple||''}</td><td class="L">${t.letter}</td></tr>`;
  });
  document.getElementById('hviz').innerHTML = h;
  document.getElementById('htab').innerHTML = rows;
})();

// --- encoder -------------------------------------------------------------
const INV = {}; Object.entries(KEY).forEach(([k,L]) => INV[L] = k);
function encode(){
  const txt = document.getElementById('encIn').value.toUpperCase().replace(/[^A-Z]/g,'');
  const toks = [], tl = [];
  for (const ch of txt){
    const k = INV[ch];
    if (!k){ toks.push('?'); tl.push(`<div class="t bad">${tileSVG('FFFF','',40)}<b>${ch}?</b></div>`); continue; }
    const [code, meep] = k.split('+');
    toks.push(k);
    tl.push(`<div class="t">${tileSVG(genericEdges(code), meep||'', 40)}<b>${ch}</b></div>`);
  }
  document.getElementById('encCodes').textContent = toks.join(' ') || '(empty)';
  document.getElementById('encTiles').innerHTML = tl.join('');
}
document.getElementById('encIn').addEventListener('input', encode); encode();

// --- tile builder ----------------------------------------------------------
const bstate = [0,0,0,0];
function drawBuilder(){
  ['N','E','S','W'].forEach((d,k)=>document.getElementById('b'+d).classList.toggle('on', !!bstate[k]));
  const code = bstate.join(''), meep = document.getElementById('bMeep').value;
  document.getElementById('bTile').innerHTML = tileSVG(genericEdges(code), meep, 92);
  const L = keyFor(code, meep);
  document.getElementById('bCode').innerHTML = `code ${code}${meep?' + '+meep:''}<br>road/city on: ${sidesTxt(code)}`;
  document.getElementById('bLet').innerHTML = L || '<span style="color:#aab3a4;font-size:20px">unknown</span>';
}
['N','E','S','W'].forEach((d,k)=>document.getElementById('b'+d).onclick=()=>{ bstate[k]^=1; drawBuilder(); });
document.getElementById('bMeep').onchange = drawBuilder;
bstate.splice(0,4,0,1,0,1); drawBuilder();

// --- token decoder -------------------------------------------------------
function decodeTokens(){
  const toks = document.getElementById('decIn').value.trim().split(/[\s,]+/).filter(Boolean);
  const out = toks.map(tok=>{
    let m = tok.toUpperCase().match(/^([01]{4}|[FRC]{4})(?:\+?(BLUE|RED|B|R))?$/);
    if (!m) return '·';
    let code = /^[01]{4}$/.test(m[1]) ? m[1] : codeOf(m[1]);
    let meep = m[2] ? (m[2][0]==='B' ? 'blue' : 'red') : '';
    return keyFor(code, meep) || '?';
  });
  document.getElementById('decOut').textContent = out.join('');
}
document.getElementById('decIn').addEventListener('input', decodeTokens); decodeTokens();
</script>
</body>
</html>
"""

(ROOT / "index.html").write_text(HTML.replace("__DATA__", DATA), encoding="utf-8")
print("wrote", ROOT / "index.html")
