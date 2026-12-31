#!/usr/bin/env python3
"""Build index.html, transcription.txt and transcription.json for r/codes 1jmx4m3
("Short corpus of a secret alphabet, can't decipher").

Run with /opt/homebrew/bin/python3.11 (needs Pillow). Boxes are in pixels of
whiteboard_copy.jpg (602 x 866, the image as posted).
"""
import html, json, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PHOTO = os.path.join(HERE, 'whiteboard_copy.jpg')
GDIR = os.path.join(HERE, 'img', 'groups')
EDIR = os.path.join(HERE, 'img', 'evidence')
os.makedirs(GDIR, exist_ok=True)
os.makedirs(EDIR, exist_ok=True)
im = Image.open(PHOTO).convert('RGB')
W0, H0 = im.size
POST = 'https://www.reddit.com/r/codes/comments/1jmx4m3/short_corpus_of_a_secret_alphabet_cant_decipher/'

# ------------------------------------------------------------------ groups
# id, message, box, OP's letters, glyph, Teeline letters, reading, confidence, note
G = [
 # Message E (the last one): read with confidence
 ('E1', 'E', (311, 35, 362, 81), 'g w', '6 ρ', 'B · R+O', 'bro', 'high',
  '6 is Teeline B. R is a long upstroke, and the small loop at its top is O; Teeline keeps a vowel at the end of a word.'),
 ('E2', 'E', (362, 34, 409, 75), 'x', '‾0', 'T · F', 'tf (OP: “wtf”)', 'high',
  'A short bar above the line is T (on the line it would be D). The narrow closed loop is F. Teeline W is a wide cup '
  'on the line, and none is written, so the letters are T‑F: the slang “tf” (“the f…”). OP’s “wtf” means the same.'),
 ('E3', 'E', (406, 28, 439, 71), 'y', '∧', 'A (full form)', 'A (OP: “???”)', 'medium',
  'Teeline’s full A is the top of a capital A. Alone it is the letter A, most likely the initial of whoever caught the '
  'writer. (Its special meanings, “after” and “able”, don’t fit here.)'),
 ('E4', 'E', (451, 20, 529, 64), 'z 1 2', 'c ʔ Γ', 'C · G · H+T', 'caught', 'high',
  'C, then the hooked G, then a tall H with the T bar joined to its top. The vowels a and u are dropped, giving c‑g‑h‑t. '
  '(Strict Teeline would also drop the silent gh.)'),
 ('E5', 'E', (315, 86, 368, 127), '3', 'ɿ_', 'M + E', 'me', 'high',
  'M is an arch. E is Teeline’s L‑shaped letter, here joined on as the foot. The final vowel is kept.'),
 ('E6', 'E', (369, 76, 428, 115), 'f u', '‾  ‑u', 'T · D+Y', 'today', 'high',
  'A T bar above the line, then D (a dash on the line) joined to Y (a u with a stem): t‑d‑y.'),
 ('E7', 'E', (453, 68, 510, 136), '—', '‖ ⌒', '—', ':(', 'high', 'Two eyes over a mouth turned down: a sad face.'),
 # Message A
 ('A1', 'A', (47, 18, 77, 58), 'a', 'L', 'E', 'E ?', 'low',
  'Teeline E is an L shape. Standing alone it may be a name initial, like the A in the last message.'),
 ('A2', 'A', (92, 18, 125, 65), 'b c', '1 0', 'H · S (or O)', 'has / his ?', 'medium',
  'A tall upright stroke on the line is H, and the loop is the S circle written large (or O). h‑s gives has or his. '
  'It could also be the number 10: Teeline writes numbers as digits.'),
 ('A3', 'A', (133, 27, 177, 72), 'd c', '7 0', 'TH · S', 'this / these / those', 'medium',
  'In Teeline a bare 7 is the outline for TH, which is why real 7s get a circle round them. TH plus the S circle is '
  't‑h‑s: this, these or those. It could also be the number 70.'),
 ('A4', 'A', (176, 36, 224, 78), 'e f', '\\  ‾', 'A · T', 'at', 'medium',
  'A short backslash is the Teeline A indicator, and the bar above the line is T.'),
 ('A5', 'A', (48, 66, 93, 114), 'g e', '6 \\', 'B · A', 'board / bored ?', 'low',
  'B plus the A indicator. With the next two signs it gives b‑a‑r‑d.'),
 ('A6', 'A', (95, 81, 161, 115), 'h', '∿', 'R + flourish', '(…r…)', 'low',
  'A long R upstroke with a small down‑up flick. The same sign ends the first word of message B.'),
 ('A7', 'A', (152, 110, 179, 124), 'i', '_', 'D', '(…d)', 'medium', 'A dash on the line is D.'),
 ('A8', 'A', (198, 86, 249, 121), 'j f', 'u ‾', 'Y · T', 'yet', 'medium',
  'Y is a u with a stem on the right, and the T bar sits above the line: y‑t, “yet”.'),
 ('A9', 'A', (246, 85, 275, 120), '?', '?', '—', '?', 'high', 'Question mark.'),
 # Message B
 ('B1', 'B', (53, 145, 196, 192), 'k l m h', 'Ꝺ o u ∿', '? · O · U · R+flourish', 'your / hour ?', 'low',
  'The first sign, a tall stroke with a hooked top, matches no standard Teeline letter. After it comes o‑u‑r, '
  'with the same R flourish as in message A.'),
 ('B2', 'B', (52, 192, 108, 236), 'd c', '7 0', 'TH · S', 'this', 'medium', 'The same pair as in message A.'),
 ('B3', 'B', (132, 198, 166, 236), 'n', 'ʃ', '? (J, R+T or SH)', '?', 'low',
  'An upright stroke with a hook at the bottom and a bar at the top. It may be J, R+T (“right”), or the longhand S '
  'that Teeline uses for SH.'),
 ('B4', 'B', (174, 200, 201, 236), '?', '?', '—', '?', 'high', 'Question mark.'),
 # Message C
 ('C1', 'C', (45, 265, 98, 319), 'o', '<ʔ', 'K + N ? or a heart', '♡ ?', 'low',
  'A “<” (Teeline K) closed off by a hook. Together they make a closed shape like a heart lying on its side.'),
 ('C2', 'C', (96, 288, 117, 319), 'e', '\\', 'A indicator (or I)', '?', 'low', 'A short down‑stroke.'),
 ('C3', 'C', (114, 265, 158, 318), 'p', 'ϑ', 'Y + S', 'yes', 'medium',
  'A u with a stem (Y), and the stem ends in the S circle: y‑s, “yes”.'),
 ('C4', 'C', (164, 272, 226, 356), '—', '‖ ◗', '—', ':D', 'high', 'A happy face with an open, filled‑in mouth.'),
 ('C5', 'C', (47, 315, 96, 363), 'q', 'V‘', 'V (+ tick)', 'very / have ?', 'low',
  'Teeline V, whose special meanings are “very” and “have”, with a small extra tick.'),
 # Message D
 ('D1', 'D', (45, 391, 86, 433), 'r', 'ɾ', 'R (+ hook)', 'are / right ?', 'low',
  'An R upstroke with a hook at the top. Alone, R stands for “are”; with T joined it would be “right”.'),
 ('D2', 'D', (103, 393, 160, 450), 'c s', '0 ℘', 'F/S/O · R+O/S', 'ours / srs / fro… ?', 'low',
  'A loop, then the same upstroke‑plus‑loop as the R+O in “bro”.'),
 ('D3', 'D', (157, 426, 179, 439), 'i', '_', 'D', 'do / day ?', 'medium', 'A dash on the line is D.'),
 ('D4', 'D', (187, 406, 232, 454), 't', 'T', 'T + downstroke (TH? TP?)', 'the / that ?', 'low',
  'A T bar with a long stroke down from its middle.'),
 ('D5', 'D', (45, 444, 99, 491), 'd g', '7 6', 'TH · B', 'the b… ? (or 76)', 'low',
  'TH, then B. It could also be the number 76.'),
 ('D6', 'D', (109, 444, 151, 491), 'u', '‑u', 'D + Y', 'day', 'medium',
  'The same D+Y stroke as in the last message’s “today”. The line above it comes from the stem of D2.'),
 ('D7', 'D', (155, 443, 190, 491), 'b c', '1 0', 'H · S', 'has / his ?', 'medium', 'The same pair as A2.'),
 ('D8', 'D', (197, 461, 255, 490), 'v', '⌊a', 'E + loop + tail', '?', 'low',
  'The L‑shaped E, then a loop with a tail along the line (E‑S‑D?).'),
 ('D9', 'D', (45, 498, 101, 545), 'd c', '7 0', 'TH · S', 'this', 'medium', 'The same pair as A3.'),
 ('D10', 'D', (105, 497, 157, 543), 'j f', 'u ‾', 'Y · T', 'yet', 'medium', 'The same pair as A8.'),
]
MSG_TEXT = {
    'A': ('a bc dc ef / gehi jf?', 'E? · has/his · this · at / board? · yet ?',
          '“E, has this … board yet?”: a guess, low confidence'),
    'B': ('klmh / dc n?', 'your/hour? · this · ? ?', 'a question about “this”: not read'),
    'C': ('oep / q', '♡? · ? · yes · :D / V', 'probably a happy “yes” answer: low confidence'),
    'D': ('r csit / dg u bc v / dc jf', 'are/right? · ? · d · T / the b…? · day · has · ? / this · yet',
          'ends “… this yet”: low confidence'),
    'E': ('gwxy z12 / 3 fu', 'bro · tf · A · caught / me · today · :(', '“bro tf, A caught me today :(”: confident'),
}
ORDER = ['A', 'B', 'C', 'D', 'E']


