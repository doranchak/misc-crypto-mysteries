# Build index.html for the Cardiff CyberSoc "Zodiac Killer Crypto Challenge" (19 Nov 2020).
# Run from the repo root:  python3 -I cardiff-cybersoc-zodiac-challenge-2020/work/build_report.py
import json, base64, html, os, re
D = 'cardiff-cybersoc-zodiac-challenge-2020'
R = f'{D}/results'
font64 = base64.b64encode(open(f'{D}/work/zodiac-font.woff2', 'rb').read()).decode()
ch1 = [l.rstrip('\n') for l in open(f'{R}/ch1_plaintext.txt') if l.strip()]
g2 = json.load(open(f'{R}/ch2_grille.json'))
k3 = json.load(open(f'{R}/ch3_z408_key.json'))
dv = json.load(open(f'{R}/ch3_dividers.json'))
glyphs = json.load(open(f'{R}/glyphs_classified.json'))

INTRO_CT = ("Zhofrph wr wkh Crgldf nloohu fubswrjudskb fkdoohqjh. Wrgdb zh duh jrlqj wr whvw brxu "
            "fubswrjudskb nqrzohgjh dqg ohduq doo derxw wkh crgldf nloohu dqg krz kh xvhg fbskhu whaw wr "
            "lqirup wkh srolfh derxw klv ylfwlpv. Zhoo grqh li brx kdyh pdqdjhg wr ghfubsw wklv iluvw "
            "phvvdjh. Wkh Fdhvdu Flskhu lv rqh ri wkh prvw srsxodu exw edvlf fubswrjudskb phwkrgv. L krsh "
            "brx mxvw xvhg dq rshq vrxufh ghfubswhg dqg qrw vshqw djhv grlqj wklv pdqxdoob. Qrz ohw'v wub "
            "vrphwklqj d elw pruh wulfnb")
def caesar(s, k):
    o = []
    for c in s:
        if c.isupper(): o.append(chr((ord(c) - 65 - k) % 26 + 65))
        elif c.islower(): o.append(chr((ord(c) - 97 - k) % 26 + 97))
        else: o.append(c)
    return ''.join(o)
INTRO_PT = caesar(INTRO_CT, 3)

# solver summaries
def summ(fn):
    rows = [l for l in open(f'{R}/solver/{fn}') if l.startswith('RANK')]
    accs = [float(l.split()[5]) for l in rows]
    best = rows[0].split()
    return dict(n=len(rows), best_acc=float(best[5]), n90=sum(a >= 0.9 for a in accs), n80=sum(a >= 0.8 for a in accs))
S = {k: summ(f) for k, f in [('p1s', 'part1_spaced.out'), ('p1', 'part1_nospace.out'), ('p2', 'part2_nospace.out'), ('p3', 'part3_nospace.out')]}

# Ch3 key tables restricted to the excerpt
rows3 = k3['rows']; plain3 = k3['plain']; key = k3['key']
ex = ''.join(rows3)
from collections import Counter, defaultdict
cnt = Counter(ex)
sym_order = []
for c in ex:
    if c not in sym_order: sym_order.append(c)
by_letter = defaultdict(list)
for c in sym_order: by_letter[key[c]].append(c)
def zsym(c): return f'<span class="zf">{html.escape(c)}</span>'
sym_rows = ''.join(f'<div class="kb">{zsym(c)}<span class="kt">{html.escape(c)}</span><b>{key[c]}</b><span class="kc">×{cnt[c]}</span></div>' for c in sorted(sym_order, key=lambda c: (key[c], c)))
let_rows = ''.join(f'<tr><td class="L">{L}</td><td class="zcell">{" ".join(zsym(c) for c in by_letter[L])}</td><td class="mono small">{html.escape(" ".join(by_letter[L]))}</td><td class="n">{sum(cnt[c] for c in by_letter[L])}</td></tr>' for L in sorted(by_letter))
missing = [L for L in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if L not in by_letter]

dividers = {r['row']: r['drawn'] for r in dv['rows']}
nbreaks = sum(len(r['expected']) for r in dv['rows']) + sum(1 for r in dv['rows'] if r['row_starts_word'])
ndrawn = sum(len(r['drawn']) for r in dv['rows'])

# pigpen line structure (word gaps) from the segmentation, for the SVG re-rendering
lines1 = []
for g in glyphs:
    while len(lines1) <= g['line']: lines1.append([])
CLS = {9: 'A', 11: 'B', 8: 'C', 10: 'D', 6: 'E', 7: 'F', 5: 'G', 1: 'H', 2: 'I', 3: 'S', 0: 'T', 4: 'U', 12: 'V'}
DOT = {'A': 'J', 'B': 'K', 'C': 'L', 'D': 'M', 'E': 'N', 'F': 'O', 'G': 'P', 'H': 'Q', 'I': 'R', 'S': 'W', 'T': 'X', 'U': 'Y', 'V': 'Z'}
for g in glyphs:
    L = CLS[g['cls']]
    if g['dot']: L = DOT[L]
    if (g['gap_before'] or 0) > 12: lines1[g['line']].append(' ')
    lines1[g['line']].append(L)
