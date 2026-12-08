"""Write ../index.html from work/transcription.json (python3 build_report.py)."""
import json, os, html, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
tr = json.load(open(os.path.join(HERE, 'transcription.json')))

PN = ("pater noster qui es in caelis sanctificetur nomen tuum adveniat regnum tuum fiat voluntas tua "
      "sicut in caelo et in terra panem nostrum quotidianum da nobis hodie et dimitte nobis debita nostra "
      "sicut et nos dimittimus debitoribus nostris et ne nos inducas in tentationem sed libera nos a malo amen").split()

TILE = {'*': 'star', '~': 'lig', 'U': 'box-u', 'E': 'box-e', 'I': 'box-i', 'Q': 'box-q', 'R': 'box-r', 'A': 'box-a'}
def tile(t): return 'img/glyphs/%s.png' % TILE.get(t, t)
e = html.escape

# ---------- words, with line-end hyphens joined ----------
rows = collections.defaultdict(list)
for o in tr: rows[o['row']].append(o)
words, cur = [], []
for k in sorted(rows):
    for o in rows[k]:
        if o['type'] in ('*', '.'):
            if cur: words.append(cur); cur = []
        elif o['type'] == '-':
            continue
        else:
            cur.append(o)
    if rows[k][-1]['type'] != '-' and cur:
        words.append(cur); cur = []
if cur: words.append(cur)
assert len(words) == 50
for w, p in zip(words, PN):
    assert ''.join(o['letter'] for o in w) == p[::-1], (p, [o['letter'] for o in w])
    for o in w: o['word'] = p
n_letters = sum(len(w) for w in words)
n_stars = sum(1 for o in tr if o['type'] == '*')

# ---------- overlay svg on the rectified block ----------
def overlay():
    out = ['<svg class="ov m-letters" viewBox="30 30 2500 1000" xmlns="http://www.w3.org/2000/svg" role="img" '
           'aria-label="The cipher block, straightened, with every sign boxed and labelled">',
           '<image href="img/rectified.jpg" x="0" y="0" width="2560" height="1060"/>', '<g class="lay-letters">']
    for o in tr:
        x, y, t = o['x'], o['y'], o['type']
        if t == '*':
            out.append(f'<g class="gl sp"><title>line {o["row"]}, sign {o["idx"]}: star = word space</title>'
                       f'<rect x="{x-30}" y="{y-28}" width="60" height="56" rx="8"/></g>')
            continue
        if t in '-.':
            continue
        cls = 'gl lig' if t in TILE else 'gl'
        lab = o['letter']
        tip = f'line {o["row"]}, sign {o["idx"]}: “{lab}” in {o["word"].upper()}'
        if t == '~': tip += ' (ligature sign, letter from context)'
        elif t in TILE: tip += ' (box sign of a two-sign ligature)'
        out.append(f'<g class="{cls}"><title>{e(tip)}</title><rect x="{x-31}" y="{y-28}" width="62" height="56" rx="6"/>'
                   f'<text x="{x}" y="{y}">{lab}</text></g>')
    out.append('</g></svg>')
    return '\n'.join(out)

# ---------- line by line ----------
def line_svgs():
    parts = []
    for k in sorted(rows):
        items = rows[k]
        last = max(o['x'] for o in items)
        IW = last + 70 - 40                      # width of line image (starts at x=40)
        cut = 1240                               # same split point and scale on every line
        halves = [(0, min(IW, cut + 40))] + ([(cut - 40, IW)] if IW > cut + 40 else [])
        svgs = []
        for a, b in halves:
            s = [f'<svg class="ln" style="width:{100*(b-a)/1320:.1f}%" viewBox="{a} 0 {b-a} 150" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Line {k}">',
                 f'<image href="img/rows/line{k:02d}.jpg" x="0" y="0" width="{IW}" height="88"/>']
            for o in items:
                x = o['x'] - 40
                if not (a - 10 <= x <= b + 10): continue
                t = o['type']
                if t == '*': lab, c = '·', 'sp'
                elif t in '-.': lab, c = t, 'pu'
                else: lab, c = o['letter'], ('lig' if t in TILE else '')
                s.append(f'<text class="{c}" x="{x}" y="128">{e(lab)}</text>')
            s.append('</svg>')
            svgs.append(''.join(s))
        lw = []
        for w in words:
            if any(o['row'] == k for o in w) and (not lw or lw[-1] is not w): lw.append(w)
        written = ' '.join(''.join(o['letter'] for o in w if o['row'] == k) for w in lw)
        latin = ' '.join(w[0]['word'] for w in lw)
        parts.append(f'<div class="line"><div class="lno">{k}</div><div class="lbody">{"".join(svgs)}'
                     f'<div class="rd"><span class="mono">{e(written)}</span> &nbsp;→&nbsp; <b>{e(latin)}</b></div></div></div>')
    return '\n'.join(parts)

