"""build_report.py: writes ../index.html for the r/MBS47 subreddit report."""
import os, sys, html, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from report_data import P, REPOSTS, UNSOLVED, R, c, u
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'index.html')
esc = html.escape

n_new = sum(p['status'] == 'new' for p in P)
n_solved = sum(p['status'] == 'solved' for p in P)
n_open = sum(p['status'] == 'open' for p in P)

CSS = r"""
:root{--bg:#fafaf8;--fg:#1d1d1b;--muted:#666662;--line:#dcdcd4;--card:#fff;--accent:#0b6e4f;--accent-bg:#e3f3ec;
--warn:#a4400f;--warn-bg:#fbeadf;--spare:#efeee9;--new:#2357a8;--new-bg:#e6eefb;--open:#8a8a84;
--mono:Menlo,Consolas,"DejaVu Sans Mono",ui-monospace,monospace}
@media (prefers-color-scheme:dark){:root{--bg:#17181a;--fg:#e8e8e3;--muted:#9c9c94;--line:#333537;--card:#1f2022;
--accent:#5fd1a2;--accent-bg:#173326;--warn:#f0a070;--warn-bg:#3a2416;--spare:#2a2b2d;--new:#8db4f5;--new-bg:#1c2a40;--open:#8a8a84}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1120px;margin:0 auto;padding:32px 20px 80px}
h1{font-size:1.6rem;margin:0 0 4px;line-height:1.25}
h2{font-size:1.2rem;margin:44px 0 8px;padding-top:10px;border-top:1px solid var(--line)}
h3{font-size:1rem;margin:22px 0 6px}
p{margin:8px 0}.sub{color:var(--muted);margin-bottom:18px}
code,.mono{font-family:var(--mono);font-size:.88em}
a{color:var(--accent)}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:12px 0}
.answer{background:var(--accent-bg);border-color:var(--accent)}
.label{font-size:.75rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin-bottom:4px}
.note{background:var(--warn-bg);border:1px solid var(--warn);border-radius:8px;padding:10px 14px;font-size:.93rem;margin:12px 0}
pre.ct{font-family:var(--mono);font-size:.9rem;white-space:pre-wrap;word-break:break-word;margin:4px 0;background:var(--spare);padding:8px 10px;border-radius:6px}
.pt{font-family:var(--mono);font-weight:650;letter-spacing:.03em}
table{border-collapse:collapse;font-size:.88rem}
th,td{border-bottom:1px solid var(--line);padding:5px 8px;text-align:left;vertical-align:top}
th{color:var(--muted);font-weight:600}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
ul,ol{margin:6px 0 6px 22px;padding:0}li{margin:4px 0}
.small{font-size:.86rem;color:var(--muted)}
details{margin:8px 0}summary{cursor:pointer;color:var(--muted);font-size:.92rem}
.badge{display:inline-block;font-size:.72rem;font-weight:700;letter-spacing:.04em;padding:1px 7px;border-radius:10px;white-space:nowrap}
.b-new{background:var(--new-bg);color:var(--new);border:1px solid var(--new)}
.b-solved{background:var(--accent-bg);color:var(--accent);border:1px solid var(--accent)}
.b-open{background:var(--spare);color:var(--open);border:1px solid var(--line)}
img.th{width:78px;height:auto;border-radius:4px;border:1px solid var(--line);display:block}
.stats{display:flex;flex-wrap:wrap;gap:10px;margin:10px 0}
.stat{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px 14px;min-width:120px}
.stat b{display:block;font-size:1.5rem;line-height:1.1}
.toc{columns:2;font-size:.93rem}@media (max-width:700px){.toc{columns:1}}
table.key{border-collapse:separate;border-spacing:3px;font-family:var(--mono);font-size:.9rem}
table.key td,table.key th{border:none;text-align:center;padding:3px 5px;min-width:24px}
table.key th{color:var(--muted);font-weight:500;font-size:.75rem}
table.key td.c{background:var(--spare);border-radius:4px}
table.key td.p{background:var(--accent-bg);color:var(--accent);border-radius:4px;font-weight:700}
table.key td.k{background:var(--new-bg);color:var(--new);border-radius:4px}
button,select,input{font:inherit;font-size:.88rem}
button{padding:4px 12px;border:1px solid var(--line);border-radius:6px;background:var(--card);color:var(--fg);cursor:pointer}
button:hover{border-color:var(--accent)}
select,input[type=text],input[type=number]{padding:3px 6px;border:1px solid var(--line);border-radius:6px;background:var(--card);color:var(--fg)}
textarea{width:100%;font-family:var(--mono);font-size:.9rem;padding:8px;border:1px solid var(--line);border-radius:6px;background:var(--card);color:var(--fg)}
.ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0}
.rf{font-family:var(--mono);border-collapse:separate;border-spacing:2px;font-size:.85rem}
.rf td{width:20px;height:22px;text-align:center;border:none;padding:0;border-radius:3px}
.rf td.ch{background:var(--spare)}
.rf td.on{background:var(--accent);color:var(--bg);font-weight:700}
.rf td.done{background:var(--accent-bg);color:var(--accent)}
.strip{font-family:var(--mono);font-size:.98rem;line-height:1.9;word-break:break-word}
.strip span{padding:1px 1px;border-radius:3px}
.strip span.on{background:var(--accent);color:var(--bg)}
.strip span.done{background:var(--accent-bg)}
.vig{display:flex;flex-wrap:wrap;gap:3px;font-family:var(--mono);font-size:.85rem}
.vig .col{display:flex;flex-direction:column;align-items:center;border:1px solid var(--line);border-radius:5px;padding:2px 4px;min-width:24px;background:var(--card)}
.vig .col.sp{border:none;background:none;min-width:10px}
.vig .col .k{color:var(--new)}.vig .col .p{color:var(--accent);font-weight:700}.vig .col .s{font-size:.62rem;color:var(--muted)}
.tgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:0 18px}.tgrid h3{margin:14px 0 4px}
.pass{color:var(--accent);font-weight:700}.fail{color:var(--warn);font-weight:700}
"""