lines1 = [''.join(x) for x in lines1]
assert [l.strip() for l in lines1] == [l.strip() for l in ch1], (lines1, ch1)

data = dict(intro=INTRO_CT, grid=g2['grid'], rows3=rows3, plain3=plain3, key3=key, dividers=dividers, ch1=lines1)

page = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Zodiac Killer Crypto Challenge from CyberSoc (Cardiff University, 19 Nov 2020): all four parts solved</title>
<style>
@font-face{font-family:'zodiac';src:url(data:font/woff2;base64,__FONT__) format('woff2');font-weight:normal;font-style:normal}
:root{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;--accent:#2f6b55;--blue:#2a6f97;
--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;--bad:#b42318;--bad-soft:#fde4e1;--red:#c0392b;--div:#2f62d6;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
@media (prefers-color-scheme:dark){:root{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;--soft:#22272c;--accent:#7cc4a6;
--blue:#6db3dc;--good:#6cc08b;--good-soft:#1c3025;--warn:#e0b050;--warn-soft:#3a3018;--bad:#f0857a;--bad-soft:#3a1f1c;--red:#f07a6a;--div:#7aa2ff}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header,main{max-width:1120px;margin:0 auto;padding:0 22px} header{padding-top:26px} main{padding-bottom:60px}
h1{font-size:26px;margin:0 0 4px;letter-spacing:-.01em} h2{font-size:21px;margin:0 0 8px} h3{font-size:16px;margin:18px 0 6px}
section{margin-top:38px} a{color:var(--blue)} .sub{color:var(--muted);font-size:14px}
nav.toc{margin-top:12px;font-size:13.5px;color:var(--muted)} nav.toc a{margin-right:10px}
.status{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:10px}
.muted{color:var(--muted)} .small{font-size:13px} .mono{font-family:var(--mono)}
code{font-family:var(--mono);background:var(--soft);padding:1px 5px;border-radius:4px;font-size:13px}
pre{font-family:var(--mono);font-size:13px;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px 14px;overflow:auto;white-space:pre-wrap}
.note{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px;margin:12px 0}
.ok{background:var(--good-soft);border-left:4px solid var(--good);padding:8px 12px;border-radius:4px;font-size:14px;margin:12px 0}
table.t{border-collapse:collapse;width:100%;background:var(--panel);border:1px solid var(--line);font-size:14px}
table.t th,table.t td{padding:5px 9px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
table.t th{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}
td.n{text-align:right;font-family:var(--mono);white-space:nowrap} td.L{font:700 15px var(--mono);text-align:center;white-space:nowrap}
.twocol{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:22px;align-items:start}
@media (max-width:860px){.twocol{grid-template-columns:1fr}}
figure{margin:0} figure img{max-width:100%;border:1px solid var(--line);border-radius:6px;background:#fff}
figcaption{font-size:12.5px;color:var(--muted);margin-top:4px}
.hero{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin-top:16px}
.res{display:grid;grid-template-columns:170px 1fr;gap:10px 16px;margin-top:6px}
.res .lab{font-weight:600;color:var(--accent)} .res .pt{font-family:Georgia,serif;font-size:16.5px}
.zf{font-family:'zodiac',monospace;font-size:22px;line-height:1}
td.zcell .zf{font-size:22px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin-top:12px}
.ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0}
button{font:inherit;font-size:13.5px;padding:4px 10px;border-radius:6px;border:1px solid var(--line);background:var(--soft);color:var(--ink);cursor:pointer}
button.on{background:var(--accent);color:#fff;border-color:var(--accent)}
textarea,input[type=text]{font:14px var(--mono);width:100%;background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:8px}
/* grille widget */
.gr{display:grid;grid-template-columns:repeat(7,44px);gap:3px;user-select:none}
.gr div{width:44px;height:44px;display:flex;align-items:center;justify-content:center;font:600 19px var(--mono);background:#d9d9d9;color:#444;border-radius:4px;cursor:pointer}
.gr div.h{background:var(--red);color:#fff}
.readout{font:700 20px var(--mono);letter-spacing:.08em;margin-top:8px;word-break:break-all}
/* zodiac grid */
.zg{display:inline-grid;grid-template-columns:repeat(17,34px);row-gap:6px;background:#fff;padding:10px 12px;border:1px solid var(--line);border-radius:8px}
.zg .c{position:relative;text-align:center;color:#111;cursor:default;border-left:2px solid transparent}
.zg .c.d{border-left:2px solid var(--div)}
.zg .c .s{font-family:'zodiac',monospace;font-size:26px;line-height:30px;display:block}
.zg .c .p{font:700 13px var(--mono);color:#b42318;display:block;height:16px}
.zg.nopt .c .p{visibility:hidden} .zg.nodiv .c.d{border-left-color:transparent}
.zg .c.hl{background:#ffe9a8;border-radius:3px}
.pig svg{vertical-align:middle}
.kgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(62px,1fr));gap:6px}
.kb{background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:4px 2px;text-align:center;display:flex;flex-direction:column;align-items:center;line-height:1.25}
.kb .zf{font-size:24px;color:var(--ink)} .kb .kt{font:12px var(--mono);color:var(--muted)} .kb b{font:700 15px var(--mono);color:var(--bad)} .kb .kc{font-size:11px;color:var(--muted)}
.scroll{overflow-x:auto}
</style>
</head>
<body>
<header>
<h1>“Zodiac Killer Crypto Challenge from CyberSoc” (Cardiff University, 19 November 2020)</h1>
<div class="sub">A four-part cipher worksheet used at an online workshop run by CyberSoc, the Cyber Society at Cardiff University. Report updated 2026-12-14.</div>
<div class="status">Solved: all four parts (Caesar, Pigpen, an X-shaped grille, and the first sheet of the Zodiac’s 408 cipher)</div>
<nav class="toc"><a href="#result">Result</a><a href="#solved">Was it already solved?</a><a href="#source">Source</a><a href="#intro">Intro</a><a href="#ch1">Challenge 1</a><a href="#ch2">Challenge 2</a><a href="#ch3">Challenge 3</a><a href="#search">Searches</a><a href="#how">How it was found</a><a href="#credits">Credits</a></nav>
</header>
<main>

<section id="result">
<div class="hero">
<h2>Result</h2>
<div class="res">
<div class="lab">Intro (Caesar +3)</div><div class="pt">Welcome to the Zodiac killer cryptography challenge. Today we are going to test your cryptography knowledge and learn all about the zodiac killer and how he used cypher text to inform the police about his victims. Well done if you have managed to decrypt this first message. The Caesar Cipher is one of the most popular but basic cryptography methods. I hope you just used an open source decrypted and not spent ages doing this manually. Now let's try something a bit more tricky</div>
<div class="lab">Challenge 1 (Pigpen)</div><div class="pt">THIS TYPE OF CRYPTOGRAPHY IS CALLED PIGPEN AS WELL AS BEING THE NAME OF MY FAVORITE SNOOPY CHARACTER. ITS SUGGESTED THAT THE KNIGHTS TEMPLAR UTILIZED A PIGPEN CIPHER DURING THE CHRISTIAN CRUSADES</div>
<div class="lab">Challenge 2 (grille)</div><div class="pt"><b>X MARKS THE SPOT</b>: the grille is an “X” (two diagonal bars that overlap in the centre) laid over the 7 × 7 letter grid. Read row by row, the 13 cells under the X spell XMARKSTHESPOT. On the treasure map the red X is at <i>The Old Oak Tree</i>.</div>
<div class="lab">Challenge 3 (Zodiac)</div><div class="pt">I LIKE KILLING PEOPLE BECAUSE IT IS SO MUCH FUN IT IS MORE FUN THAN KILLING WILD GAME IN THE FORREST BECAUSE MAN IS THE MOST DANGEROUE ANAMAL OF ALL TO KILL SOMETHING GI…<br><span class="small muted">The symbols are rows 1–8 of the Zodiac’s 408-symbol cipher, i.e. the whole third mailed to the Vallejo Times-Herald on 31 July 1969, which Donald and Bettye Harden solved in August 1969. The organisers added __NDRAWN__ blue lines, and every one sits on a word break: __NDRAWN__ of the __NBREAKS__ breaks are marked. The only unmarked break is GAME | IN, at the start of row 5.</span></div>
</div>
</div>
</section>

<section id="solved">
<h2>Was it already solved?</h2>
<ul>
<li><b>Challenge 3 yes, since 1969.</b> It is not a new cipher. It is the top third (8 rows × 17 symbols) of the Zodiac’s Z408, solved by Donald and Bettye Harden of Salinas, California, a few days after it was published. Applying the standard Z408 key gives the text above. Every one of the 136 symbols matches the standard Z408 transcription (checked cell by cell below).</li>
<li><b>Intro, Challenge 1 and Challenge 2:</b> these were made by the organisers for the event. They will have given the answers on the Zoom call, but nothing was ever posted. I found no write-up, answer sheet, forum thread, Reddit post, repository or video for this event, and nothing in Gmail or Drive besides the Eventbrite e-mails and the PDF (see <a href="#search">Searches</a>). So this page is the first public solution of those three parts, as far as I can tell. They are certain: the Caesar and Pigpen texts decode letter for letter with the textbook keys, and the X grille reads a 13-letter phrase from a grid that holds only one x, one m and one p.</li>
<li>The event page called Challenge 3 “the hardest challenge of all, decrypting the zodiac killer infamous note”. An n-gram solver shows how much the organisers’ blue word-break lines help: with them, every restart solves it (__P1S_N90__/__P1S_N__ restarts at __P1S_BEST__ % letters correct). Without them, only __P1_N80__ of __P1_N__ restarts gets far (best __P1_BEST__ %). See <a href="#ch3solver">solver test</a>.</li>
</ul>
</section>

<section id="source">
<h2>Source</h2>
<div class="twocol">
<div>
<p><b>The event.</b> “Zodiac Killer Crypto Challenge from CyberSoc” was a free online Eventbrite event (<a href="https://www.eventbrite.com/e/zodiac-killer-crypto-challenge-from-cybersoc-tickets-128747123111">event 128747123111</a>; <a href="http://web.archive.org/web/20201113065820/https://www.eventbrite.com/e/zodiac-killer-crypto-challenge-from-cybersoc-tickets-128747123111">Wayback copy, 13 Nov 2020</a>). It was organised by <i>CyberSoc | The Cyber Society at Cardiff University</i> and held on Zoom on Thursday 19 November 2020, 18:00–20:00 GMT. That was 16 days before the Z340 was solved (5 December 2020). The listing said:</p>
<blockquote class="small">“Can you out smart the zodiac killer? Join our next cyber soc event to put your cryptography skills to the test. We will be learning about the different ways to decipher cipher text and you will participate in challenges ranging from easy to the hardest challenge of all, decrypting the zodiac killer infamous note!”</blockquote>
<p><b>The worksheet.</b> A 2-page A4 PDF, “Zodiac killer – cyber soc challenge”. It was exported from a Word file (“Zodiac killer challenge .docx”) on a Mac at 17:39 GMT that day. The organisers shared it as a Google Drive link at the start of the session (18:04 GMT). David Oranchak, who had signed up for the event, clipped it into his Evernote notebook at 18:11 GMT, under the note “Zodiac killer challenge”. The note itself has no text. The PDF is kept here: <a href="img/zodiac-killer-challenge.pdf">img/zodiac-killer-challenge.pdf</a>.</p>
<p>The four images are the PDF’s own embedded bitmaps, extracted losslessly with <code>pdfimages</code>: <a href="img/ch1-ciphertext.png">Challenge 1</a>, <a href="img/ch2-treasure-map.png">treasure map</a>, <a href="img/ch2-letter-grid.png">7 × 7 grid</a>, <a href="img/ch3-symbols.png">Challenge 3</a>. The Challenge 1 image is a screenshot of a web Pigpen tool’s “Ciphertext” box.</p>
</div>
<div>
<figure><img src="img/page-1.png" alt="Worksheet page 1: title, Caesar-shifted intro, Challenge 1 Pigpen ciphertext, Challenge 2 text and a hand-drawn treasure map"><figcaption>Page 1: intro, Challenge 1 and the Challenge 2 treasure map.</figcaption></figure>
<figure style="margin-top:10px"><img src="img/page-2.png" alt="Worksheet page 2: a 7x7 grid of lowercase letters and an excerpt of Zodiac cipher symbols with blue vertical lines"><figcaption>Page 2: the Challenge 2 letter grid and the Challenge 3 symbols.</figcaption></figure>
</div>
</div>
</section>

<section id="intro">
<h2>Intro: Caesar shift 3</h2>
<p>The intro paragraph keeps its spaces, capitals and punctuation, so it is easy to spot as a Caesar cipher: “wr wkh” (to the), “L” (I), “d” (a). Shifting every letter back 3 places (Zhofrph → Welcome) gives the plaintext above. Nothing else is hidden in it. One small slip in the original: “open source decrypted” presumably means “decrypter”.</p>
<div class="card"><div class="ctrl">Shift back by <input id="cs" type="range" min="0" max="25" value="3" style="width:200px"> <b id="csv">3</b></div>
<textarea id="cin" rows="4"></textarea><pre id="cout"></pre></div>
</section>

<section id="ch1">
<h2>Challenge 1: Pigpen (standard key)</h2>
<div class="twocol">
<div>
<figure><img src="img/ch1-ciphertext.png" alt="Challenge 1 ciphertext: four lines of Pigpen glyphs in a box headed Ciphertext"><figcaption>Original image (1062 × 153 px).</figcaption></figure>
<p>The glyphs are the textbook Pigpen cipher. Letters A–I are the cells of a tic-tac-toe grid, J–R are the same cells with a dot, S–V are the four quarters of an X, and W–Z are those quarters with a dot. Because the glyphs are rendered in a font, I could read them by machine (<code>work/seg_pigpen.py</code>, <code>classify_pigpen.py</code>). The script cut the 4 lines into 163 glyphs and sorted them into 13 shapes, all pixel-identical within each class. It flagged the 51 glyphs with a dot. The 13 shapes are exactly the 9 grid cells and the 4 X quarters. Mapping them with the standard key gives the plaintext with no exceptions. The first word, <span class="mono">&gt;⊓Γ∨</span>, reads THIS.</p>
<p>Peanuts trivia: Pig-Pen is a Peanuts character, not strictly a “Snoopy character”. The Knights Templar story is a popular legend about Pigpen.</p>
</div>
<div>
<h3>Full key</h3>
<div class="card scroll" id="pigkey"></div>
<p class="small muted">Standard Pigpen: A–I tic-tac-toe cells, J–R the same with a dot, S–V the four quarters of an X, W–Z the same with a dot.</p>
</div>
</div>
<h3>Re-rendered from the decryption (compare with the image line by line)</h3>
<div class="card scroll" id="pigct"></div>
<div class="card"><b>Pigpen encoder</b> <span class="small muted">type any text</span><input id="pin" type="text" value="X MARKS THE SPOT"><div id="pout" class="pig scroll" style="margin-top:8px"></div></div>
</section>

<section id="ch2">
<h2>Challenge 2: the grille is an X (“X marks the spot”)</h2>
<div class="twocol">
<div>
<p>The text says: <i>“This is a grille cypher. You must create the correct placement for the overlapping blocks to revel the plain text. To get the correct grille you must understand the person who created the cypher … Blackbeard loved using maps to find the location of hidden booty. Once he found the booty, he hid the location in the grille cypher …”</i> Below it are a hand-drawn treasure map with a red X at <i>The Old Oak Tree</i> and a 7 × 7 grid of letters.</p>
<p>The grille is the X. Two diagonal bars (“overlapping blocks”) cross in the centre cell and cover 7 + 7 − 1 = 13 cells. Reading those cells in normal order, left to right and top to bottom, gives:</p>
<p class="readout" style="color:var(--red)">X M A R K S T H E S P O T</p>
<p>That is “X marks the spot”, the pirate phrase for the X on the map. The other 36 letters are filler: <span class="mono small">__FILLER__</span>.</p>
<p><b>Why this is the intended answer, not a coincidence.</b> The grid has only one <span class="mono">x</span> (top left corner), one <span class="mono">m</span> (top right corner) and one <span class="mono">p</span>. They sit exactly where the X needs them. A grille in this exact shape reading a 13-letter phrase by chance is out of the question. The grid’s repeated letters allow __EMB__ different row-by-row selections that spell XMARKSTHESPOT (<code>work/ch2_grille.py</code>), but only one of them is a shape, and it is the X. Other simple masks give nothing: main diagonal <span class="mono">XAKTEPT</span>, anti-diagonal <span class="mono">MRSTHSO</span>, the “+” <span class="mono">NFRHIJTVHJNTE</span>. The 7 × 7 grid is also not a turning grille: the filler holds four j’s and no English.</p>
</div>
<div>
<figure><img src="img/ch2-x-grille.png" alt="The 7x7 letter grid with the two diagonals circled in red, forming an X; the circled letters read XMARKSTHESPOT"><figcaption>The X grille over the grid (<code>work/make_figures.py</code>).</figcaption></figure>
<figure style="margin-top:10px"><img src="img/ch2-treasure-map.png" alt="Hand-drawn parchment treasure map with compass, Skull Island, The Old Oak Tree with a red X, Rocky Hills Pass, Mountain side Caves, River Rapids Run, Pirate's Camp and Rouge's Bay"><figcaption>The treasure map on the worksheet. The red X is at The Old Oak Tree.</figcaption></figure>
</div>
</div>
<div class="card"><b>Try grilles</b> <span class="small muted">click cells to open or close holes; the holes are read row by row</span>
<div class="ctrl"><button data-m="x" class="on">X</button><button data-m="d1">main diagonal</button><button data-m="d2">anti-diagonal</button><button data-m="plus">+</button><button data-m="none">clear</button></div>
<div class="gr" id="gr"></div><div class="readout" id="grout"></div></div>
</section>

<section id="ch3">
<h2>Challenge 3: the first sheet of the Zodiac’s 408 cipher</h2>
<div class="twocol">
<div>
<p>The picture is the top third of the Z408, rows 1–8 × 17 symbols. That is the part the Zodiac mailed to the <i>Vallejo Times-Herald</i> on 31 July 1969 (the <i>San Francisco Examiner</i> got rows 9–16 and the <i>San Francisco Chronicle</i> rows 17–24). Someone at CyberSoc drew blue vertical lines over the symbols. I measured every blue segment (<code>work/ch3_lines2.py</code>) and assigned each to the rows it covers. In every row the lines fall exactly on the word breaks of the Hardens’ plaintext:</p>
<table class="t small"><tr><th>Row</th><th>Plaintext</th><th>Lines drawn after symbol #</th><th>Word breaks</th></tr>__DIVROWS__</table>
<p class="small muted">Row 8’s line at position 0 marks the break ALL | TO at the start of the row. The only break without a line is GAME | IN at the start of row 5. Some lines run on into the row above or below. Those overhangs were left out of the counts.</p>
<p><b>Literal reading.</b> With the Z408 key, row 6 reads literally “THE MO<b>A</b>T DANGEROUE”. The Zodiac enciphered the S of MOST with the filled triangle ▲ (transcribed <code>8</code>), which stands for A everywhere else. DANGEROUE, ANAMAL and FORREST are also in the original.</p>
</div>
<div>
<figure><img src="img/ch3-symbols.png" alt="Challenge 3 image: 8 rows of 17 Zodiac 408 cipher symbols with hand-drawn blue vertical lines between some symbols"><figcaption>Original image (549 × 320 px).</figcaption></figure>
<figure style="margin-top:10px"><a href="results/ch3_verify_sheet.png"><img src="results/ch3_verify_sheet.png" alt="Verification sheet: each of the 136 symbol crops enlarged with its Z408 transcription character in red and its plaintext letter in blue"></a><figcaption>Cell-by-cell check: every crop with its standard Z408 transcription character (red) and key letter (blue). All 136 match (<code>work/ch3_contact_sheet.py</code>).</figcaption></figure>
</div>
</div>
<div class="card scroll"><div class="ctrl"><button id="tgpt" class="on">plaintext</button><button id="tgdiv" class="on">blue lines</button><span class="small muted">Hover a symbol to highlight every copy of it.</span></div>
<div id="zg" class="zg"></div></div>

<h3>Full key for the excerpt (51 of the Z408’s 54 symbols)</h3>
<div class="twocol">
<div><div class="kgrid">__SYMROWS__</div><p class="small muted">Each box: symbol, transcription character, letter, count in the excerpt. Sorted by letter.</p></div>
<div class="scroll"><table class="t"><tr><th>Letter</th><th>Symbols</th><th>Transcr.</th><th>Count</th></tr>__LETROWS__</table>
<p class="small muted">Letters not in this excerpt: __MISSING__. The key is the standard Z408 key from the full 408-symbol cipher (repo copy in <code>zodiac-z408-last-18/data/</code>). Each symbol has one letter in the whole cipher. Transcription characters follow the usual Zodiac font, which this page uses (z340-z408 combined webfont).</p></div>
</div>

<h3 id="ch3solver">Could it be solved blind? (solver test)</h3>
<p>To test whether the 136 symbols could be solved from scratch, I ran an AZdecrypt-style homophonic hill-climber with Jarl Van Eycke’s 5-gram tables (my C port, <code>work/azsolve.c</code>) on the excerpt. I ran it with the blue lines turned into a fixed “space” symbol and without them. As same-sized controls, I also ran the other two thirds of the Z408, 136 symbols each, without spaces. Each run used 24 restarts × 3 million iterations.</p>
<table class="t"><tr><th>Input</th><th>Symbols / length</th><th>Restarts ≥ 90 % correct</th><th>Best restart</th></tr>
<tr><td>Challenge 3 <b>with</b> the blue lines as spaces (27-letter tables)</td><td class="n">52 / 168</td><td class="n">__P1S_N90__ / __P1S_N__</td><td class="n">__P1S_BEST__ %</td></tr>
<tr><td>Challenge 3 without the lines</td><td class="n">51 / 136</td><td class="n">__P1_N90__ / __P1_N__ (≥ 80 %: __P1_N80__)</td><td class="n">__P1_BEST__ %</td></tr>
<tr><td>Control: Z408 rows 9–16 (Examiner sheet)</td><td class="n">54 / 136</td><td class="n">__P2_N90__ / __P2_N__</td><td class="n">__P2_BEST__ %</td></tr>
<tr><td>Control: Z408 rows 17–24 (Chronicle sheet)</td><td class="n">51 / 136</td><td class="n">__P3_N90__ / __P3_N__</td><td class="n">__P3_BEST__ %</td></tr></table>
<p class="small">With the lines, all 24 restarts converge on the same key. It is wrong in just two single-use symbols (“WIL<b>Y</b> GAME”, “FOR<b>C</b>EST”). Without the lines, a 136-symbol Zodiac sheet is at the edge of what n-gram statistics can do. So the organisers’ dividers turned “the hardest challenge of all” into something a solver, or a patient group with crib words, can do. Outputs: <code>results/solver/</code>.</p>
</section>

<section id="search">
<h2>Searches for other copies, discussion or answers</h2>
<table class="t small"><tr><th>Where</th><th>What was found</th></tr>
<tr><td>Gmail (read-only search)</td><td>Only the Eventbrite traffic: ticket confirmation (13 Nov 2020), a reminder (17 Nov), two Zoom-link messages from the organisers (18 and 19 Nov), and the listing as forwarded to Dave by an acquaintance. No follow-up, answers or discussion. Searches for the challenge texts (“X marks the spot”, grille, Pigpen, Snoopy, CyberSoc, Cardiff) found nothing else.</td></tr>
<tr><td>Google Drive (read-only search)</td><td>The organisers’ original “Zodiac killer challenge .pdf”, shared with Dave at 18:04 GMT on 19 Nov 2020 (the same file size as the Evernote copy, 278,705 bytes), and the Evernote clip. Nothing else.</td></tr>
<tr><td>Web</td><td>The Eventbrite page (live, and a Wayback copy from 13 Nov 2020) with the description quoted above. No write-up, slides, answer sheet or social-media post. Searches for the intro ciphertext, the Pigpen plaintext and the grille wording found nothing. The treasure map is a generic hand-drawn parchment map; its origin was not found.</td></tr>
<tr><td>Reddit</td><td>Nothing in the 47,495-post r/codes index. Nothing on Arctic Shift or Pullpush for CyberSoc, Cardiff, or the challenge wording, including all r/ZodiacKiller posts from 10–30 Nov 2020. Several Arctic Shift full-text queries timed out.</td></tr>
<tr><td>GitHub code search</td><td>No repository with the worksheet texts.</td></tr>
<tr><td>Zodiac forum archives</td><td>__FORUM__</td></tr>
</table>
</section>

<section id="how">
<h2>How it was found</h2>
<ol>
<li>The private Drive lead index listed the Evernote note “Zodiac killer challenge” as an unread PDF from Nov 2020. The note’s attachment folder holds the PDF.</li>
<li><code>pdftotext</code> gave the intro text. A Caesar shift of 3 was obvious from “wr wkh”. <code>pdfimages</code> extracted the four embedded images losslessly.</li>
<li>Challenge 1 was segmented and clustered by machine. Then the standard Pigpen key was applied.</li>
<li>Challenge 2: the letter counts ruled out place names from the map (there is no l, d, u or c). The phrase XMARKSTHESPOT fits the counts exactly, with the grid’s only x, m and p in the right places. The X-shaped mask then read it directly.</li>
<li>Challenge 3: the symbols were recognised as Z408 row 1 (<span class="zf">9%P/Z/UB%kOR=pX=B</span> = ILIKEKILLINGPEOPL). Each cell was checked against the standard transcription. The blue lines were measured against the plaintext’s word breaks.</li>
<li>Gmail, Drive, the web, Reddit archives, GitHub and local Zodiac forum mirrors were searched for any other record.</li>
</ol>
<p class="small">Scripts: <code>work/seg_pigpen.py</code>, <code>work/classify_pigpen.py</code>, <code>work/decode_pigpen.py</code>, <code>work/ch2_grille.py</code>, <code>work/ch3_lines.py</code>, <code>work/ch3_lines2.py</code>, <code>work/z408_key_check.py</code>, <code>work/ch3_contact_sheet.py</code>, <code>work/ch3_make_inputs.py</code>, <code>work/azsolve.c</code>, <code>work/make_figures.py</code>, <code>work/build_report.py</code>. Results in <code>results/</code>.</p>
</section>

<section id="credits">
<h2>Credits</h2>
<ul>
<li><b>CyberSoc, the Cyber Society at Cardiff University</b>: event organisers and authors of the worksheet (intro, Challenges 1–2, the dividers on Challenge 3). The authors are not named on the public listing.</li>
<li><b>The Zodiac</b>: the Z408 cipher (1969). <b>Donald and Bettye Harden</b>: its solution (August 1969).</li>
<li><b>Jarl Van Eycke</b>: AZdecrypt, whose solver core and 5-gram tables (jarlve reddit v1912, with and without spaces) the solver test uses.</li>
<li>Z340/Z408 combined webfont, as used elsewhere in this repository.</li>
<li>Research and report: David Oranchak (attendee, 2020), with Claude (2026).</li>
</ul>
</section>
</main>
<script>
const DATA = __DATA__;
// ---- Caesar
const cin = document.getElementById('cin'), cs = document.getElementById('cs');
cin.value = DATA.intro;
function caesar(){const k=+cs.value;document.getElementById('csv').textContent=k;
 document.getElementById('cout').textContent=cin.value.replace(/[a-z]/gi,c=>{const b=c<='Z'?65:97;return String.fromCharCode((c.charCodeAt(0)-b-k+26*2)%26+b);});}
cs.oninput=caesar; cin.oninput=caesar; caesar();
// ---- Pigpen glyph renderer (standard key)
function pig(L, s){
  s = s||22; const c = L.toUpperCase().charCodeAt(0)-65; if (c<0||c>25) return `<svg width="${s*0.6}" height="${s}"></svg>`;
  const w=s, h=s, m=2, sw=Math.max(2,s/9); let p='', dot=false, idx;
  if (c<18){ idx=c%9; dot=c>=9; const r=Math.floor(idx/3), q=idx%3;
    if (r>0) p+=`M${m},${m}H${w-m}`; if (r<2) p+=`M${m},${h-m}H${w-m}`;
    if (q>0) p+=`M${m},${m}V${h-m}`; if (q<2) p+=`M${w-m},${m}V${h-m}`;
  } else { idx=(c-18)%4; dot=c>=22;
    if (idx==0) p=`M${m},${m}L${w/2},${h-m}L${w-m},${m}`;       // S: V
    if (idx==1) p=`M${m},${m}L${w-m},${h/2}L${m},${h-m}`;       // T: >
    if (idx==2) p=`M${w-m},${m}L${m},${h/2}L${w-m},${h-m}`;     // U: <
    if (idx==3) p=`M${m},${h-m}L${w/2},${m}L${w-m},${h-m}`;     // V: ^
  }
  let d=''; if (dot){ let cx=w/2, cy=h/2; if (c>=22){ if(idx==0)cy=h*0.38; if(idx==1)cx=w*0.36; if(idx==2)cx=w*0.64; if(idx==3)cy=h*0.62; }
    d=`<circle cx="${cx}" cy="${cy}" r="${s/10}" fill="currentColor"/>`; }
  return `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}"><path d="${p}" stroke="currentColor" stroke-width="${sw}" fill="none" stroke-linecap="square"/>${d}</svg>`;
}
function pigLine(t, s, labels){
  return '<div style="white-space:nowrap;margin:4px 0">'+[...t].map(ch=> ch===' ' ? `<span style="display:inline-block;width:${s*0.7}px"></span>` :
   `<span style="display:inline-block;text-align:center;margin:0 1px">${pig(ch,s)}${labels?`<br><span class="mono small">${ch}</span>`:''}</span>`).join('')+'</div>';
}
document.getElementById('pigct').innerHTML = DATA.ch1.map(l=>pigLine(l.trim(),16,true)).join('');
document.getElementById('pigkey').innerHTML = pigLine('ABCDEFGHI',20,true)+pigLine('JKLMNOPQR',20,true)+pigLine('STUV WXYZ',20,true);
const pin=document.getElementById('pin'); function penc(){document.getElementById('pout').innerHTML=pigLine(pin.value.replace(/[^A-Za-z ]/g,''),24,true);} pin.oninput=penc; penc();
// ---- Grille
const G = DATA.grid, gr = document.getElementById('gr'); let holes = new Set();
const masks = {x:[], d1:[], d2:[], plus:[], none:[]};
for (let i=0;i<7;i++){ masks.d1.push(i*7+i); masks.d2.push(i*7+6-i); masks.x.push(i*7+i,i*7+6-i); masks.plus.push(3*7+i,i*7+3); }
function drawG(){ gr.innerHTML=''; for (let r=0;r<7;r++) for (let c=0;c<7;c++){ const k=r*7+c, d=document.createElement('div');
  d.textContent=G[r][c]; if (holes.has(k)) d.className='h'; d.onclick=()=>{holes.has(k)?holes.delete(k):holes.add(k); drawG();}; gr.appendChild(d);}
  document.getElementById('grout').textContent=[...holes].sort((a,b)=>a-b).map(k=>G[Math.floor(k/7)][k%7]).join('').toUpperCase()||'(no holes)'; }
document.querySelectorAll('[data-m]').forEach(b=>b.onclick=()=>{document.querySelectorAll('[data-m]').forEach(x=>x.classList.remove('on')); b.classList.add('on'); holes=new Set(masks[b.dataset.m]); drawG();});
holes=new Set(masks.x); drawG();
// ---- Zodiac grid
const zg=document.getElementById('zg');
DATA.rows3.forEach((row,ri)=>{ const dv=new Set(DATA.dividers[ri+1]||[]);
  [...row].forEach((ch,ci)=>{ const c=document.createElement('div'); c.className='c'+(dv.has(ci)?' d':''); c.dataset.s=ch;
   c.title=`row ${ri+1}, col ${ci+1}: ${ch} = ${DATA.plain3[ri][ci]}`;
   const s=document.createElement('span'); s.className='s'; s.textContent=ch; const p=document.createElement('span'); p.className='p'; p.textContent=DATA.plain3[ri][ci];
   c.appendChild(s); c.appendChild(p);
   c.onmouseenter=()=>zg.querySelectorAll('.c').forEach(e=>e.classList.toggle('hl', e.dataset.s===ch));
   c.onmouseleave=()=>zg.querySelectorAll('.c').forEach(e=>e.classList.remove('hl'));
   zg.appendChild(c); }); });
function tg(id,cls){const b=document.getElementById(id); b.onclick=()=>{b.classList.toggle('on'); zg.classList.toggle(cls,!b.classList.contains('on'));};}
tg('tgpt','nopt'); tg('tgdiv','nodiv');
</script>
</body>
</html>
'''
WORDS = "I LIKE KILLING PEOPLE BECAUSE IT IS SO MUCH FUN IT IS MORE FUN THAN KILLING WILD GAME IN THE FORREST BECAUSE MAN IS THE MOAT DANGEROUE ANAMAL OF ALL TO KILL SOMETHING GI".split()
divrows = ''
for r in dv['rows']:
    i = r['row']; pt = plain3[i - 1]
    seg = ''.join(('|' if j in r['expected'] or (j == 0 and r['row_starts_word']) else '') + pt[j] for j in range(17))
    divrows += f'<tr><td class="n">{i}</td><td class="mono">{html.escape(seg)}</td><td class="mono">{", ".join(map(str, r["drawn"]))}</td><td class="mono">{", ".join(map(str, ([0] if r["row_starts_word"] else []) + r["expected"]))}</td></tr>'
forum = open(f'{D}/work/forum_search_note.txt').read().strip() if os.path.exists(f'{D}/work/forum_search_note.txt') else 'Not searched.'
rep = {
    '__FONT__': font64, '__DATA__': json.dumps(data), '__FILLER__': g2['filler'].upper(), '__EMB__': str(g2['embeddings']),
    '__DIVROWS__': divrows, '__SYMROWS__': sym_rows, '__LETROWS__': let_rows, '__MISSING__': ', '.join(missing),
    '__NDRAWN__': str(ndrawn), '__NBREAKS__': str(nbreaks), '__FORUM__': forum,
}
for k, s in S.items():
    K = k.upper()
    rep[f'__{K}_N__'] = str(s['n']); rep[f'__{K}_N90__'] = str(s['n90']); rep[f'__{K}_N80__'] = str(s['n80'])
    rep[f'__{K}_BEST__'] = f"{100 * s['best_acc']:.1f}"
for k, v in rep.items(): page = page.replace(k, v)
left = re.findall(r'__[A-Z0-9_]+__', page)
assert not left, left
open(f'{D}/index.html', 'w').write(page)
print('wrote', len(page), 'bytes; breaks', nbreaks, 'drawn', ndrawn)