# ---------- alphabet ----------
cnt = collections.Counter(o['type'] for o in tr if o['type'] not in '*-.')
single = sorted(t for t in cnt if t not in TILE)
alpha_rows = []
NOTES = {'n': 'also written with the ligature sign before a box (see below)',
         'm': 'also written with the ligature sign before a box',
         'u': 'also inside the ligatures for <i>um</i>, <i>un</i>, <i>qu</i>',
         'e': 'also as the ⊠ box in <i>em</i>/<i>en</i>',
         'a': 'also as the @ box in <i>an</i>',
         'i': 'also as the ⌂ box in <i>in</i>',
         'r': 'also as the # box in <i>rr</i>',
         'f': 'like <i>n</i> with a dot at the lower left',
         'g': 'seen once (rEGnum)', 'h': 'seen once (Hodie)', 'v': 'seen twice (adVeniat, Voluntas)',
         'p': 'seen twice (Pater, Panem)'}
for t in single:
    alpha_rows.append(f'<tr><td class="kl">{t}</td><td><img class="kg" src="{tile(t)}" alt="sign for {t}"></td>'
                      f'<td class="num">{cnt[t]}</td><td class="small">{NOTES.get(t, "")}</td></tr>')
LIG = [  # (latin pair, box sign, where, count)
    ('um', 'U', 'tuum ×2, regnum, nostrum, quotidianum', 5),
    ('en / em', 'E', 'nomen, tentationem, amen (en); panem, tentationem (em)', 5),
    ('qu', 'Q', 'qui, quotidianum', 2),
    ('un / in', 'I', 'voluntas (un); inducas (in)', 2),
    ('an', 'A', 'sanctificetur', 1),
    ('rr', 'R', 'terra', 1),
]
lig_rows = []
for pair, box, where, n in LIG:
    lig_rows.append(f'<tr><td class="kl" style="font-size:16px">{pair}</td><td><div class="pairimg">'
                    f'<img class="kg" src="{tile("~")}" alt="ligature sign"><img class="kg" src="{tile(box)}" alt="box sign"></div></td>'
                    f'<td class="num">{n}</td><td class="small">{where}</td></tr>')

# ---------- transcription in sign codes ----------
code_lines = []
for k in sorted(rows):
    code_lines.append(' '.join(o['type'] for o in rows[k]))
codes_txt = '\n'.join(code_lines)
def written_line(k):
    s = ''
    for o in rows[k]:
        s += ' ' if o['type'] == '*' else (o['type'] if o['type'] in '-.' else o['letter'])
    return s.strip()
written_txt = '\n'.join(written_line(k) for k in sorted(rows))

latin_written = ' '.join(p[::-1] for p in PN)

CSS = open(os.path.join(HERE, 'report.css')).read()
JS = open(os.path.join(HERE, 'report.js')).read()

page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>HardNote (“O Enigma Mais Difícil Do YouTube”): solved</title>
<style>
{CSS}
</style>
</head>
<body>
<header>
<h1>HardNote: “O Enigma Mais Difícil Do YouTube”
<span class="sub">A notebook page of home-made signs, shown in a 10-second video by YouTube user
<a href="https://www.youtube.com/channel/UCOTq_4XlvrodRPzc4elcLzg">Chin Lhama</a> (“13 Years”, Brazil),
posted 19 March 2021 as <a href="https://www.youtube.com/watch?v=G23K1tTM36g">“👉Vídeo Novo❗ HardNote – O Enigma Mais Difícil Do YouTube!”</a>
(“the hardest riddle on YouTube”). He linked it in a comment on my video <i>Let’s Crack Zodiac – Episode 7 (mini) – Training Day</i>.</span></h1>
<div class="status">Solved. The page is the Lord’s Prayer in Latin (the <i>Pater Noster</i>), with every word spelled backwards,
in a home-made alphabet: one sign per letter, plus a few two-sign ligatures.</div>
</header>
<main>