def badge(st):
    return {'new': '<span class="badge b-new">SOLVED · NEW</span>',
            'solved': '<span class="badge b-solved">SOLVED</span>',
            'open': '<span class="badge b-open">MAIN OPEN</span>'}[st]

rows = []
for p in P:
    link = f'{R}{p["pid"]}/'
    cites = ' '.join(f'<a href="{c(a, b)}">[{b}]</a>' for a, b in p['cites'])
    rows.append(f'<tr id="p{p["n"]}"><td class="num"><b>{p["n"]}</b></td>'
                f'<td><a href="{link}">{p["pid"]}</a><br><span class="small" style="white-space:nowrap">{p["date"]}</span></td>'
                f'<td><a href="src/img/{p["img"]}"><img class="th" loading="lazy" src="src/img/{p["img"]}" alt="puzzle {p["n"]}"></a></td>'
                f'<td>{esc(p["main"])}</td><td>{badge(p["status"])}</td><td>{p["ans"]} <span class="small">{cites}</span></td></tr>')
TABLE = '\n'.join(rows)

rep_rows = '\n'.join(f'<tr><td><a href="{R}{pid}/">{pid}</a></td><td>{d}</td><td>{esc(t)}</td>'
                     f'<td><a href="src/img/{img}">{img}</a></td><td>{esc(note)}</td></tr>' for pid, d, t, img, note in REPOSTS)

def unsolved_block():
    out = []
    p38 = open(os.path.join(HERE, '..', 'results', 'p38_transcription.txt')).read().strip()
    U = dict(UNSOLVED); U[38] = p38.split('\n')
    for n in sorted(U):
        out.append(f'<div><h3 id="t{n}">#{n} <a class="small" href="#p{n}">(table row)</a></h3><pre class="ct">{esc(chr(10).join(U[n]))}</pre></div>')
    return '<div class="tgrid">' + '\n'.join(out) + '</div>'

# key tables
def vig_table(key, off, label):
    k = ''.join(chr((ord(ch) - 65 + off) % 26 + 65) for ch in key)
    head = ''.join(f'<th>{i}</th>' for i in range(len(k)))
    base = ''.join(f'<td class="c">{ch}</td>' for ch in key)
    eff = ''.join(f'<td class="k">{ch}</td>' for ch in k)
    sh = ''.join(f'<td>{ord(ch) - 65}</td>' for ch in k)
    return (f'<div class="card"><div class="label">{label}</div><table class="key"><tr><th>pos</th>{head}</tr>'
            f'<tr><th>keyword</th>{base}</tr><tr><th>+{off}</th>{eff}</tr><tr><th>shift</th>{sh}</tr></table>'
            f'<p class="small">Decrypt: plaintext = ciphertext − shift (mod 26). The key moves on only at letters; spaces and punctuation are skipped.</p></div>')

def atb8_table():
    A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    enc = {p: chr((25 - (ord(p) - 65) + 8) % 26 + 65) for p in A}
    r1 = ''.join(f'<td class="p">{p}</td>' for p in A)
    r2 = ''.join(f'<td class="c">{enc[p]}</td>' for p in A)
    return (f'<table class="key"><tr><th>plain</th>{r1}</tr><tr><th>cipher</th>{r2}</tr></table>'
            '<p class="small">Cipher = Atbash(plain) shifted +8, i.e. cipher = (33 − plain) mod 26 with A=0. To decrypt, shift back 8 '
            '(= +18), then apply Atbash.</p>')

W21 = [('WHW', 'ALL'), ('DAO', 'THE'), ('HDBOQP', 'GREATS'), ('DVHE', 'MADE'), ('VBFHZ', 'MAGIC'), ('DQAD', 'HERE'),
       ('TDFPAD', 'ECHOES'), ('TU', 'ON'), ('ADO', 'THE'), ('HXWD', 'LAKE'), ('OZNUW', 'UNTIL'), ('UDZDFPW', 'SILENCE'),
       ('UEH', 'AND'), ('QZDC', 'FIRE'), ('XGDQT', 'BROKE'), ('DAO', 'THE'), ('SWDWP', 'SPELL')]