def crop(box, path, scale=4, pad=3):
    x0, y0, x1, y1 = box
    c = im.crop((max(0, x0 - pad), max(0, y0 - pad), min(W0, x1 + pad), min(H0, y1 + pad)))
    c = c.resize((c.width * scale, c.height * scale), Image.LANCZOS)
    c.save(path, quality=90)


for gid, *_rest in G:
    crop(_rest[1], os.path.join(GDIR, gid + '.jpg'))

# ------------------------------------------------------------------ evidence (writer's sign vs Teeline letter)
EVID = [
    ('B', (312, 46, 333, 79), ['B'], 'a “6” shape', 'bro (E), board (A), the b… (D)'),
    ('TH', (134, 28, 157, 68), ['TH'], 'a bare “7”', 'teeline.online, Numbers: “Circles are drawn around 1, 6, and 7 to '
     'differentiate them from the outlines for ‘e’, ‘b’, and ‘th’”'),
    ('E', (48, 28, 76, 57), ['E'], 'an L shape', 'also the foot of “me” (E)'),
    ('A', (407, 29, 438, 70), ['A'], 'the top of a capital A', 'the full form, used standing alone'),
    ('A (indicator)', (77, 89, 92, 114), ['A_indicator'], 'a short “\\”', 'the reduced A inside words'),
    ('T', (370, 77, 402, 89), ['T'], 'a short bar above the line', '“a short dash on the line means ‘d’ while one floating above means ‘t’”'),
    ('D', (157, 426, 179, 439), ['D'], 'a dash on the line', 'OP gave the two dashes different letters (f, i), so their heights were copied'),
    ('C', (452, 34, 480, 63), ['C'], 'a small c', 'caught (E)'),
    ('G', (476, 22, 501, 61), ['G'], 'a hook like “?” without the dot', 'caught (E)'),
    ('H + T', (497, 19, 529, 59), ['H', 'T'], 'a tall upright stroke with the T bar at its top', 'caught (E)'),
    ('F', (380, 35, 408, 74), ['F_up'], 'a narrow closed loop', 'tf (E)'),
    ('M + E', (316, 87, 367, 126), ['M', 'E'], 'an arch with an L‑foot', 'me (E)'),
    ('R + O', (331, 36, 361, 80), ['R', 'O'], 'a long upstroke with a small loop on top', 'bro (E); also in D2'),
    ('Y', (106, 518, 133, 542), ['Y'], 'a u with a stem on the right', 'yet (A, D), today (E), yes (C)'),
    ('K', (46, 267, 97, 318), ['K'], 'a “<”', 'the first sign of message C'),
    ('V', (48, 316, 95, 362), ['V'], 'a v', 'message C, line 2'),
]
for i, (name, box, *_r) in enumerate(EVID):
    crop(box, os.path.join(EDIR, f'ev{i:02d}.jpg'), scale=3, pad=2)