<section>
<h2>What it says</h2>
<div class="plain">
<p><span class="pg">As written (heading, then the text; each word backwards)</span>
<span class="mono small">RETAP RETSON</span><br>
<span class="mono small">{e(latin_written.upper())}</span></p>
<p><span class="pg">Each word turned round</span>
<b>Pater noster</b><br>
Pater noster, qui es in caelis, sanctificetur nomen tuum. Adveniat regnum tuum. Fiat voluntas tua, sicut in caelo et in terra.
Panem nostrum quotidianum da nobis hodie, et dimitte nobis debita nostra, sicut et nos dimittimus debitoribus nostris.
Et ne nos inducas in tentationem, sed libera nos a malo. Amen.<br>
<span class="muted">— CHIN LHAMA – BR</span></p>
<p><span class="pg">English (traditional wording)</span>
Our Father, who art in heaven, hallowed be thy name. Thy kingdom come. Thy will be done, on earth as it is in heaven.
Give us this day our daily bread, and forgive us our debts, as we forgive our debtors.
And lead us not into temptation, but deliver us from evil. Amen.</p>
</div>
<p class="muted small">The heading RETAP RETSON is the prayer’s usual title, and the prayer’s own first two words (the same PATER NOSTER) are written in red at the start of the text. Punctuation is mine; the page has only word-dividing stars,
line-end dashes where a word runs on to the next line, and a full stop at the end.
All {len(words)} words and {n_letters} letters match the standard Latin prayer letter for letter, with {n_stars} stars between words
(no star before the four line-end dashes).</p>
<p class="small">Two hints posted under the video point the same way. The author pinned the comment “Tempo Haver, Não.
#StandardGalacticAlphabet #SatorSquare #Agostuv987Series”; the Sator square
(SATOR AREPO TENET OPERA ROTAS) is famous as an anagram of PATERNOSTER plus A and O.
A friend replied, also in backwards words, that the hint was “name of the person = J.P.2” (Pope John Paul II)
and that the answer is a phrase “in the same way as ‘ameno dori me interimo adapare’”, and another reply reads simply “RETAP… …NEMA”.</p>
</section>

<section>
<h2>The page, sign by sign</h2>
<p class="small">The video is only 360p and the camera drifts, so I aligned and averaged all 318 frames at 4× and then straightened the block.
Green boxes give each sign’s letter <i>as written</i> (so each word reads backwards, right to left gives the Latin); blue boxes are the two-sign ligatures; grey boxes are the word-dividing stars.
Hover a box to see the sign underneath and which word it belongs to.</p>
<div class="modes"><label><input type="radio" name="ovm" value="letters" checked> letters on the signs</label>
<label><input type="radio" name="ovm" value="photo"> photo only</label></div>
<div class="figwrap">{overlay()}</div>
<details><summary class="small">The whole video frame (aligned stack of 318 frames, not straightened)</summary>
<img class="wide" src="img/frame-stacked.jpg" alt="Spiral notebook page with 13 lines of small hand-drawn signs and stars, a heading, and the name CHIN LHAMA - BR written below with signs under it">
</details>
</section>