def atbash(s):
    return ''.join(chr(155 - ord(ch)) if 'A' <= ch <= 'Z' else ch for ch in s)
def caesar(s, k):
    return ''.join(chr((ord(ch) - 65 + k) % 26 + 65) if 'A' <= ch <= 'Z' else ch for ch in s)
w21rows = []
for cw, pw in W21:
    sc = atbash(caesar(cw, 18))
    ok = sorted(sc) == sorted(pw)
    w21rows.append(f'<tr><td class="mono">{cw}</td><td class="mono">{sc}</td><td class="mono"><b>{pw}</b></td><td>{"✓" if ok else "✗"}</td></tr>')
W21T = '\n'.join(w21rows)

RAILS = [('#3', 'Braille, no rail fence', ''), ('#8 side', '2', 'none'), ('#9', '8', 'VIII'), ('#12', '5', 'none found (then words reversed)'),
         ('#13', '6', 'six-pointed star'), ('#17', '5', 'steam engine; IRAEN = 5 letters?'), ('#18', '5', 'pentagram'),
         ('#23', '3 / 3 / 5 / 5', 'none known (lines 2-4 also Caesar 5)'), ('#28', '5', 'none (inside hex + Atbash)'), ('#29 coords', '4', 'IV'),
         ('#30', '4', 'none known (line 3 Caesar 5, words shuffled)'), ('#32 w3w', '3', ''), ('#33 UTM', '8', ''), ('#34 side', '7', '')]
RAILT = '\n'.join(f'<tr><td>{a}</td><td class="num">{b}</td><td>{esc(cc)}</td></tr>' for a, b, cc in RAILS if b[0].isdigit())

with open(os.path.join(HERE, 'report_js.js')) as f:
    JS = f.read()

doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>r/MBS47: 42 picture puzzles by u/octothorne (partly solved)</title>
<style>{CSS}</style>
</head>
<body><main>
<h1>r/MBS47: 42 picture puzzles by u/octothorne, partly solved</h1>
<p class="sub">r/MBS47 · 48 posts, 2018-11-06 to 2021-02-01 · report updated 2026-12-19</p>

<div class="card answer" id="verdict">
<div class="label">Verdict: partly solved</div>
<p><b>r/MBS47</b> is a one-man puzzle series. <a href="https://www.reddit.com/user/octothorne/">u/octothorne</a> posted 42 numbered
image puzzles (“One” … “Forty Two”) between Nov 2018 and Oct 2019, then re-uploaded #1-#3 as PNGs in 2021. They are separate puzzles, not a
chain. In the author’s words, each main puzzle decodes to “a 3 to 6 line verse referring to a person, place, and/or event”. The smaller side
puzzles (Braille, Morse, QR, barcodes, coordinates, what3words) hint at the subject. The author never posted answers. He confirmed solvers’
answers in comments.</p>
<p><b>{n_solved + n_new} of 42 main verses are now decoded.</b> {n_solved} were solved in 2019, almost all by u/pgpndw; I re-encrypted each one and
it matches the image. <b>{n_new} are new here</b>:
<a href="#p4">#4</a> (Vigenère SIXTYFOUR, Italian), <a href="#p12">#12</a> (rail 5 + word reversal, Spanish: the Poe Toaster),
<a href="#p15">#15</a> (reversal), <a href="#p21">#21</a> (Atbash+8 + word anagrams) and
<a href="#p42">#42</a> (Vigenère SIXTYFOUR+9: the Halifax Explosion).
Also new: the #29 coordinates (Crowley’s Abbey of Thelema, Cefalù) and the first layer of #38 (hex with disguised digits).
Most side clues were solved by u/pgpndw and are checked here. The other {n_open} main texts are still unsolved. Thirteen of them are blocks of
letter pairs that look like one shared digraph cipher.</p>
</div>

<div class="stats">
<div class="stat"><b>42</b>numbered puzzles</div>
<div class="stat"><b>{n_solved}</b>main verses solved (2019)</div>
<div class="stat"><b>{n_new}</b>main verses solved (new)</div>
<div class="stat"><b>{n_open}</b>main texts open</div>
<div class="stat"><b>87</b>comments (all fetched)</div>
</div>

<h2 id="toc">Contents</h2>
<ol class="toc">
<li><a href="#who">Who runs it and how the puzzles relate</a></li>
<li><a href="#table">Per-puzzle table (all 42 + reposts)</a></li>
<li><a href="#new">New solutions in detail</a></li>
<li><a href="#toolbox">The author’s toolbox</a></li>
<li><a href="#keys">Key tables</a></li>
<li><a href="#viz">Visualizer: rail fence and Vigenère</a></li>
<li><a href="#tool">Encoder / decoder with presets</a></li>
<li><a href="#trans">Transcriptions of unsolved main texts</a></li>
<li><a href="#neg">Negative results</a></li>
<li><a href="#open">Open questions</a></li>
<li><a href="#sources">Sources and citations</a></li>
</ol>