# ------------------------------------------------------------------ transcription files
trans = {'source': POST, 'image': 'whiteboard_copy.jpg (602x866)', 'messages': {}}
lines = ['r/codes 1jmx4m3 "Short corpus of a secret alphabet, can\'t decipher" (u/Sector_D101, 2025-03-29)',
         'Writing system: Teeline shorthand. Letters below are Teeline letter values; "+" = joined in one stroke,',
         '"·" = separate sign. Confidence: high / medium / low.', '']
for m in ORDER:
    rows = [g for g in G if g[1] == m]
    trans['messages'][m] = {
        'op_transcription': MSG_TEXT[m][0], 'reading': MSG_TEXT[m][1], 'summary': MSG_TEXT[m][2],
        'groups': [dict(id=g[0], box=g[2], op=g[3], glyph=g[4], teeline=g[5], reading=g[6], confidence=g[7], note=g[8]) for g in rows]}
    lines.append(f'Message {m}   (OP: {MSG_TEXT[m][0]})')
    for g in rows:
        lines.append(f'  {g[0]:4s} {g[4]:10s} OP {g[3]:8s} Teeline {g[5]:26s} -> {g[6]:24s} [{g[7]}]')
    lines.append(f'  reading: {MSG_TEXT[m][1]}')
    lines.append(f'  {MSG_TEXT[m][2]}')
    lines.append('')