<section>
<h2>The alphabet</h2>
<p class="small">Nineteen signs stand for single letters. The prayer has no j, k, w, x, y or z, so those signs (if the author made them) never appear.
Counts are over the {n_letters} letters of the text.</p>
<div class="twocol">
<table><tr><th>letter</th><th>sign</th><th>count</th><th>notes</th></tr>
{''.join(alpha_rows)}
</table>
<div>
<h3>Two-sign ligatures</h3>
<p class="small">A sign like “TC” (a T with a curved second leg) never stands alone: all 16 times it comes just before one of six box-like signs, and the pair spells
two letters. In the backwards words the TC sign is the second letter of the Latin pair (m or n after a vowel, u after q, r after r) and the box gives the first.
Both boxes for e (<i>em</i>, <i>en</i>) and for i/u (<i>in</i>, <i>un</i>) look the same at this resolution; any dots that might tell them apart are not resolvable.</p>
<table><tr><th>Latin</th><th>signs (as written)</th><th>count</th><th>where</th></tr>
{''.join(lig_rows)}
</table>
<p class="small">The author used the ligatures consistently: <i>qu</i>, <i>rr</i> and <i>um</i> every time, and a vowel + m/n when it ends the word or comes before a consonant
(no<b>men</b>, sanct… <b>an</b>, vol<b>un</b>tas, t<b>en</b>tationem, <b>in</b>ducas), but not before a vowel (adv<i>en</i>iat, p<i>an</i>em, quotidi<i>an</i>um) and not in the short word “in”.
The encoder below follows the same rule; encoding the prayer with it gives back all 247 signs of the page exactly.</p>
</div>
</div>
</section>

<section>
<h2>Line by line</h2>
<p class="small">Each line straightened, with its letters as written underneath (blue = ligature signs, · = star), then those words turned round.</p>
{line_svgs()}
</section>

<section>
<h2>Heading and signature</h2>
<div class="figwrap"><h3>Heading</h3><img class="wide" src="img/title-line.jpg" alt="The heading line of signs">
<p class="small">r e t a p ★ r e t s o n: RETAP RETSON, <b>Pater noster</b>, the usual title of the prayer. The first line of the text repeats it in red.</p></div>
<div class="figwrap"><h3>Signature</h3><img class="wide" src="img/signature.jpg" alt="CHIN LHAMA - BR in capitals with a row of signs below">
<p class="small">Under the capitals CHIN LHAMA – BR the author drew one sign per letter. These do <b>not</b> follow the prayer’s alphabet: the signs under C, H, I, N, L, B, R look like the prayer’s
s, g, t, e, r, a, p, and the signs under A and M (a hook with dots, an F with a dot) don’t occur in the prayer at all. So the name line is a second, separate alphabet.
Some of its signs look like decorated letters of the Standard Galactic Alphabet named in the hint (C ≈ ᓵ, a hook with a dot; A ≈ ᔑ; R ≈ ∷ with a cross through it;
H ≈ ⍑ upside down), but I don’t see a rule that links the two alphabets. The two A’s and the two H’s match each other, so it is at least a consistent one-sign-per-letter line.</p></div>
</section>

<section>
<h2>Encoder and decoder</h2>
<div class="tool">
<h3>Latin → signs</h3>
<p class="small">Type Latin; each word is reversed and drawn with the signs above (letters with no known sign show as “?”).</p>
<textarea id="encIn" rows="3">Pater noster, qui es in caelis, sanctificetur nomen tuum.</textarea>
<label class="small"><input type="checkbox" id="encLig" checked> use the author’s ligatures</label>
<div id="encOut" class="signs"></div>
<div class="small mono" id="encCodes"></div>
</div>
<div class="tool">
<h3>Signs → Latin</h3>
<p class="small">Paste sign codes (one per sign, separated by spaces): a–v for the single-letter signs, <span class="mono">~</span> for the TC ligature sign,
<span class="mono">U E I Q R A</span> for the six boxes, <span class="mono">*</span> for a star, <span class="mono">-</span> for a line-end dash. The box is filled in with the
TC sign’s letter; the two pairs that look alike are shown as [m|n]e and n[i|u]. The full page is loaded below.</p>
<textarea id="decIn" rows="8">{e(codes_txt)}</textarea>
<div class="plain small" id="decOut"></div>
</div>
<div class="tool">
<h3>Backwards words ↔ Latin</h3>
<textarea id="revIn" rows="3">{e(written_txt.splitlines()[0])}</textarea>
<div class="plain small" id="revOut"></div>
</div>
</section>

<section>
<h2>Transcription</h2>
<p class="small">Sign codes per line (same codes as the decoder), then the letters as written.</p>
<pre class="tx">{e(codes_txt)}</pre>
<pre class="tx">{e(written_txt)}</pre>
</section>