<h2 id="who">1. Who runs it and how the puzzles relate</h2>
<ul>
<li><b>Author:</b> <a href="https://www.reddit.com/user/octothorne/">u/octothorne</a> made every post. The first post (“Number One”, 9ut307) was
deleted and re-posted eight minutes later as “One”. Every image has an “MBS 47” signature and nothing else identifies the author.</li>
<li><b>Structure:</b> one puzzle per post, numbered in words. They are not a chain. The puzzles do refer to each other: the author says the ring in
#3 “does refer to two other puzzles in the series”, and #14’s ROT13 line points at #18 (Warhol). His hints, posted on r/Decoders
(<a href="https://www.reddit.com/r/Decoders/comments/bbixbk/_/ekv5ewu/">ekv5ewu</a>):
<i>“1. Every puzzle decoded down to a 3 to 6 line verse referring to a person, place, and/or event. 2. The secondary puzzles in each image are not
vital to solving the main puzzle, but might give a clue to the subject of the verse. Sometimes the subject of the verse in another puzzle.
Sometimes it’s just directions to something I found interesting.”</i> He also said there is <i>“no steganography on this or any of the early puzzles”</i>
(<a href="{c('9ut5o8', 'ekpdycf')}">ekpdycf</a>).</li>
<li><b>Subjects</b> are dark or strange places and events: the Crystal Palace, Becket’s murder, Warhol’s Factory, Taliesin, Brian Jones at Cotchford
Farm, Boleskine, Stalag Luft III, Jean Seberg, D. B. Cooper, Wardenclyffe and Stanford White, Bletchley Park, the Half Moon Hotel (Abe Reles),
St. Louis Cemetery No. 1, the Poe Toaster, the Halifax Explosion and Crowley’s Abbey of Thelema.</li>
<li><b>Solutions in comments:</b> almost all are by <a href="https://www.reddit.com/user/pgpndw/">u/pgpndw</a> (April-May 2019). Others came from
u/LeppyR64, u/CodeReaper, u/camel_case_champion, u/NickSB2013, u/Mindraker, u/UserDecoder, u/Bagman67, u/Hoptoo3, u/Rizzie24 and u/decryptnewb.
No comments after 2019 except bots. Puzzles #35-#42 have no comments at all.</li>
<li><b>Cross-posts:</b> the author posted #6 twice (“History lesson in code.”, “Six months, no solution…”), #9, #5, #31 (removed) and #12 to r/codes.
Each includes the ROT13 line <code>V sbyybjrq gur ehyrf</code> = “I followed the rules”. A 2020 r/Cipher post by him
(“Deceptively simple two-week cipher”, jk35o2) is not part of MBS47.</li>
</ul>