json.dump(trans, open(os.path.join(HERE, 'transcription.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(os.path.join(HERE, 'transcription.txt'), 'w', encoding='utf-8').write('\n'.join(lines))

# ------------------------------------------------------------------ HTML
e = html.escape


def gimg(gid, h=70):
    return f'<img class="crop" src="img/groups/{gid}.jpg" alt="{gid}" style="height:{h}px">'


def letter_imgs(names, h=46):
    return ''.join(f'<img class="tl" src="img/teeline/{n}.svg" alt="Teeline {n}" style="height:{h}px">' for n in names)


conf_word = {'high': 'confident', 'medium': 'likely', 'low': 'guess'}

ev_rows = ''.join(
    f'<tr><td><b>{e(n)}</b></td><td><img class="crop" src="img/evidence/ev{i:02d}.jpg" alt="writer’s {e(n)}" style="height:64px"></td>'
    f'<td class="tlc">{letter_imgs(names, 58)}</td><td>{e(desc)}</td><td class="small">{e(where)}</td></tr>'
    for i, (n, box, names, desc, where) in enumerate(EVID))

e_rows = ''.join(
    f'<tr><td>{gimg(g[0], 78)}</td><td class="mono">{e(g[4])}</td><td class="mono">{e(g[3])}</td><td>{e(g[5])}</td>'
    f'<td><b>{e(g[6])}</b></td><td class="small">{e(g[8])}</td></tr>' for g in G if g[1] == 'E')

other_blocks = ''
for m in 'ABCD':
    rows = ''.join(
        f'<tr class="c-{g[7]}"><td>{gimg(g[0], 60)}</td><td class="mono">{e(g[4])}</td><td class="mono">{e(g[3])}</td>'
        f'<td>{e(g[5])}</td><td><b>{e(g[6])}</b></td><td><span class="pill p-{g[7]}">{conf_word[g[7]]}</span></td>'
        f'<td class="small">{e(g[8])}</td></tr>' for g in G if g[1] == m)
    other_blocks += (f'<h3 id="msg-{m}">Message {m}</h3><p>OP’s transcription: <span class="mono">{e(MSG_TEXT[m][0])}</span>. '
                     f'Reading: <b>{e(MSG_TEXT[m][1])}</b>. {e(MSG_TEXT[m][2][0].upper() + MSG_TEXT[m][2][1:])}.</p>'
                     f'<table class="grid"><tr><th>sign</th><th>shape</th><th>OP</th><th>Teeline letters</th><th>reading</th>'
                     f'<th></th><th>note</th></tr>{rows}</table>')

full_rows = ''
for m in ORDER:
    for g in G:
        if g[1] == m:
            full_rows += (f'<tr><td>{m}</td><td>{g[0]}</td><td class="mono">{e(g[4])}</td><td class="mono">{e(g[3])}</td>'
                          f'<td>{e(g[5])}</td><td>{e(g[6])}</td><td>{conf_word[g[7]]}</td></tr>')

viz_data = json.dumps([dict(id=g[0], m=g[1], box=g[2], op=g[3], glyph=g[4], tl=g[5], rd=g[6], c=g[7], note=g[8]) for g in G],
                      ensure_ascii=False)
msg_data = json.dumps({m: MSG_TEXT[m] for m in ORDER}, ensure_ascii=False)
LETTER_FILES = json.dumps({'a': 'A', 'b': 'B', 'c': 'C', 'd': 'D', 'e': 'E', 'f': 'F_up', 'g': 'G', 'h': 'H', 'i': 'I_2',
                           'j': 'J', 'k': 'K', 'l': 'L_2', 'm': 'M', 'n': 'N', 'o': 'O', 'p': 'P', 'q': 'Q', 'r': 'R',
                           's': 'S', 't': 'T', 'u': 'U', 'v': 'V', 'w': 'W', 'x': 'X', 'y': 'Y', 'z': 'Z', 'th': 'TH'})
chart = ''.join(f'<figure class="lt"><img src="img/teeline/{f}.svg" alt="{l}"><figcaption>{l}</figcaption></figure>'
                for l, f in [('A', 'A'), ('A ind.', 'A_indicator'), ('B', 'B'), ('C', 'C'), ('D', 'D'), ('E', 'E'),
                             ('F', 'F_up'), ('G', 'G'), ('H', 'H'), ('I', 'I_2'), ('J', 'J'), ('K', 'K'), ('L', 'L_2'),
                             ('M', 'M'), ('N', 'N'), ('O', 'O'), ('P', 'P'), ('Q', 'Q'), ('R', 'R'), ('S', 'S'), ('T', 'T'),
                             ('U', 'U'), ('V', 'V'), ('W', 'W'), ('X', 'X'), ('Y', 'Y'), ('Z', 'Z'), ('TH', 'TH')])

PAGE = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>School whiteboard “secret alphabet” = Teeline shorthand (r/codes 1jmx4m3)</title>
<style>
:root{--ink:#222;--mut:#666;--line:#ddd;--acc:#5a3fa0;--hi:#2e7d32;--md:#b26a00;--lo:#9e9e9e;--lobox:#263238}
body{font:16px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:var(--ink);max-width:1080px;margin:0 auto;padding:18px}
h1{font-size:1.6em;margin:.2em 0}h2{margin-top:1.8em;border-bottom:2px solid var(--line);padding-bottom:.2em}
a{color:var(--acc)}.small{font-size:.86em;color:#444}.mono{font-family:ui-monospace,Menlo,Consolas,monospace;white-space:nowrap}
td.tlc{white-space:nowrap}
.verdict{background:#f4f1fb;border-left:5px solid var(--acc);padding:10px 16px;margin:12px 0}
.toc{background:#fafafa;border:1px solid var(--line);padding:8px 18px;columns:2}
.toc li{break-inside:avoid}
table.grid{border-collapse:collapse;width:100%;margin:8px 0}
table.grid td,table.grid th{border:1px solid var(--line);padding:4px 6px;vertical-align:middle;text-align:left}
table.grid th{background:#f3f3f3}
img.crop{border:1px solid #ccc;background:#fff;image-rendering:auto}
img.tl{vertical-align:middle;margin-right:2px}
.pill{display:inline-block;padding:0 7px;border-radius:9px;font-size:.8em;color:#fff}
.p-high{background:var(--hi)}.p-medium{background:var(--md)}.p-low{background:var(--lo)}
.reading{font-size:1.5em;font-weight:600;letter-spacing:.02em}
#viz{position:relative;display:inline-block;user-select:none}
#viz img{display:block}
.bx{position:absolute;border:2px solid;cursor:pointer;box-sizing:border-box;border-radius:3px}
.bx.high{border-color:var(--hi)}.bx.medium{border-color:var(--md)}.bx.low{border-color:var(--lobox);border-style:dashed}
.bx.sel{background:rgba(90,63,160,.18);border-color:var(--acc)}
.bx span{position:absolute;left:0;top:100%;white-space:nowrap;font-size:11px;background:rgba(255,255,255,.9);
 padding:0 3px;border:1px solid #bbb;border-radius:3px;color:#000;display:none}
#viz.labels .bx span{display:block}
.vizwrap{display:flex;gap:16px;flex-wrap:wrap;align-items:flex-start}
#panel{flex:1;min-width:280px;border:1px solid var(--line);padding:10px;border-radius:6px;background:#fcfcfc}
#panel img{max-width:100%;max-height:180px}
.lt{display:inline-block;margin:2px;text-align:center;width:66px}.lt img{width:62px;border:1px solid #eee}
.lt figcaption{font-size:.8em}
textarea,input[type=text]{font:16px ui-monospace,Menlo,monospace;width:100%;box-sizing:border-box;padding:6px}
.encword{display:inline-block;border:1px solid var(--line);border-radius:5px;margin:4px;padding:4px 6px;text-align:center;vertical-align:top}
.encword .sk{font-family:ui-monospace,Menlo,monospace;font-size:.9em;color:var(--mut)}
.encword img{height:44px;margin:0 -6px}
.pal button{margin:2px;padding:0;border:1px solid #ccc;background:#fff;border-radius:4px;cursor:pointer;width:46px}
.pal button img{width:40px;display:block;margin:0 auto}.pal button span{font-size:11px}
#decout span{display:inline-block;margin:2px 6px 2px 0}
figure.page{margin:0}figure.page figcaption{font-size:.85em;color:var(--mut)}
</style></head><body>
<h1>School whiteboard “secret alphabet” = Teeline shorthand</h1>
<p class="small">r/codes post <a href="__POST__">“Short corpus of a secret alphabet, can't decipher”</a> by
u/Sector_D101, 29 March 2025 (flair: Unsolved). Report written 30 December 2026.</p>

<div class="verdict">
<p><b>Claim 1, by u/OrganizationOne6004: “That looks like teeline shorthand.” Confirmed.</b> Every letter shape the writer
uses is a Teeline letter. These include signs that look like digits: “6” is B, a bare “7” is the Teeline outline for
TH, and the “L” is Teeline E. The writer also follows Teeline’s spelling rules: most vowels are dropped, a vowel is kept at
the end of a word, and T and D are told apart by height (bar above the line = T, dash on the line = D).</p>
<p><b>Claim 2, by OP: “The last message reads ‘bro wtf, ??? caught me today :(’”. Confirmed, with two corrections.</b>
Letter by letter it is <span class="mono">b‑r‑o · t‑f · A · c‑g‑h‑t / m‑e · t‑d‑y · :(</span>, which reads
<span class="reading">“bro tf, A caught me today :(”</span></p>
<ul><li>No W is written. The second word is T‑F, the slang “tf” (“the f…”). OP’s “wtf” has the same meaning.</li>
<li>OP’s “???” is a single Teeline A (∧). It is most likely the initial of whoever caught the writer.</li></ul>
<p>The other four messages are only <b>partly read</b>. A few words are likely: <i>this</i> (×3), <i>has/his</i> (×2),
<i>yet</i> (×2), <i>yes</i>, <i>day</i>, <i>at</i>, and a ‘b‑a‑r‑d’ that may be <i>board</i> or <i>bored</i>. Some signs
fit no Teeline letter well, and with them the sentences can only be guessed (see <a href="#others">section 6</a>).</p>
</div>

<ol class="toc">
<li><a href="#post">The post and the people</a></li>
<li><a href="#page">What is on the page</a></li>
<li><a href="#teeline">Why it is Teeline</a></li>
<li><a href="#last">The last message, word by word</a></li>
<li><a href="#why">Why the substitution solver failed</a></li>
<li><a href="#others">The other four messages (partly read)</a></li>
<li><a href="#viz-sec">Interactive visualizer</a></li>
<li><a href="#codec">Teeline encoder / skeleton decoder</a></li>
<li><a href="#trans">Full transcription</a></li>
<li><a href="#gen">Cipher-generator comparison</a></li>
<li><a href="#sources">Sources and credits</a></li>
</ol>

<h2 id="post">1. The post and the people</h2>
<ul>
<li><b>u/Sector_D101</b> (OP) found “a series of 5 messages on a whiteboard at my school” in an unknown script. They copied the
messages in purple marker and wrote a letter transcription (<span class="mono">a bc dc ef / gehi jf? …</span>). A monoalphabetic
solver on dcode.fr returned nothing readable. OP also noted “a surprising amount of bigrams”, which they boxed in pencil.</li>
<li><b>u/OrganizationOne6004</b>: “That looks like teeline shorthand … used all the time by journalists”, and then:
“Yeah this is 100% teeline shorthand … Each thing is not a letter … there are actual words here.”</li>
<li><b>u/Din246</b> suggested sitelen pona, the script of the conlang Toki Pona. OP replied “It really doesn't.” That idea is
rejected: Teeline accounts for the shapes.</li>
<li>OP then found <a href="https://teeline.online">teeline.online</a> and, two days later, reported: “Making progress decrypting
it in paint.net. The last message reads ‘bro wtf, ??? caught me today :(’”. There were no later posts. A moderator removed one
comment and another user deleted one; their text was not archived.</li>
</ul>
<p class="small">The thread was read from the saved page and from the PullPush archive (<span class="mono">api.pullpush.io</span>),
which has all of the comments listed above.</p>

<h2 id="page">2. What is on the page</h2>
<div class="vizwrap"><figure class="page"><img src="whiteboard_copy.jpg" width="420" alt="OP's notebook page">
<figcaption>OP’s notebook page as posted (602×866).</figcaption></figure>
<div style="flex:1;min-width:260px">
<p>Only the <b>purple marker</b> is copied from the whiteboard: messages A–D in the left column and E at the top right. The
purple lines between the messages may be copied too.</p>
<p>Everything else is OP’s own work: the grey pencil boxes around “10”, “70” and “u‾”, the A–D labels, the tally column, the
“Frequency” grid (“29 symbols”), the “Bigrams” note and the letter transcription at the bottom. Sampling the ink shows the
boxes are neutral grey pencil, unlike the purple text. The curved arrow is in a bluer pen than the messages, so it is probably
OP’s too.</p>
<p>OP numbered the messages in reading order, so E, in the second column, is the “last message”.</p>
</div></div>

<h2 id="teeline">3. Why it is Teeline</h2>
<p>Teeline (James Hill, 1968) is a spelling-based shorthand used by British journalists. Each letter is a cut-down longhand
form. Words are written with most vowels left out, silent and double letters dropped, and the letters joined into one
outline. The table matches the writer’s signs with the standard letters, drawn here from the CC0 Wikimedia Commons Teeline SVGs.</p>
<table class="grid"><tr><th>letter</th><th>writer’s sign</th><th>Teeline</th><th>shape</th><th>where / source</th></tr>
__EVROWS__</table>
<p>The digit-like signs give it away. teeline.online’s Numbers page says that in Teeline, single digits 1, 6 and 7 are circled
“to differentiate them from the outlines for ‘e’, ‘b’, and ‘th’”. The writer’s uncircled 6s and 7s are therefore letters, not
numbers. Height is a second check: “a short dash on the line means ‘d’ while one floating above means ‘t’”. OP’s copy keeps the two
apart, and OP even gave them different letters (f for the high bar, i for the low dash).</p>
<details><summary>Full Teeline alphabet (Wikimedia Commons, CC0)</summary><div>__CHART__</div>
<p class="small">TH is drawn here in the same style. In Teeline it is T joined to a downstroke, a bare 7.</p></details>

<h2 id="last">4. The last message, word by word</h2>
<p class="reading">bro tf, A caught me today :(</p>
<table class="grid"><tr><th>sign</th><th>shape</th><th>OP</th><th>Teeline letters</th><th>reading</th><th>why</th></tr>
__EROWS__</table>
<p>Every word is a valid Teeline skeleton. “caught” is the only common English word with the skeleton c‑g‑h‑t, and “today” is
the most common with t‑d‑y; both were checked against a 60,000-word frequency list. “bro” keeps its final o, as Teeline’s rule
for final vowels says, and so does “me”.</p>

<h2 id="why">5. Why the substitution solver failed</h2>
<ul>
<li><b>It is not one sign per letter.</b> Some signs are two letters: 7 = TH, ρ = R+O, Γ = H+T, ‑u = D+Y, and the arch-with-foot = M+E.
One letter can also have two forms: A is both ∧ and \. OP’s 29 “symbols” mix single letters, joined pairs and smileys.</li>
<li><b>The vowels are mostly missing</b>, so letter frequencies look nothing like English (c‑g‑h‑t, t‑d‑y, t‑h‑s).</li>
<li><b>About 60 signs</b> is far too short for a monoalphabetic solver even if it were a cipher.</li>
<li>OP’s “bigrams” are real repeats, but they are words: <i>7 0</i> = t‑h‑s (“this”) three times, <i>1 0</i> = h‑s twice, and
<i>u ‾</i> = y‑t (“yet”) twice.</li>
</ul>

<h2 id="others">6. The other four messages (partly read)</h2>
<p>Readings are coloured by how sure they are: <span class="pill p-high">confident</span> <span class="pill p-medium">likely</span>
<span class="pill p-low">guess</span>.</p>
<ul>
<li>The best-fitting words recur: <i>this</i>, <i>has/his</i>, <i>yet</i>, <i>at</i>, <i>day</i> and <i>yes</i>.</li>
<li>A handful of signs (Ꝺ, ʃ, <i>&lt;ʔ</i>, ⌊a, the T in D) fit no single Teeline letter well. Without them the messages can’t be
turned into sentences with confidence.</li>
<li>Teeline writes numbers as plain digits, and only single digits get circles. So “10”, “70” and “76” could also be real
numbers, for example marks.</li>
</ul>
__OTHERS__

<h2 id="viz-sec">7. Interactive visualizer</h2>
<p>Click a box to see the sign up close, with OP’s letter, the Teeline letters and the reading. Solid green = confident,
orange = likely, dashed dark grey = guess.
<label><input type="checkbox" id="lab"> show readings on the page</label></p>
<div class="vizwrap"><div id="viz"><img src="whiteboard_copy.jpg" id="vizimg" width="602" height="866" alt="page"></div>
<div id="panel"><p>Click a box.</p></div></div>

<h2 id="codec">8. Teeline encoder / skeleton decoder</h2>
<p><b>Encoder.</b> Type English. Each word is reduced the Teeline way and shown as a row of Teeline letters. A word keeps its
first letter and its final vowel; the vowels in between, double letters and a silent final e are dropped, and “th” becomes
the 7 sign. Real Teeline joins the letters into a single outline; here they are shown side by side, each on its own guide line.</p>
<label><input type="checkbox" id="spec" checked> use special outlines (the, to, be, you, your, are, and, me, we, he, do, have, from, go, what, this, that)</label>
<label><input type="checkbox" id="silent"> also drop silent gh / kn / wr (the writer kept gh in “cght”)</label>
<textarea id="enc" rows="2">bro tf a caught me today</textarea>
<div id="encout"></div>
<p><b>Decoder.</b> Type a letter skeleton (“cght”, “tdy”, “7s” or “ths”, where 7 = th), or build one with the letter buttons. It
lists the common English words that reduce to it, using 12,000 words from wordfreq, most frequent first.</p>
<input type="text" id="dec" value="ths">
<div class="pal" id="pal"></div>
<div id="decout"></div>

<h2 id="trans">9. Full transcription</h2>
<p>Downloads: <a href="transcription.txt">transcription.txt</a> · <a href="transcription.json">transcription.json</a>
(boxes are in pixels of whiteboard_copy.jpg). “+” means joined in one stroke and “·” means a separate sign.</p>
<table class="grid"><tr><th>msg</th><th>id</th><th>shape</th><th>OP</th><th>Teeline letters</th><th>reading</th><th>confidence</th></tr>
__FULL__</table>

<h2 id="gen">10. Cipher-generator comparison</h2>
<p>Shorthand is already a type in this collection’s survey (<span class="mono">collection-cipher-types</span>, slug
<span class="mono">shorthand</span>). The kryptos <span class="mono">cipher-generator</span> leaves it out on purpose; its README lists
“shorthand” under “Not added”. Teeline is a writing system, not a keyed cipher, and dropping vowels loses letters, so no
decryption could give the plaintext back. This post has been tagged <span class="mono">shorthand</span> in the survey, and no
generator type was added.</p>

<h2 id="sources">11. Sources and credits</h2>
<ul>
<li>Reddit post and comments: <a href="__POST__">r/codes 1jmx4m3</a>, by u/Sector_D101, u/OrganizationOne6004 and u/Din246.
Comments were read via the PullPush archive (api.pullpush.io).</li>
<li><a href="https://teeline.online/learn/the-alphabet">teeline.online: The alphabet</a>,
<a href="https://teeline.online/learn/numbers">Numbers</a> (1, 6 and 7 against E, B and TH) and
<a href="https://teeline.online/learn/letter-positioning-and-hierarchy">Letter positioning</a> (T above the line, D on it).
All by Fred O’Brien (Gonzo Engineering).</li>
<li><a href="https://en.wikipedia.org/wiki/Teeline_shorthand">Wikipedia: Teeline shorthand</a>. The letter images are the
<a href="https://commons.wikimedia.org/wiki/File:Teeline_letter_A.svg">“Teeline letter …” SVGs</a> by Wikimedia Commons user
Isochrone (CC0).</li>
<li>James Hill, <i>Teeline: a method of fast writing</i>, Heinemann, 1968 (the system’s origin).</li>
<li>Word list for the decoder: <a href="https://github.com/rspeer/wordfreq">wordfreq</a> by Robyn Speer (data CC BY‑SA 4.0),
top 12,000 words (<a href="data/words.txt">data/words.txt</a>, made by <a href="work/make_wordlist.py">work/make_wordlist.py</a>).</li>
</ul>
<p class="small">Built by <a href="build_report.py">build_report.py</a>.</p>

<script>
const G = __VIZ__;
const MSG = __MSG__;
const LF = __LF__;
const CW = {high:'confident', medium:'likely', low:'guess'};
// ---------------- visualizer
const viz = document.getElementById('viz'), panel = document.getElementById('panel');
const W0 = 602, H0 = 866;
G.forEach(g => {
  const [x0,y0,x1,y1] = g.box, d = document.createElement('div');
  d.className = 'bx ' + g.c; d.dataset.id = g.id;
  Object.assign(d.style, {left:(x0/W0*100)+'%', top:(y0/H0*100)+'%', width:((x1-x0)/W0*100)+'%', height:((y1-y0)/H0*100)+'%'});
  const s = document.createElement('span'); s.textContent = g.rd; d.appendChild(s);
  d.onclick = () => show(g, d); viz.appendChild(d);
});
function esc(s){return String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
function show(g, d){
  document.querySelectorAll('.bx.sel').forEach(b => b.classList.remove('sel')); d.classList.add('sel');
  const m = MSG[g.m];
  panel.innerHTML = `<h3 style="margin-top:0">${g.id}: message ${g.m}</h3><img src="img/groups/${g.id}.jpg" alt="">`+
   `<p>Shape <b class="mono">${esc(g.glyph)}</b> · OP’s letters <b class="mono">${esc(g.op)}</b><br>Teeline: <b>${esc(g.tl)}</b><br>`+
   `Reading: <b>${esc(g.rd)}</b> <span class="pill p-${g.c}">${CW[g.c]}</span></p><p class="small">${esc(g.note)}</p>`+
   `<p class="small">Message ${g.m}: ${esc(m[1])}<br>${esc(m[2])}</p>`;
}
document.getElementById('lab').onchange = e => viz.classList.toggle('labels', e.target.checked);
// ---------------- Teeline skeletons
const VOW = 'aeiou';
const SPECIAL = {the:['th'], to:['t'], too:['t'], be:['b'], been:['b'], you:['u'], your:['y'], youre:['y'], are:['r'],
  and:['n'], me:['m'], my:['m'], we:['w'], he:['h'], do:['d'], day:['d'], very:['v'], have:['v'], from:['f'], go:['g'],
  what:['w','t'], this:['th','s'], that:['th','t']};
function tokens(s){const t=[]; for(let i=0;i<s.length;i++){ if(s[i]==='t'&&s[i+1]==='h'){t.push('th');i++;} else t.push(s[i]); } return t;}
function skel(w, silent){
  let x = w.toLowerCase().replace(/[^a-z]/g,''); if(!x) return '';
  x = x.replace(/ph/g,'f');
  if(silent){ x = x.replace(/^kn/,'n').replace(/^wr/,'r').replace(/(.)gh/g,'$1'); }
  if(x.length>3 && x.endsWith('e') && !VOW.includes(x[x.length-2])) x = x.slice(0,-1);
  x = x.replace(/(.)\1+/g,'$1');
  if(x.length<2) return x;
  const first=x[0], last=x[x.length-1], mid=x.slice(1,-1).split('').filter(c=>!VOW.includes(c)).join('');
  return first + mid + last;
}
function skelVariants(w){
  const out = new Set();
  for(const silent of [false,true]){ const s = skel(w, silent); out.add(s);
    if(s.length>1 && VOW.includes(s[s.length-1])) out.add(s.slice(0,-1)); }
  return out;
}
// ---------------- encoder
function letterImg(tok, pos, n){
  let f = LF[tok] || null; if(!f) return '';
  if(tok==='a' && pos>0) f='A_indicator';
  return `<img src="img/teeline/${f}.svg" alt="${tok}" title="${tok}">`;
}
function encode(){
  const spec = document.getElementById('spec').checked, silent = document.getElementById('silent').checked;
  const words = document.getElementById('enc').value.split(/\s+/).filter(Boolean);
  document.getElementById('encout').innerHTML = words.map(w => {
    const lw = w.toLowerCase().replace(/[^a-z]/g,'');
    let tk, note='';
    if(spec && SPECIAL[lw]){ tk = SPECIAL[lw]; note=' (special)'; } else tk = tokens(skel(lw, silent));
    return `<div class="encword"><div>${tk.map((t,i)=>letterImg(t,i,tk.length)).join('')}</div>`+
           `<div class="sk">${esc(w)} → ${tk.join('-')}${note}</div></div>`;
  }).join('');
}
['enc','spec','silent'].forEach(id => document.getElementById(id).addEventListener('input', encode));
encode();
// ---------------- decoder
let WORDS = [], IDX = null;
fetch('data/words.txt').then(r => r.text()).then(t => { WORDS = t.split('\n').filter(Boolean); IDX = new Map();
  WORDS.forEach((w,i) => skelVariants(w).forEach(s => { if(!IDX.has(s)) IDX.set(s, []); IDX.get(s).push(i); })); decode(); })
  .catch(() => { document.getElementById('decout').textContent = 'Word list could not be loaded (open the page over http, not file://).'; });
function decode(){
  const q = document.getElementById('dec').value.toLowerCase().replace(/7/g,'th').replace(/[^a-z]/g,'');
  const out = document.getElementById('decout');
  if(!IDX){ out.textContent = 'loading word list…'; return; }
  const hits = (IDX.get(q) || []).slice().sort((a,b)=>a-b).slice(0,40).map(i => WORDS[i]);
  const sp = Object.entries(SPECIAL).filter(([w,t]) => t.join('')===q).map(([w]) => w);
  out.innerHTML = (sp.length ? `<p>Teeline special outline for: <b>${sp.join(', ')}</b></p>` : '') +
    (hits.length ? '<p>' + hits.map(w=>`<span>${w}</span>`).join('') + '</p>' : '<p>No common word has this skeleton.</p>');
}
document.getElementById('dec').addEventListener('input', decode);
const pal = document.getElementById('pal');
Object.entries(LF).forEach(([k,f]) => { const b = document.createElement('button');
  b.innerHTML = `<img src="img/teeline/${f}.svg" alt="${k}"><span>${k}</span>`;
  b.onclick = () => { const d = document.getElementById('dec'); d.value += k; decode(); }; pal.appendChild(b); });
const clr = document.createElement('button'); clr.innerHTML = '<span>clear</span>'; clr.style.height='54px';
clr.onclick = () => { document.getElementById('dec').value=''; decode(); }; pal.appendChild(clr);
</script>
</body></html>
'''
page = (PAGE.replace('__POST__', POST).replace('__EVROWS__', ev_rows).replace('__EROWS__', e_rows)
        .replace('__OTHERS__', other_blocks).replace('__FULL__', full_rows).replace('__CHART__', chart)
        .replace('__VIZ__', viz_data).replace('__MSG__', msg_data).replace('__LF__', LETTER_FILES))
open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8').write(page)
print('wrote index.html,', len(G), 'groups,', len(EVID), 'evidence rows')