<section>
<h2>How it was solved</h2>
<ol class="small">
<li><b>Image.</b> The only copy is the 360p YouTube stream (640×352). I aligned all 318 frames to the middle one (ECC homography), averaged them at 4×,
sharpened, warped the block to a rectangle, and then followed each of the 13 slightly curved lines through the stars to cut straight strips.</li>
<li><b>First transcription.</b> About 25 sign shapes plus a five-pointed star. The stars fall where word breaks would be (48 of them, average word 4.9 signs),
and four lines end in a dash. Repeats stood out at once (in my first working labels): “5XE” three times alone and four more times as a word ending, “POQI”, “IQYT5” and “5TGXE” twice each, “ET” four times.</li>
<li><b>Wrong turns.</b> Since the author is Brazilian and signs “– BR”, I first tried Portuguese, and the name line as a crib (it gives nine letters),
but with those letters the heading reads “LNI?R LNIC??”. Word-level and 4-gram solvers in Portuguese and English, reading words both ways, gave nothing readable (about −2.5 to −2.6 log-probability per letter, far below real text).</li>
<li><b>The hint.</b> The friend’s backwards-word reply (“name of the person = J.P.2”, an answer phrase like the pseudo-Latin “ameno dori me”) and the #SatorSquare tag suggested Latin and a prayer.
The author also writes his descriptions with backwards words (“Ih dlrow” = Hi world, “Etneserp” = Presente).</li>
<li><b>Latin, words reversed.</b> The same solver with a Latin word list, reading each word backwards, came back with “mater noster umi es in caeeis sumctinicetur novum tuum…”,
which is plainly the Pater Noster. All 50 words then line up with the prayer, with every length matching.</li>
<li><b>Cleaning up with the known text.</b> Lining each sign up with its letter showed where my first classes were wrong: three shapes I had split were the same <i>e</i>, and the “TC” class turned out to be the ligature sign.
The ligatures are why a plain substitution solver struggled.</li>
</ol>
</section>

<section>
<h2>Notes</h2>
<ul class="small">
<li>At 360p a dot is one or two pixels. Most signs carry dots and I read them from the stacked image, but a sign could hide a dot I missed. The letters don’t depend on it: every word is fixed by the prayer.</li>
<li>The video has since been retitled “21👎- O Tal do Riscaderno…” (roughly “the so-called scribble-notebook”), with the description
“I’m sorry, but is truth. 646f6e74 636c69636b 696e 74686973 766964656f”; the hex is “dont click in this video”.</li>
<li>I found nothing online about “Agostuv987”. The “BBUUP ÷ P = PB” exchange in the comments is a separate number riddle.</li>
<li>Source note: Evernote clip 2021-03-24 (comment notification, the video, and its original description: “Criado Por: Chin Lhama – 13 Years … ‘Ih dlrow🌎.’ ~Lhama, Chin. Etneserp”).</li>
</ul>
<details class="small"><summary>Screenshots from 2021</summary>
<img class="wide" src="img/yt-comment-notification.png" alt="YouTube notification: Chin Lhama commented on your video Let's Crack Zodiac - Episode 7 (mini) - Training Day: HardNote: https://youtu.be/G23K1tTM36g">
<img class="wide" src="img/yt-description-2021.png" alt="The video's original title and description, March 2021">
</details>
<p class="small">Files: <span class="mono">work/transcription.json</span> (every sign with line, position, code and letter),
<span class="mono">work/video-info.json</span> (title, description and comments as fetched),
scripts <span class="mono">stack.py</span> → <span class="mono">rect.py</span> → <span class="mono">rowstrips.py</span> → <span class="mono">prepare_assets.py</span> → <span class="mono">build_report.py</span>,
and the solvers <span class="mono">solve.py</span> (word level) and <span class="mono">solve_ng.py</span> (4-gram).</p>
</section>
</main>
<script>
{JS}
</script>
</body>
</html>
'''
open(os.path.join(ROOT, 'index.html'), 'w').write(page)
print('wrote index.html', len(page), 'bytes;', n_letters, 'letters,', n_stars, 'stars')