<h2 id="table">2. Per-puzzle table</h2>
<p class="small">Badges: <span class="badge b-new">SOLVED · NEW</span> main verse decoded in this report; <span class="badge b-solved">SOLVED</span>
main verse decoded by others in 2019 (checked by re-encrypting); <span class="badge b-open">MAIN OPEN</span> main verse not decoded (side clues may be).
Bracketed ids link to the comments.</p>
<div style="overflow-x:auto">
<table>
<tr><th class="num">#</th><th>post</th><th>image</th><th>main puzzle</th><th>status</th><th>answer / method / credit</th></tr>
{TABLE}
</table>
</div>
<h3>2021 re-uploads (“season 2” never went past #3)</h3>
<table><tr><th>post</th><th>date</th><th>title</th><th>image</th><th>note</th></tr>{rep_rows}</table>

<h2 id="new">3. New solutions in detail</h2>

<h3 id="n42">#42 “Forty Two”: Vigenère, key SIXTYFOUR moved on 9 (BRGCHOXDA)</h3>
<pre class="ct">uyka jcioievj ca bfjhu
nnkas jruokgku ck iisv
yvlsi uaje gpk uidst wui
h holbf uouwzxfee rtf scpw
wif ou ac yoanv</pre>
<p>The index of coincidence is 0.042, so this is polyalphabetic. A periodic Vigenère solver found period 9, key <code>BRGCHOXDA</code>, which is
<code>SIXTYFOUR</code> with every letter moved 9 places. A dictionary attack (every word in a 53k list × 26 extra shifts) finds the same key at the top
(quadgram score −10.15; the best wrong key scores −13.4). Re-encrypting the plaintext gives the ciphertext letter for letter:</p>
<div class="card answer"><div class="pt">THEY COLLIDED AT NIGHT<br>WHITE MOUNTAIN ON FIRE<br>STEEL RAIN AND GLASS FOG<br>A TRIBE DISPLACED AND LOST<br>WHO IS TO BLAME</div></div>
<p>This is the <b>Halifax Explosion</b> (6 December 1917). The <i>Imo</i> and the munitions ship <i>Mont-Blanc</i> (“white mountain”) collided in the
harbour, and <i>Mont-Blanc</i> caught fire and blew up, raining steel and glass. The Mi’kmaq settlement at Turtle Grove was destroyed and its people were
not resettled. The inquiry blamed both ships in turn. The Morse on the man’s shoulder is too blurred to read.</p>

<h3 id="n4">#4 “FOUR”: Vigenère, key SIXTYFOUR, Italian</h3>
<p>The ciphertext runs up the corner of the building in two lines and is badly compressed. My transcription, with the letters that the decryption
corrects in brackets:</p>
<pre class="ct">MV Z[U→H]LYOXZFW ZAC LZC UAMAX SS UL[Z→R]FLB KC ZQWZVM, IT Q[V→U]OXR. [Ü→U][F→P]F AY RSM[I→J]G QI
LYSUOV KCIEY XIU KWAQ[Y→T]. QFFA MLS DBWMAO PVVWS[Y→T] YI SHKJIJU[B→G]</pre>
<p>Every correction is a likely misreading of this tiny, compressed script (U/H, Z/R, V/U, F/P, I/J, Y/T, B/G). The same key SIXTYFOUR as #42, with no
extra shift, gives Italian:</p>
<div class="card answer"><div class="pt">UN CONTADINO CHE GLI DIEDE UN GRANDE RE UCCIDE, LA SPADA. CHI HA MESSO IL<br>
SANGUE SULLA SUA TESTA. XHAM(?) SUA VEDOVA, VEDOVA AD ENTRAMBI</div></div>
<p>Roughly: “A peasant who gave him a great king kills, the sword. Who put the blood on his head. … his widow, widow to both.” The Italian reads like
a machine translation. At the last sentence the key slips back one place: <code>QFFA</code> starts at key letter T (position 3) instead of Y (position
4). After that the key runs on normally (SUA, VEDOVA, VEDOVA, AD, ENTRAMBI). The four-letter word decrypts to XHAM / VHAM, which is not Italian.
<code>QFFU</code> at the expected key position would be <b>SARÀ</b> (“will be”), but then the following words would not fit. So the author probably
made a slip here. The subject is not identified. Clues: barcode “The view from a hill”; the photo shows an early-1900s brick office building.</p>

<h3 id="n12">#12 “TWELVE”: 5-rail fence per line, then every word reversed (Spanish)</h3>
<pre class="ct">SCA ASYNO GCRO
NR SUIBLDCO N AAUSDN DRIEI
NRPUI R TOILUDVAA
SOLA MLIRCOALAÁCSOM P</pre>
<p>Rail fence with 5 rails on each line, with spaces counted as characters, gives <code>SASOR Y CANGOC / NU SIDNIRB NE AL DADIRUCSO / NU LAUTIR ODAVIRP /
SARAMÁC OMOC SALLILOP</code>. Reversing each word:</p>
<div class="card answer"><div class="pt">ROSAS Y COGNAC<br>UN BRINDIS EN LA OSCURIDAD<br>UN RITUAL PRIVADO<br>CÁMARAS COMO POLILLAS</div></div>
<p>“Roses and cognac / a toast in the dark / a private ritual / cameras like moths”: the <b>Poe Toaster</b>, who left three roses and a half-bottle of
cognac on Poe’s Baltimore grave each 19 January and drew crowds of photographers. The side clue 5-18-15-13-9-20-12-1-2 1849 = EROMITLAB (Baltimore
reversed) and the year of Poe’s death (u/pgpndw; Poe suggested by u/Rizzie24). The forest photo is the same in the r/codes cross-post, whose
transcription line 3 is <code>NRPUIR TOILUDVAA</code> without the space. The image has the space, and the decryption needs it.</p>

<h3 id="n21">#21 “TWENTY ONE”: Atbash+8, then the letters of each word shuffled</h3>
<pre class="ct">WHW DAO HDBOQP DVHE VBFHZ DQAD
TDFPAD TU ADO HXWD
OZNUW UDZDFPW UEH QZDC
XGDQT DAO SWDWP</pre>
<p>Word lengths and repeats (<code>DAO</code> ×3, <code>WHW</code>) suggest substitution only. A per-line chi-square test against English for all
Caesar and Atbash+Caesar shifts points at Atbash with shift 8. Decrypting gives anagrams of words (<code>LAL EHT AEGTRS EMAD MGCAI ERHE …</code>),
the same word scrambling as #30:</p>
<table><tr><th>cipher</th><th>shift 18 + Atbash</th><th>unscrambled</th><th>same letters</th></tr>{W21T}</table>
<div class="card answer"><div class="pt">ALL THE GREATS MADE MAGIC HERE<br>ECHOES ON THE LAKE<br>UNTIL SILENCE AND FIRE<br>BROKE THE SPELL</div></div>
<p>The subject (a music venue by a lake that burned) and the line <code>54° 1 40 0 ° 41W 2 ,0 5N</code> are unsolved. No rail-fence reading of that
line gives a valid DMS coordinate.</p>

<h3 id="n15">#15 “FIFTEEN”: plain reversal</h3>
<p>The two brush-script columns read <code>DR AH EB OT SA HG</code> and <code>NI HT YR EV ET ON</code>. Reading left column then right column and reversing
the whole string gives <b class="pt">NOT EVERYTHING HAS TO BE HARD</b>. The newspaper is the 1950 Nicole Riche “kidnapping” hoax and the numbers read
“she was found safe” (u/pgpndw).</p>

<h3 id="n29">#29 “Twenty nine”: the coordinate line (4 rails, hint IV)</h3>
<p><code>342316402S42 97 07</code> with a 4-rail fence gives <code>33S 414620 4209772</code>: UTM zone 33S = 38.0316 N, 14.0271 E, the Villa Santa Barbara at
Cefalù, Sicily. That is Aleister Crowley’s <b>Abbey of Thelema</b> (1920-23), which fits #24’s Boleskine House. The main verse is unsolved. Lines 2-4 give
English-like letter counts after shifting back 2, but no rail fence (2-12 rails, every start offset), word reversal or anagram reading turns them
into words.</p>

<h3 id="n38">#38 “Thirty eight”: hex with disguised digits (first layer)</h3>
<p>The grid uses exactly 16 different letters in second position, the number of hex digits. <code>yq</code> is 38% of all pairs (space = 0x20) and
<code>qa</code> appears at line ends (newline = 0x0A). Pairs starting with <code>u</code> take 13 different second letters, so <code>u</code> cannot
be 7 (0x70-0x7A has only 11 letters). That forces u=6 and t=7. The pairs starting with t then use exactly the eleven digits 0-A, so x, z, s, w, v and r
take 1, 3, 4, 5, 8 and 9. v and w also open lines, so they are 4/5 (capitals), leaving x, z, s and r for 1, 3, 8 and 9. f, e, d, b and c take B-F. The result is five lines of one- and two-letter groups, like <code>As z a cv  fd qs  uo h w gk sb</code>. That is another
letter-pair text, not English. The 5,760 remaining digit assignments cannot be told apart without solving that second layer.</p>

<h2 id="toolbox">4. The author’s toolbox (from the verified solutions)</h2>
<ul>
<li><b>Rail fence on each line, spaces counted</b>, so spacing matters. The rail count is often hinted in the picture: VIII (#9), six-pointed star (#13),
pentagram (#18), IV (#29), a steam engine (#17). Used in #8, #9, #12, #13, #17, #18, #23, #28, #29, #30, #32, #33, #34.</li>
<li><b>Caesar or Atbash+Caesar</b>, sometimes on only one line (#23 lines 2-4 shift 5; #30 line 3 shift 5; #20 what3words shift 9; #23 what3words Atbash+5;
#21 Atbash+8; #24 A1Z26 + shift 2/3; #16 Atbash).</li>
<li><b>Word-level steps:</b> letters of each word shuffled (#21, #30) and each word reversed (#12).</li>
<li><b>Vigenère with key SIXTYFOUR</b> (#4 shift 0, #42 shift 9). Puzzles #5, #6, #26, #27 and #37 have the same flat letter counts but do not yield to
SIXTYFOUR (see <a href="#neg">negative results</a>).</li>
<li><b>Encodings:</b> Braille (contracted, with capital and number signs), Morse, flag semaphore, A1Z26 forward and reversed, ROT13, hex ASCII,
DNA codons, QR, Code 128, UTM grid references, decimal lat/long and what3words.</li>
<li><b>Languages:</b> English, French (#16), Spanish (#12, #13) and Italian (#4).</li>
<li><b>Letter-pair blocks</b> (#1, #2, #3 ring, #7, #8, #14, #22, #31, #32, #34, #36, #39, #40, #41, and #38’s second layer). They share many pairs
(<code>NN GE MG BM EM ZG KY MS</code>), and #1 and #2 both end in <code>RW HF BM</code>. That suggests one digraph system and key across the series.
Unsolved.</li>
</ul>

<h2 id="keys">5. Key tables</h2>
{vig_table('SIXTYFOUR', 0, '#4: Vigenère key SIXTYFOUR (shift 0)')}
{vig_table('SIXTYFOUR', 9, '#42: Vigenère key SIXTYFOUR + 9 = BRGCHOXDA')}
<div class="card"><div class="label">#21: Atbash + 8 substitution (full alphabet)</div>{atb8_table()}</div>
<div class="card"><div class="label">Rail counts in the verified solutions</div>
<table><tr><th>puzzle</th><th class="num">rails</th><th>hint in picture</th></tr>{RAILT}</table>
<p class="small">All rail fences start at the top rail (offset 0). Each line of the poem is fenced separately, with spaces treated as characters.</p></div>
<div class="card"><div class="label">Other side-clue keys</div><table>
<tr><th>puzzle</th><th>cipher text</th><th>step</th><th>result</th></tr>
<tr><td>#14</td><td class="mono">naql ohvyg ure n cynfgvp gbzo</td><td>ROT13</td><td>andy built her a plastic tomb</td></tr>
<tr><td>#16 side</td><td class="mono">PF.TIL.IWSI.DDD</td><td>Atbash, reverse</td><td>WWW.RHDR.ORG.UK</td></tr>
<tr><td>#20</td><td class="mono">///OUXXMYUJRW.UNWPCQB.NGYNACB</td><td>Caesar −9</td><td>///FLOODPLAIN.LENGTHS.EXPERTS</td></tr>
<tr><td>#23</td><td class="mono">///xensqrwce.mpaacx.lqhwc</td><td>Atbash, Caesar +5</td><td>///harmonica.speech.toxic</td></tr>
<tr><td>#17</td><td class="mono">4-19-26-7-22-5-22-9 …</td><td>reversed A1Z26 (A=26)</td><td>whatever happened to iraen</td></tr>
<tr><td>#28</td><td class="mono">VI.XXV.MCMVI</td><td>Roman</td><td>25 June 1906</td></tr>
</table></div>

<h2 id="viz">6. Visualizer</h2>
<div class="card">
<div class="label">Rail fence: how one line is written and read</div>
<div class="ctrl"><label>Line <select id="rfSel"></select></label>
<button id="rfPrev">◀</button><button id="rfPlay">▶ play</button><button id="rfNext">▶</button><button id="rfAll">show all</button>
<span class="small" id="rfInfo"></span></div>
<div style="overflow-x:auto"><table class="rf" id="rfGrid"></table></div>
<p class="small">Plaintext is written in a zigzag over the rails, then read rail by rail. The highlighted cell is the plaintext position of the highlighted
ciphertext character below.</p>
<div class="strip" id="rfCt"></div>
</div>
<div class="card">
<div class="label">Vigenère alignment</div>
<div class="ctrl"><label>Puzzle <select id="vgSel"><option value="42">#42 SIXTYFOUR + 9</option><option value="4">#4 SIXTYFOUR (with the slip)</option></select></label></div>
<div class="vig" id="vgOut"></div>
<p class="small">Each box: ciphertext letter (top), key letter (blue), plaintext (green), shift (grey). Spaces and punctuation do not use up a key letter.</p>
</div>

<h2 id="tool">7. Encoder / decoder</h2>
<div class="card">
<div class="ctrl"><label>Preset <select id="tlPreset"></select></label><button id="tlLoad">load</button>
<span class="small">Steps run in order on each line when decoding, and in reverse order (inverted) when encoding.</span></div>
<label class="small">Steps, one per line: <code>rail R [offset]</code>, <code>rail 3,5,5</code> (rails per line), <code>caesar K [lines]</code>,
<code>atbash</code>, <code>vig KEY [shift] [vig|beau|var] [phases]</code>, <code>wordrev</code>, <code>reverse</code>, <code>hex</code>.</label>
<textarea id="tlSteps" rows="4"></textarea>
<div class="ctrl"><button id="tlDec">decode ↓</button><button id="tlEnc">↑ encode</button></div>
<label class="small">Ciphertext</label><textarea id="tlCt" rows="6"></textarea>
<label class="small">Plaintext</label><textarea id="tlPt" rows="6"></textarea>
<p class="small" id="tlNote"></p>
</div>
<div class="card"><div class="label">Self-test (runs on page load)</div><div id="selftest" class="small">running…</div></div>

<h2 id="trans">8. Transcriptions of unsolved main texts</h2>
<p class="small">From the original JPEGs (most are 300-700 px wide, so some letters are uncertain). Dots inside pairs (<code>.CY</code>, <code>G.M</code>) are in
the images.</p>
{unsolved_block()}

<h2 id="neg">9. Negative results</h2>
<ul>
<li><b>Polyalphabetic-looking texts #5, #6, #26, #27, #37:</b> periodic Vigenère, Beaufort and Variant (periods 1-10) scored with English, Italian,
Spanish, French, German, Portuguese and Dutch letter statistics found nothing. As a check, the same solver recovers #4 and #42. A dictionary key attack
(53k words and number words 0-2029, × 26 extra shifts, × Vigenère, Beaufort, Variant and their autokey forms, × 7 languages) also found nothing.
SIXTYFOUR, FORTYSEVEN, MBS, OCTOTHORNE and the title number words, combined with per-line rail fences in both orders, found nothing.</li>
<li><b>Mono-looking texts #10, #20, #24, #29, #33:</b> Caesar/Atbash × rail fence 1-12 (all offsets, spaces kept, padding variants) × none, word-reverse
or line-reverse, scored by dictionary words and per-word anagrams in English, Spanish, French and Italian: nothing. Simulated-annealing
substitution and substitution+word-anagram solvers: nothing readable. For #10 I also tried capital Z as a letter, as a space and removed.</li>
<li><b>Letter-pair blocks:</b> Playfair, four-square and two-square with dictionary keys, and annealed Playfair and four-square on the pooled #1, #2, #14 and
#34 text, found nothing. In planted tests the annealer recovers Playfair at about 370 letters (not 120) and four-square at 240, so the pooled text is
borderline. The pairs contain doubled letters (NN, WW, VV, PP, OO, BB, DD), which rules out standard Playfair. #1, #2, #14 and #34 have no J. The pool has
237 different pairs in 369. Letter IC is 0.048-0.055.</li>
<li><b>#28 top line</b> <code>CYPRULZQCT.UVZNNCGQ.WCUUI</code> (looks like what3words): Caesar/Atbash × rail fence and dictionary-key Vigenère give no
three-word address.</li>
<li><b>#35 coordinate line</b> and <b>#21 coordinate line</b>: no rail fence (2-15 rails, both directions, reversed) gives a valid DMS coordinate.</li>
<li>Web search for “MBS47” and the verse lines found no outside discussion.</li>
</ul>

<h2 id="open">10. Open questions</h2>
<ul>
<li>The letter-pair system behind 13 puzzles (plus the #3 ring and #38’s second layer). If it is one key for the series, a crib would crack it, for
example the subject of #1 (Empire State Building photo with “windmills and tulips”) or the ring in #3, which “refers to two other puzzles”.</li>
<li>#4: the subject. “His widow, widow to both” and “the view from a hill” suggest a story like Gruoch (Lady Macbeth), widowed by both husbands, but this is
a guess. The first word of the last sentence is unread.</li>
<li>#21: which lakeside venue (“all the greats made magic here … until silence and fire broke the spell”)? The coordinate line is unsolved.</li>
<li>#9 and #13 subjects were never named. #13 might be the Principality of Sealand (“a land without land … citizens of an ideal”). #9 is unknown.</li>
<li>#5, #6, #26, #27, #37: polyalphabetic with an unknown key. SIXTYFOUR works for #4 and #42 only.</li>
<li>#29 main verse, #10, #20, #24, #25, #33: substitution-type texts with no known layer order.</li>
<li>#35 tilde numbers (only 7, 8, 12, 13, 21 and 25 occur; <code>12~21 8~21~13</code> repeats like a refrain); circular barcodes (#11) and the Code 128-style
barcodes of #13 and #19; #42 Morse.</li>
<li>The #9 bit.ly link is dead (the author says it led to a Rumi poem).</li>
</ul>

<h2 id="sources">11. Sources and citations</h2>
<ul>
<li>Subreddit: <a href="https://www.reddit.com/r/MBS47/">r/MBS47</a>. All 48 posts and 87 comments came from the Arctic Shift archive
(<code>src/posts_p1.json</code>, <code>src/comments_*.json</code>), with all images in <code>src/img/</code>. The author’s other posts and comments are in
<code>src/author/</code> and the cross-posts in <code>src/crossposts/</code>.</li>
<li>Main solver: <a href="https://www.reddit.com/user/pgpndw/">u/pgpndw</a>, who solved #3, #9, #13, #16, #17, #18, #23, #28 and #30 and most side clues
(links in the table).</li>
<li><a href="https://www.reddit.com/user/LeppyR64/">u/LeppyR64</a> spotted what3words (#20, #23, #32);
<a href="https://www.reddit.com/user/CodeReaper/">u/CodeReaper</a> made the first Braille reading of #1;
<a href="https://www.reddit.com/user/camel_case_champion/">u/camel_case_champion</a> found the #9 Morse URL and made the r/Decoders list post;
<a href="https://www.reddit.com/user/NickSB2013/">u/NickSB2013</a> corrected the #9 transcription;
<a href="https://www.reddit.com/user/Mindraker/">u/Mindraker</a> and <a href="https://www.reddit.com/user/UserDecoder/">u/UserDecoder</a> read the #6
semaphore; <a href="https://www.reddit.com/user/Bagman67/">u/Bagman67</a> transcribed the #5 Braille digits;
<a href="https://www.reddit.com/user/decryptnewb/">u/decryptnewb</a> identified the Leviathan cross (#5);
<a href="https://www.reddit.com/user/Hoptoo3/">u/Hoptoo3</a> and <a href="https://www.reddit.com/user/Rizzie24/">u/Rizzie24</a> covered #12
(Baltimore 1849, Poe).</li>
<li>r/codes cross-posts: <a href="https://www.reddit.com/r/codes/comments/bbeohv/">bbeohv</a> (#6),
<a href="https://www.reddit.com/r/codes/comments/bbi5zw/">bbi5zw</a> (#9), <a href="https://www.reddit.com/r/codes/comments/bcinyq/">bcinyq</a> (#5),
<a href="https://www.reddit.com/r/codes/comments/bx9edn/">bx9edn</a> (#6 again), <a href="https://www.reddit.com/r/codes/comments/chk0ys/">chk0ys</a> (#12);
r/Decoders <a href="https://www.reddit.com/r/Decoders/comments/bbixbk/">bbixbk</a> (author’s hints).</li>
<li>Work files: <code>work/</code> (solvers: <code>vigsolve.py</code>, <code>vigdict.c</code>, <code>vigrail.py</code>, <code>megascan.py</code>, <code>chi.py</code>,
<code>pfsa.c</code>, <code>p38sa.py</code>); scan outputs in <code>results/scans/</code>; all comment threads in <code>results/threads_dump.txt</code>.</li>
</ul>
<p class="small">Report generated by <code>work/build_report.py</code>.</p>
</main>
<script>
{JS}
</script>
</body></html>
"""
open(OUT, 'w').write(doc)
print('wrote', OUT, len(doc))
