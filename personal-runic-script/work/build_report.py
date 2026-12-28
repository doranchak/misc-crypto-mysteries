"""Build index.html for the u/TaxxieKab runic-script report from results/*.json and img/.
usage: python3.11 -I work/build_report.py   (run from the folder)"""
import sys, json, os, html, collections, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from transcript import TOKENS, PUNCT, LINES

dec = json.load(open('results/decoding.json'))
KEY = json.load(open('results/key.json'))['key']
BOX = json.load(open('results/boxes_1400.json'))
WCHK = json.load(open('results/word_check.json'))
MD = json.load(open('results/minidict.json'))
words = dec['words']
seq = [t for l in TOKENS for t in l]
cnt = collections.Counter(seq)
PN = {'.': 'p_dot', '//': 'p_dslash', ':_': 'p_face', './': 'p_dotslash', '>': 'p_arrow'}
def gfile(t): return f'img/glyphs/{PN.get(t, t)}.png'
E = html.escape

# examples per label
ex = collections.defaultdict(list)
for w in words:
    for t in w['tokens']:
        if w['word'] not in ex[t] and len(ex[t]) < 4: ex[t].append(w['word'])

VOWELS = ['b', 's', 'e', 'j', 'q', 'm', '2', 'y', '1', 'g']
CONS = ['n', 'p', '4', 'h', 'w', 'o', 'l', 'x', 'z', 'a', 'c', 'd', 'u', '5', '7', '3', 'r', 't', 'k', 'f', 'v', '6']
ARPA = {'a': 'DH', 'b': 'IH', 'c': 'S', 'd': 'Z', 'e': 'EH / EY₁', 'f': 'R', 'g': 'UW / UH', 'h': 'K', 'i': '—', 'j': 'AE',
        'k': 'L', 'l': 'F', 'm': 'AH (ə, ʌ)', 'n': 'B', 'o': 'T', 'p': 'D (and flapped T)', 'q': 'AA', 'r': 'N', 's': 'IY',
        't': 'NG', 'u': 'SH', 'v': 'W', 'w': 'P', 'x': 'V', 'y': 'ER (before r)', 'z': 'TH', '1': 'AO / OW₁', '2': '? (reduced vowel)',
        '3': 'M', '4': 'G', '5': 'HH', '6': 'Y', '7': 'JH'}
DESC = {'a': 'bow-tie ᛞ', 'b': 'R-rune ᚱ', 'c': 'stem + long diagonal from the top', 'd': 'as c, with a second short diagonal',
        'e': 'ᛉ (elk-rune)', 'f': 'stem + two short strokes (ᚨ-like)', 'g': 'ᛟ (othala)', 'h': 'H-rune ᚺ', 'i': 'S-zigzag ᛊ',
        'j': 'upside-down elk-rune ᛦ', 'k': 'stem + one short stroke at mid-height', 'l': 'V with a vertical left side',
        'm': 'diamond with crossed legs ᛝ', 'n': 'arrow with two pairs of barbs', 'o': 'stem + short stroke at the top (ᛚ)',
        'p': 'stem + stroke from the top, bent (ᚠ-like)', 'q': 'two stems joined by a V (ᛖ-like)', 'r': 'N-rune ᚾ',
        's': 'P-rune ᚹ', 't': 'asterisk on a stem', 'u': 'U-rune ᚢ', 'v': 'stem + nested double V at the top',
        'w': 'arrow ᛏ', 'x': 'as l, with an extra stroke', 'y': 'small zigzag on a stem (ᛋ-like)', 'z': 'K-shape',
        '1': 'stem with hooks (ᛇ)', '2': 'X (ᚷ)', '3': 'plain stem ᛁ', '4': 'H-rune with a second diagonal',
        '5': 'angle ᚲ', '6': 'stem + single V at the top', '7': 'U-rune with an inner stroke'}

def glyph(t, h=38, cls=''):
    return f'<img src="{gfile(t)}" alt="rune {E(t)}" style="height:{h}px" class="{cls}">'

def key_rows(labels):
    out = []
    for t in labels:
        ipa = KEY[t]
        exs = ', '.join(E(w) for w in ex.get(t, []))
        out.append(f'<tr data-lab="{E(t)}"><td class="gl">{glyph(t, 44)}</td><td class="lab">{E(t)}</td>'
                   f'<td class="ipa">{E(ipa)}</td><td class="mono small">{E(ARPA[t])}</td><td class="n">{cnt[t]}</td>'
                   f'<td class="small">{E(DESC[t])}</td><td class="small">{exs}</td></tr>')
    return '\n'.join(out)

# reverse table: sound -> rune(s)
REV = [
 ('Vowels and diphthongs', [('ɪ (sit)', 'b'), ('i (see; also "it", -ing)', 's'), ('e / ɛ (bed, way)', 'e'), ('æ (cat)', 'j'), ('a / ɑ (father)', 'q'),
   ('ə / ʌ (the, but)', 'm'), ('ɚ (letters, better)', 'y'), ('o / ɔ (don\'t, course)', '1'), ('u / ʊ (to, you)', 'g'), ('reduced vowel (once)', '2'),
   ('aɪ (I, by, write)', 'qs'), ('eɪ (way, made)', 'es'), ('oʊ (whole / no, oh)', '1g|mg'), ('aʊ (vowels)', 'jmv'), ('ɚr (-er, -ers)', 'yf')]),
 ('Consonants', [('p', 'w'), ('b', 'n'), ('t', 'o'), ('d (and flapped t)', 'p'), ('k', 'h'), ('g', '4'), ('f', 'l'), ('v', 'x'), ('θ', 'z'), ('ð', 'a'),
   ('s', 'c'), ('z', 'd'), ('ʃ', 'u'), ('h', '5'), ('dʒ', '7'), ('m', '3'), ('n', 'r'), ('ŋ', 't'), ('l', 'k'), ('r', 'f'), ('w', 'v'), ('j (y)', '6'),
   ('tʃ, ʒ', '')]),
 ('Marks', [('ʰ aspiration / release after t or k', 'i'), ('full stop', '.'), ('sentence end', './'), ('pause (comma pair)', '//'), ('face-like mark •_•', ':_'), ('arrow', '>')]),
]
def rev_html():
    out = []
    for title, rows in REV:
        out.append(f'<h3>{E(title)}</h3><div class="revgrid">')
        for snd, labs in rows:
            if not labs:
                out.append(f'<div class="rv na"><span class="snd">{E(snd)}</span><span class="small muted">not in the text</span></div>'); continue
            alts = []
            for alt in labs.split('|'):
                toks = [alt] if alt in PUNCT else list(alt)
                alts.append(''.join(glyph(x, 30) for x in toks) + f'<span class="mono small">{E(alt)}</span>')
            out.append(f'<div class="rv"><span class="snd">{E(snd)}</span>{" or ".join(alts)}</div>')
        out.append('</div>')
    return '\n'.join(out)

# interlinear
def interlinear():
    out = []; gi = 0; wi = 0
    wstart = {w['start']: k for k, w in enumerate(words)}
    pos = 0
    for li, toks in enumerate(TOKENS):
        out.append(f'<div class="iline"><span class="ln">{li + 1}</span>')
        end = pos + len(toks)
        while pos < end:
            k = wstart[pos]; w = words[k]
            cells = []
            for j in range(w['n']):
                t = seq[pos + j]
                ipa = KEY.get(t, '')
                cells.append(f'<span class="tk" data-i="{pos + j}">{glyph(t, 34)}<span class="tl">{E(t)}</span>'
                             f'<span class="ti">{E(ipa)}</span></span>')
            cls = 'wd punct' if w['tokens'][0] in PUNCT else 'wd'
            note = f' title="{E(w["note"])}"' if w['note'] else ''
            flag = ' *' if w['note'] else ''
            out.append(f'<span class="{cls}" data-w="{k}"{note}><span class="tks">{"".join(cells)}</span>'
                       f'<span class="we">{E(w["word"])}{flag}</span></span>')
            pos += w['n']
        out.append('</div>')
    return '\n'.join(out)

def lines_html():
    out = []
    for li, toks in enumerate(TOKENS):
        out.append(f'<figure class="strip"><img src="img/line{li + 1:02d}.jpg" alt="manuscript line {li + 1}" loading="lazy">'
                   f'<figcaption><b>L{li + 1}</b> <span class="mono">{E(LINES[li])}</span></figcaption></figure>')
    return '\n'.join(out)

wc_rows = ''.join(f'<tr><td>{E(r["word"])}</td><td class="mono">{E(r["written"])}</td><td class="mono">{E(r["dictionary"])}</td>'
                  f'<td class="n">{r["edits"]}</td></tr>' for r in WCHK if r['edits'])
nexact = sum(r['edits'] == 0 for r in WCHK); nnear = sum(r['edits'] <= 1 for r in WCHK)

plain = open('results/plaintext.txt').read().strip()
DATA = {'tok': TOKENS, 'box': BOX, 'words': [{k: w[k] for k in ('word', 'start', 'n', 'ipa', 'note')} for w in words],
        'key': KEY, 'pn': PN, 'cnt': cnt}
# compact dictionary: word:pron with ARPAbet codes -> single chars
PH = 'AA AE AH AO AW AY B CH D DH EH ER EY F G HH IH IY JH K L M N NG OW OY P R S SH T TH UH UW V W Y Z ZH'.split()
code = {p: chr(65 + i) if i < 26 else chr(97 + i - 26) for i, p in enumerate(PH)}
def cpr(pr):
    s = ''
    for x in pr.split():
        b = re.sub(r'\d', '', x); s += code[b]
        if x[-1] == '0': s += '0'
    return s
md = ';'.join(f'{w}:{cpr(p)}' for w, p in MD.items())

CSS = r"""
:root{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;--accent:#6b3fa0;--blue:#2a6f97;
--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header,main{max-width:1180px;margin:0 auto;padding:0 22px}
header{padding-top:28px}
h1{font-size:27px;margin:0 0 4px;letter-spacing:-.01em}
h2{font-size:21px;margin:0 0 8px;padding-top:6px}
h3{font-size:16px;margin:18px 0 6px}
section{margin-top:40px}
a{color:var(--blue)}
.sub{color:var(--muted);font-size:14px}
.status{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:12px}
.muted{color:var(--muted)} .small{font-size:13px}
code,.mono{font-family:var(--mono);font-size:13px}
code{background:var(--soft);padding:1px 5px;border-radius:4px}
.answer{background:#fffef9;border:1px solid var(--line);border-radius:10px;padding:16px 22px;margin-top:16px;font:500 18px/1.65 Georgia,"Times New Roman",serif}
.answer p{margin:0 0 8px}
.method{margin-top:10px;font-size:14px}
nav.toc{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 16px;margin-top:22px}
nav.toc ol{margin:4px 0;padding-left:22px;columns:2;column-gap:30px}
@media (max-width:700px){nav.toc ol{columns:1}}
.card{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 14px}
.note{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px;margin:10px 0}
.twocol{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:22px;align-items:start}
@media (max-width:860px){.twocol{grid-template-columns:1fr}}
table{border-collapse:collapse;width:100%;background:var(--panel);border:1px solid var(--line);font-size:14px}
th,td{padding:4px 8px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}
th{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
td.lab{font:700 16px var(--mono);color:var(--muted);text-align:center}
td.ipa{font:700 20px var(--mono);color:var(--accent);text-align:center;white-space:nowrap}
td.gl{width:46px;text-align:center}
tr.hl td{background:#fff3c4}
.revgrid{display:flex;flex-wrap:wrap;gap:8px}
.rv{display:flex;align-items:center;gap:6px;background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:4px 8px}
.rv .snd{font:600 14px var(--mono);color:var(--accent);margin-right:4px}
.rv.na{opacity:.6}
.photoimg{max-width:100%;border:1px solid var(--line);border-radius:8px}
figure{margin:0}
.strip{margin:6px 0 10px}
.strip img{width:100%;border:1px solid var(--line);border-radius:6px;display:block}
.strip figcaption{font-size:13px;margin-top:2px;word-break:break-all}
/* visualizer */
.viz{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:18px;align-items:start}
@media (max-width:900px){.viz{grid-template-columns:1fr}}
.photo{position:relative;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:#ddd}
.photo img{display:block;width:100%;height:auto}
.photo svg{position:absolute;inset:0;width:100%;height:100%}
.photo rect{fill:transparent;stroke:transparent;stroke-width:2;cursor:pointer}
.photo.boxes rect{stroke:#7c4dbb55}
.photo rect.hl{fill:#ffd54a66;stroke:#c48a00}
.photo rect.same{fill:#7c4dbb33;stroke:#7c4dbb}
.photo text{font:700 22px var(--mono);fill:#6b3fa0;paint-order:stroke;stroke:#fffef6;stroke-width:5px;pointer-events:none;text-anchor:middle}
.photo.nolab text{display:none}
.controls{display:flex;gap:16px;font-size:13px;color:var(--muted);margin:6px 0;flex-wrap:wrap}
.side{position:sticky;top:8px}
.detail{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 14px;min-height:150px}
.detail .big{font:700 30px var(--mono);color:var(--accent)}
.detail img{vertical-align:middle}
.readout{font:16px/1.8 Georgia,serif;margin-top:10px}
.readout .w{cursor:pointer;border-radius:3px;padding:0 2px}
.readout .w.hl{background:#ffd54a99}
.iline{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:flex-end;padding:8px 0;border-bottom:1px solid var(--line)}
.iline .ln{width:22px;color:var(--muted);font-size:12px;align-self:center}
.wd{display:inline-flex;flex-direction:column;align-items:center;border:1px solid transparent;border-radius:6px;padding:2px}
.wd:hover{border-color:var(--line)}
.wd .tks{display:flex;gap:1px}
.wd .we{font:600 13px Georgia,serif;color:var(--ink);margin-top:2px}
.wd.punct .we{color:var(--muted)}
.tk{display:inline-flex;flex-direction:column;align-items:center;cursor:pointer;border-radius:4px;padding:1px}
.tk img{display:block}
.tk .tl{font:11px var(--mono);color:var(--muted)}
.tk .ti{font:700 13px var(--mono);color:var(--accent);min-height:16px}
.tk.hl{background:#ffd54a99}
.tk.same{background:#e7dcf6}
/* codec */
textarea,input[type=text]{width:100%;font:14px var(--mono);padding:8px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink)}
textarea{min-height:70px}
.out{background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:8px;min-height:50px;margin-top:6px}
.out .rr{display:flex;flex-wrap:wrap;gap:2px 2px;align-items:flex-end}
.out .sp{width:14px}
.out .unk{font:13px var(--mono);color:#b42318;padding:0 4px}
.kb{display:flex;flex-wrap:wrap;gap:4px;margin-top:6px}
.kb button{display:inline-flex;flex-direction:column;align-items:center;border:1px solid var(--line);background:var(--panel);border-radius:6px;padding:3px 5px;cursor:pointer;font:12px var(--mono);color:var(--accent)}
.kb button:hover{background:#fff3c4}
button.act{border:1px solid var(--line);background:var(--soft);border-radius:6px;padding:4px 10px;cursor:pointer;font-size:13px}
pre{background:var(--soft);padding:8px 10px;border-radius:6px;overflow:auto;font-size:12.5px}
blockquote{margin:8px 0;padding:6px 12px;border-left:4px solid var(--line);background:var(--panel)}
footer{max-width:1180px;margin:40px auto;padding:0 22px;color:var(--muted);font-size:13px}
"""

body = f"""<header>
<h1>"Decipher my personal runic script!": u/TaxxieKab's phonetic rune alphabet, read in full</h1>
<div class="sub">r/codes post <a href="https://www.reddit.com/r/codes/comments/iqlbfe/decipher_my_personal_runic_script/">iqlbfe</a> by u/TaxxieKab, 2020-09-11 · one notebook page, 10 lines, 324 marks (33 rune types + 5 punctuation marks) · report 2026-12-25</div>
<div class="status">SOLVED: the whole page reads as English under one consistent sound key (no solution was posted in the thread; the OP never confirmed one)</div>
<div class="answer">
<p>This is a runic alphab(e)t designed to write English phonetically. It contains twenty-six letters and ten vowels.</p>
<p>I was initially inspired to create this script when I realized that I sing with better technique when reading music in languages I don't speak.</p>
<p>But then of course I got carried away and made a whole-ass runic alphabet because why not •_•</p>
<p>Oh // and by the way // if you're reading th(is) → congrats. You have no life. Just like me.</p>
</div>
<div class="method"><b>Method in one line:</b> each rune is one English sound (American accent: flapped t is written d, "ten" is written "tin"), diphthongs are spelled out as two or three runes (aɪ = a + i, eɪ = e + i, aʊ = æ + ə + w), and a zigzag mark ʰ follows some released t/k. A simulated-annealing solver with a phoneme 4-gram model got 94% of the runes right; the text's own words "runic alphabet" and "phonetically" then gave the rest.
The page itself says the script has "ten vowels", and exactly ten vowel runes occur in it.</div>
<nav class="toc"><b>Contents</b><ol>
<li><a href="#puzzle">The post and the image</a></li>
<li><a href="#transcription">Transcription</a></li>
<li><a href="#key">Key: rune → sound</a></li>
<li><a href="#reverse">Key: sound → rune</a></li>
<li><a href="#viz">Visualizer (photo overlay)</a></li>
<li><a href="#interlinear">Interlinear reading</a></li>
<li><a href="#codec">Encoder / decoder</a></li>
<li><a href="#how">How it was found</a></li>
<li><a href="#verify">Verification</a></li>
<li><a href="#side">Side puzzle in the thread: hidden RSA reply "Indeed"</a></li>
<li><a href="#sources">Sources and credits</a></li>
<li><a href="#open">Open questions</a></li>
</ol></nav>
</header>
<main>

<section id="puzzle"><h2>1. The post and the image</h2>
<div class="twocol">
<div><a href="src/reddit/79vkcjogqgm51.jpg"><img class="photoimg" src="img/photo_1400.jpg" alt="Notebook page with ten lines of hand-drawn runes"></a>
<div class="small muted">Image: <a href="https://i.redd.it/79vkcjogqgm51.png">i.redd.it/79vkcjogqgm51.png</a> (3024×4032 PNG, 15.6 MB; a JPEG copy at full size is in <code>src/reddit/</code>). Click for full size.</div></div>
<div>
<p>u/TaxxieKab posted the photo as an image post titled <b>"Decipher my personal runic script!"</b> (flair "No Transcript", score 22). Two minutes later the OP added this comment with a typed transcript, in which each rune is replaced by a Latin letter or digit:</p>
<blockquote>This is a personal script I came up with (strictly designed for English!) that, in theory at least, is supposed to make lyrics easier to sing by making diphthongs more visible and utilizing a good bit of phonetics. I was also just kinda bored and runes are pretty. Have a go!<br>[Transcript]<br><span class="mono small" style="word-break:break-all">{E(open('src/reddit/op_transcript_raw.txt').read().strip())}</span></blockquote>
<p>The letters are just labels the OP gave the runes in order of first appearance (a, b, c, b, d, e, b, f, g, …). The OP used <code>r</code> for the 10th new rune and digits 1–7 for the late ones. They carry no sound value, but they are a convenient way to name the runes, so this report keeps them.</p>
<p>Only other comments: a now-deleted user said "This looks like Liber Primus"; the OP replied "Huh, I had to look that up. Interesting but def not anything I referenced!". The rest of that sub-thread is a separate puzzle by deleted users (see <a href="#side">§10</a>). Nobody attempted the runes.</p>
</div></div>
</section>

<section id="transcription"><h2>2. Transcription</h2>
<p><b>How it was made.</b> The ten text lines were found by row ink profiles, and each line was cut into one box per mark by connected components (two pairs of touching runes were split at the thinnest column). The boxes were then matched in order to the tokens of the OP's transcript, and every crop was grouped by its label on a contact sheet (below). Any crop that looks unlike the rest of its row is a transcription error. The sheet shows that the OP's typed transcript is right except in three places, where the image wins (each image reading is also the one that makes sense in the decoded text):</p>
<table style="max-width:760px"><tr><th>position</th><th>OP typed</th><th>image shows</th><th>decoded word</th></tr>
<tr><td>line 1, rune 16</td><td class="mono">i</td><td class="mono">l</td><td>alphab(e)t: <i>æ l f…</i> (typo; the l-rune is the same shape as in lines 2, 8, 9)</td></tr>
<tr><td>line 3, rune 26</td><td class="mono">k</td><td class="mono">r</td><td>initially: <i>ɪ n ɪ ʃ ə l i</i> (the stroke crosses the stem: ᚾ, not the k-rune)</td></tr>
<tr><td>line 7, rune 4</td><td class="mono">t</td><td class="mono">i</td><td>got(ʰ): the zigzag mark, not the asterisk rune</td></tr>
<tr><td>end of line 10</td><td class="mono">(nothing)</td><td class="mono">./</td><td>the final "dot + slash" mark was left out of the typed transcript</td></tr>
</table>
<p class="small muted">Punctuation in the labels: <code>.</code> dot, <code>./</code> dot followed by a slash, <code>//</code> double slash, <code>:_</code> two dots over a bar (a face-like mark), <code>&gt;</code> arrow. No rune was hard to read; the only doubts are about what the writer meant (see <a href="#open">open questions</a>). Machine-readable: <a href="work/transcript.py">work/transcript.py</a>, <a href="results/decoding.json">results/decoding.json</a>, glyph boxes <a href="results/glyph_boxes.json">results/glyph_boxes.json</a>.</p>
<h3>Line by line (image strip, then the labels)</h3>
{lines_html()}
<h3>Contact sheet: every crop, grouped by label</h3>
<p class="small">Each row is one label; the numbers are line.position. <a href="img/contact_sheet.png">Open full size</a>.</p>
<a href="img/contact_sheet.png"><img class="photoimg" src="img/contact_sheet.png" alt="contact sheet of all rune crops grouped by label" loading="lazy" style="max-height:900px"></a>
</section>

<section id="key"><h2>3. Key: rune → sound</h2>
<p>Sound values in IPA (American English). "ARPAbet" gives the CMU dictionary symbol for comparison. Counts are over the 324 marks. Hover a row to highlight that rune in the visualizer.</p>
<h3>The ten vowel runes ("ten vowels")</h3>
<table class="keyt"><tr><th>rune</th><th>OP label</th><th>sound</th><th>ARPAbet</th><th class="n">n</th><th>shape</th><th>in words</th></tr>
{key_rows(VOWELS)}</table>
<h3>The 22 consonant runes seen (of "twenty-six letters")</h3>
<table class="keyt"><tr><th>rune</th><th>OP label</th><th>sound</th><th>ARPAbet</th><th class="n">n</th><th>shape</th><th>in words</th></tr>
{key_rows(CONS)}</table>
<h3>Mark and punctuation</h3>
<table class="keyt"><tr><th>rune</th><th>OP label</th><th>sound</th><th>ARPAbet</th><th class="n">n</th><th>shape</th><th>in words</th></tr>
{key_rows(['i'])}
<tr><td class="gl">{glyph('.', 30)}</td><td class="lab">.</td><td class="ipa">.</td><td colspan="2" class="small">full stop (3)</td><td colspan="2" class="small">after "phonetically", "vowels", "speak"</td></tr>
<tr><td class="gl">{glyph('./', 30)}</td><td class="lab">./</td><td class="ipa">.</td><td colspan="2" class="small">sentence end (3)</td><td colspan="2" class="small">after "congrats", "life", "me"</td></tr>
<tr><td class="gl">{glyph('//', 30)}</td><td class="lab">//</td><td class="ipa">,</td><td colspan="2" class="small">pause, used in pairs like dashes (2)</td><td colspan="2" class="small">"oh // and by the way // if…"</td></tr>
<tr><td class="gl">{glyph(':_', 30)}</td><td class="lab">:_</td><td class="ipa">•_•</td><td colspan="2" class="small">two dots over a bar (1)</td><td colspan="2" class="small">after "because why not": read as a deadpan face</td></tr>
<tr><td class="gl">{glyph('>', 30)}</td><td class="lab">&gt;</td><td class="ipa">→</td><td colspan="2" class="small">arrow (1)</td><td colspan="2" class="small">"if you're reading th → congrats"</td></tr>
</table>
<p class="small">Notes: the l-rune <b>k</b> is also written twice where an r is expected ("inspired", "create"); r is left out after k/g in "script" and "congrats". Diphthongs are spelled as sequences: aɪ = <b>q s</b>, eɪ = <b>e s</b> (once <b>e b</b> in "a"), oʊ = <b>1 g</b> or <b>m g</b>, aʊ = <b>j m v</b> ("vowels"). The tense i-rune <b>s</b> is also used before ŋ ("sing", "reading", "English" = i-ŋ-l-ɪ-ʃ) and in "it". Rune <b>2</b> occurs only once, in "realized", as its reduced middle vowel.</p>
</section>

<section id="reverse"><h2>4. Key: sound → rune</h2>
{rev_html()}
<p class="small muted">tʃ (ch) and ʒ (as in "vision") do not occur in the text. They are probably two of the four consonant letters that the page says exist but that do not appear.</p>
</section>

<section id="viz"><h2>5. Visualizer</h2>
<p>Hover a rune on the photo or a word in the reading to see its value. Click a rune to mark every rune of the same kind.</p>
<div class="viz">
<div><div class="controls"><label><input type="checkbox" id="cbBoxes"> show boxes</label><label><input type="checkbox" id="cbLab"> show sounds on photo</label><button class="act" id="clearSame">clear marks</button></div>
<div class="photo" id="photo"><img src="img/photo_1400.jpg" alt="rune page"><svg id="psvg" viewBox="0 0 1400 1867" preserveAspectRatio="none"></svg></div></div>
<div class="side"><div class="detail" id="detail"><span class="muted">Hover a rune…</span></div>
<div class="readout" id="readout"></div></div>
</div>
</section>

<section id="interlinear"><h2>6. Interlinear reading</h2>
<p>For each manuscript line: the rune (the writer's own handwriting), the OP's label, the sound, and the English word. Words marked * have a note (hover).</p>
<div id="ilin">{interlinear()}</div>
</section>

<section id="codec"><h2>7. Encoder / decoder</h2>
<div class="twocol">
<div class="card"><h3>Decode OP-style labels</h3>
<p class="small">Type or paste runes as the OP's labels (letters a–z, digits 1–7, punctuation <code>. ./ // :_ &gt;</code>). Default: the corrected transcription.</p>
<textarea id="decIn"></textarea>
<div class="out" id="decOut"></div></div>
<div class="card"><h3>Encode English into the script</h3>
<p class="small">Uses a built-in pronunciation list (5,000 common words from CMUdict) and the writer's habits: diphthongs split, -er = ɚ+r, and optionally flapped t written as d.</p>
<input type="text" id="encIn" value="this is a runic alphabet designed to write english phonetically">
<div class="controls"><label><input type="checkbox" id="cbFlap" checked> flapped t → d (American)</label></div>
<div class="out" id="encOut"></div>
<div class="small muted" id="encLab"></div></div>
</div>
<div class="card" style="margin-top:14px"><h3>Rune keyboard</h3>
<p class="small">Click runes to write; the sounds appear underneath. <button class="act" id="kbClear">clear</button> <button class="act" id="kbBack">⌫</button> <button class="act" id="kbSpace">space</button></p>
<div class="kb" id="kb"></div>
<div class="out"><div class="rr" id="kbOut"></div><div class="mono small" id="kbIpa"></div></div>
</div>
</section>

<section id="how"><h2>8. How it was found</h2>
<h3>8.1 What the statistics said</h3>
<p>314 runes of 33 types (plus 10 punctuation marks), with no word spaces. Two bigrams stand out: <b>q s</b> (12 of the 15 q's are followed by s) and <b>o i</b> (10 of the 12 i's follow o; the other two follow h). The most common rune, <b>s</b>, is 10.8% of the text. The 11-rune string <b>f g r b h (i) j k l m n</b> occurs twice, once near the start and once near the end. The OP said the script is phonetic English and splits diphthongs, so I treated it as a sound-by-sound substitution of English without word breaks.</p>
<h3>8.2 Phoneme-model annealing</h3>
<p>About 8.1 million words of English song lyrics (Genius lyrics dump on Hugging Face, <a href="https://huggingface.co/datasets/theelderemo/genius-lyrics-cleaned">theelderemo/genius-lyrics-cleaned</a>, shard 0, songs ≥95% covered by CMUdict) were converted to phonemes with <a href="https://github.com/cmusphinx/cmudict">CMUdict</a>. From them I built interpolated phoneme 4-gram models in six versions of the sound inventory (<a href="work/phon_lm.py">work/phon_lm.py</a>). A one-to-one simulated-annealing solver (<a href="work/phsa.c">work/phsa.c</a>) scored each phrase between punctuation marks. On planted controls (random lyrics of the same length and phrase lengths, enciphered with a random key) it recovered 95–100% of the text.</p>
<table style="max-width:820px"><tr><th>model variant</th><th class="n">best score</th><th>result</th></tr>
<tr><td>atomic: 39 ARPAbet phonemes, diphthongs as one symbol</td><td class="n">−416.3</td><td>fragments only</td></tr>
<tr><td>split: aɪ/eɪ/ɔɪ/aʊ/oʊ = vowel + special off-glide symbol</td><td class="n">−416.7</td><td>"…and by the way…", "…just like…"</td></tr>
<tr><td>split, ER = ə + r</td><td class="n">−423.4</td><td>worse</td></tr>
<tr><td>atomic, schwa ≠ strut</td><td class="n">−422.7</td><td>worse</td></tr>
<tr><td><b>splitIU: off-glides written as the i and u vowels</b></td><td class="n"><b>−390.1</b></td><td>"this is…", "I was…", "and by the way", "you have…", "just like she", "because why not"; <b>26 of 32 runes right, 94% of rune tokens</b></td></tr>
<tr><td>split, off-glides written as ɪ and ʊ</td><td class="n">−399.0</td><td>similar, a little worse</td></tr>
<tr><td>homophonic (several runes per sound allowed)</td><td class="n">—</td><td>collapses to one repeated vowel ("ooh ooh…"): discarded</td></tr>
<tr><td>English letters instead of sounds (homophonic)</td><td class="n">—</td><td>collapses to "ohohoh…": discarded</td></tr>
</table>
<p class="small">Planted controls scored −290 to −321 on the same length, so even the best key fitted the model worse than real lyrics do. The writer's accent and habits explain this: flaps, "tin" for "ten", -ing with tense i, the ʰ mark. The best machine key was wrong only for six rare runes: t, u, y, z, 2, 3 (ŋ, ʃ, ɚ, θ, reduced vowel, m); the aspiration mark i was given a sound (ER). All scores and keys: <a href="results/solver_runs.txt">results/solver_runs.txt</a>.</p>
<h3>8.3 Finishing by hand</h3>
<ol>
<li>With the machine key, the repeated 11-rune string read <i>r u n ɪ k … æ l f ə b</i>, i.e. <b>"runic alphab(et)"</b>. So the text is not lyrics but a note about the script itself.</li>
<li>Line 1 then reads "This is a runic alphab(e)t <i>d ə z a i n d</i> (designed) <i>t u</i> (to) <i>r a i t</i> (write)", and the end of the first sentence, <i>f ə n e d ɪ k l i</i>, is <b>"phonetically"</b> with the American flap written as d. Between them, <i>i ŋ l ɪ ʃ</i> must be "English", which gives t = ŋ and u = ʃ.</li>
<li>The zigzag rune <b>i</b> comes only after t or k ("runic·", "write·", "it·", "create·", "that·", "tech·nique", "don't·", "but·", "got·", "alphabet·", "not·", "congrat·s"). It is not a sound but a release or aspiration mark (ʰ). Leaving it out makes every word read normally.</li>
<li>Sentence 2: "It contains twenty-six <i>l e d ɚ r s</i> (letters) and ten <i>v æ ə w ɚ l s</i> (vowels)". This gives y = ɚ, x = v, and the spelled-out aʊ diphthong.</li>
<li>From there each new rune fell out of a single word: "initially" (u = ʃ confirmed), "inspired"/"speak"/"script" (w = p), "don't"/"course"/"because" (1 = o), "got"/"languages"/"congrats" (4 = g), "made"/"me" (3 = m), "whole-ass"/"have" (5 = h), "you're"/"you" (6 = j), "just" (7 = dʒ), "with" (z = θ), "realized" (2 = reduced vowel).</li>
</ol>
<h3>8.4 Dead ends</h3>
<ul class="small">
<li>Traditional rune values (Elder Futhark ᚱ = r, ᚾ = n, ᛊ = s, ᛏ = t, …) give unpronounceable strings ("D R ? R ? Z R A O N R H S…"). Apart from ᚾ = n, the OP gave the shapes new values.</li>
<li>Reading <b>o i</b> as the diphthong aɪ (the first guess from its frequency) was wrong. It is t + ʰ; the aɪ diphthong is <b>q s</b>.</li>
<li>Letter-level (spelling) models and homophonic phoneme models collapse into repeated vowels, so they say nothing.</li>
<li>"Liber Primus" (suggested in the thread): the OP denied any link, and the runes are not Cicada's Gematria Primus.</li>
</ul>
</section>

<section id="verify"><h2>9. Verification</h2>
<ul>
<li><b>Dictionary check:</b> I took each decoded word's CMUdict pronunciation, wrote it in the runes with the key (diphthongs split, optional flap), and compared it with what is on the page (ʰ marks ignored). Of 74 checkable words, <b>{nexact} match exactly and {nnear} are within one rune</b>. With 200 random relabelings of the runes the same test gives 0.04 exact (max 2) and 2.35 within one (max 13). (<a href="work/verify.py">work/verify.py</a>, <a href="results/word_check.json">results/word_check.json</a>)</li>
<li><b>Language-model score</b> (i-marks removed, splitIU model): final key −381.4; best key the annealer can find −365.1; shuffled-rune nulls −448 to −456. The true key is far above the nulls. It scores slightly below the annealer's optimum because the model doesn't know the writer's accent.</li>
<li><b>Self-consistency:</b> the text says the script has "ten vowels", and exactly ten vowel runes (b, s, e, j, q, m, 2, y, 1, g) occur in it. It says "twenty-six letters": 22 consonant runes occur, and tʃ and ʒ have no chance to appear in these words.</li>
<li><b>Thread echo:</b> the deleted side-puzzle author wrote "I fear I might have gotten a little too carried away", which echoes the decoded "I got carried away". That may be a coincidence, or a sign that someone had read it. Not counted as evidence.</li>
</ul>
<h3>The words that do not match the dictionary exactly</h3>
<p class="small">Almost all are accent features (pin/pen merger, raised i before ŋ, flaps, -ers = ɚ+r) or the writer's slips.</p>
<table style="max-width:760px"><tr><th>word</th><th>written (labels)</th><th>dictionary-encoded</th><th class="n">edits</th></tr>{wc_rows}</table>
</section>

<section id="side"><h2>10. Side puzzle in the thread: a hidden RSA reply</h2>
<p>Under the "Liber Primus" comment, deleted users ran their own mini-puzzle. The chain went like this. First came "Liber Primus? Now that's not a name I've heard in a long time." (2020-09-11 18:49 UTC), then a reply whose text is not preserved (19:09). Then came a reply (19:18) whose only visible text was <code>90952775100967</code>. On 2020-09-14 someone answered "5318008" (calculator for BOOBIES). The number's author replied: <i>"I'm glad someone at least replied to it, but I fear I might have gotten a little too carried away when making that cipher. Nevertheless, I hid something in my number using invisible characters, so you might want to check that out in case you're stuck solving it. It uses a cryptosystem which is very common nowadays."</i></p>
<ul>
<li>The comment carries 200 zero-width characters from the set U+200C, U+200D, U+202C, U+FEFF. This is the default 4-symbol alphabet of 330k's <a href="https://330k.github.io/misc_tools/unicode_steganography.html">Unicode Steganography with Zero-Width Characters</a> page (base-4 digits, 8 per character). They decode to <code>n=118735913353201,e=65537</code>, an RSA public key.</li>
<li>n = 3301<sup>4</sup> (3301 as in Cicada 3301), so φ(n) = 3301³·3300, d = 99006877351073, and 90952775100967<sup>d</sup> mod n = 80738479596900 = hex <code>496e64656564</code> = ASCII <b>"Indeed"</b>. That is a fitting answer to "now that's not a name I've heard in a long time".</li>
</ul>
<p class="small">Code: <a href="work/side_rsa.py">work/side_rsa.py</a>, output <a href="results/side_rsa.txt">results/side_rsa.txt</a>. The deleted accounts cannot be named.</p>
</section>

<section id="sources"><h2>11. Sources and credits</h2>
<ul>
<li>Post: <a href="https://www.reddit.com/r/codes/comments/iqlbfe/decipher_my_personal_runic_script/">reddit.com/r/codes/comments/iqlbfe</a>, image <a href="https://i.redd.it/79vkcjogqgm51.png">i.redd.it/79vkcjogqgm51.png</a>, both 2020-09-11 by <a href="https://www.reddit.com/user/TaxxieKab/">u/TaxxieKab</a>, who created the script and typed the transcript. The thread was read from the user's saved copy of the page (2026-12-25); all 9 comments were in it (<a href="src/reddit/thread_saved.json">src/reddit/thread_saved.json</a>). The Arctic Shift archive API returned only redirects that day. The single Wayback capture (2023-06-17) has no extra comments.</li>
<li>Comments: [deleted] ("This looks like Liber Primus", "Liber Primus? Now that's not a name…", the zero-width/RSA comment and its follow-up), [deleted] ("5318008"), u/AutoModerator (transcript reminder).</li>
<li>Decipherment of the runes and the RSA side puzzle: this report (2026-12-25). No solution had been posted in the thread.</li>
<li>Tools and data: <a href="https://github.com/cmusphinx/cmudict">CMU Pronouncing Dictionary</a>; Genius lyrics via Hugging Face <a href="https://huggingface.co/datasets/theelderemo/genius-lyrics-cleaned">theelderemo/genius-lyrics-cleaned</a> (used only for sound statistics; not stored here); 330k's <a href="https://330k.github.io/misc_tools/unicode_steganography.html">zero-width steganography tool</a> (character set confirmed from its script).</li>
<li>Files: <a href="work/">work/</a> (transcription, segmentation, solver, report builder), <a href="results/">results/</a> (key.json, decoding.json, plaintext.txt, word_check.json, solver_runs.txt), <a href="img/">img/</a>, <a href="src/">src/</a>.</li>
</ul>
</section>

<section id="open"><h2>12. Open questions</h2>
<ul>
<li><b>Rune 2</b> (X-shaped) occurs once, as the middle vowel of "realized" (r-i-?-l-aɪ-z-d). The best guess is a reduced vowel, distinct from the ə/ʌ rune m. It might also be ɔ or ʊ in the full system.</li>
<li><b>The four consonants not seen</b> (of "twenty-six letters"): tʃ and ʒ are near certain. The other two might be a glottal stop, a separate "hw", or a second r. The l-rune standing for r in "inspired" and "create" could hint at a second r-rune that looks like it.</li>
<li><b>Slips or accent?</b> "music in" is written m-w-u-z-ɪ-n: the w-rune instead of the very similar j-rune (single V vs nested double V), and no -ɪk. "languages" lacks -dʒɪ-, and "alphabet" lacks its e the first time. These look like haste.</li>
<li><b>"th →":</b> "if you're reading th →" writes only ð before the arrow. Perhaps the arrow stands for "is", or points at the reader.</li>
<li>The OP never posted a solution or confirmed one; the reading above rests on the internal checks in §9.</li>
</ul>
</section>
</main>
<footer>Report built by work/build_report.py · rune crops are from u/TaxxieKab's photo · 2026-12-25</footer>
"""

JS = r"""
const D = __DATA__;
const DICT_RAW = "__DICT__";
const PH = 'AA AE AH AO AW AY B CH D DH EH ER EY F G HH IH IY JH K L M N NG OW OY P R S SH T TH UH UW V W Y Z ZH'.split(' ');
const PUNCT = new Set(['.','//',':_','./','>']);
const seq = [].concat(...D.tok);
const lineOf = []; D.tok.forEach((l,li)=>l.forEach(()=>lineOf.push(li)));
const posIn = []; D.tok.forEach(l=>l.forEach((t,j)=>posIn.push(j)));
const wordOf = []; D.words.forEach((w,k)=>{for(let j=0;j<w.n;j++) wordOf[w.start+j]=k;});
function gsrc(t){return 'img/glyphs/'+(D.pn[t]||t)+'.png';}
function esc(s){return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
// ---- photo overlay
const svg = document.getElementById('psvg'); const NS='http://www.w3.org/2000/svg';
const rects = [], texts = [];
seq.forEach((t,i)=>{const b=D.box[lineOf[i]][posIn[i]];
  const r=document.createElementNS(NS,'rect'); r.setAttribute('x',b[0]); r.setAttribute('y',b[1]); r.setAttribute('width',b[2]-b[0]); r.setAttribute('height',b[3]-b[1]);
  r.dataset.i=i; svg.appendChild(r); rects.push(r);
  const tx=document.createElementNS(NS,'text'); tx.setAttribute('x',(b[0]+b[2])/2); tx.setAttribute('y',b[3]+20); tx.textContent=PUNCT.has(t)?'':(D.key[t]||t); svg.appendChild(tx); texts.push(tx);});
const photo=document.getElementById('photo');
photo.classList.add('nolab');
document.getElementById('cbBoxes').onchange=e=>photo.classList.toggle('boxes',e.target.checked);
document.getElementById('cbLab').onchange=e=>photo.classList.toggle('nolab',!e.target.checked);
// readout
const ro=document.getElementById('readout');
ro.innerHTML=D.words.map((w,k)=>(k&&!/^(\.|\.\/)$/.test(w.word)?' ':'')+'<span class="w" data-w="'+k+'">'+esc(w.word)+'</span>').join('');
const tks=[...document.querySelectorAll('.tk')]; const tkByI={}; tks.forEach(e=>tkByI[e.dataset.i]=e);
const rw=[...ro.querySelectorAll('.w')];
const detail=document.getElementById('detail');
function clearHL(){document.querySelectorAll('.hl').forEach(e=>e.classList.remove('hl'));}
function showTok(i){clearHL(); const t=seq[i], k=wordOf[i], w=D.words[k];
  for(let j=w.start;j<w.start+w.n;j++){rects[j].classList.add('hl'); if(tkByI[j]) tkByI[j].classList.add('hl');}
  rw[k].classList.add('hl');
  const lab=PUNCT.has(t)?t:t; const snd=PUNCT.has(t)?'(punctuation)':D.key[t];
  detail.innerHTML='<img src="'+gsrc(t)+'" style="height:70px"> <span class="big">'+esc(snd)+'</span> <span class="muted mono">label '+esc(lab)+' · line '+(lineOf[i]+1)+', mark '+(posIn[i]+1)+' · '+(D.cnt[t]||0)+'× in text</span>'+
   '<div style="margin-top:8px"><b>'+esc(w.word)+'</b> <span class="mono">/'+esc(w.ipa)+'/</span></div>'+(w.note?'<div class="small muted">'+esc(w.note)+'</div>':'');}
function showWord(k){showTok(D.words[k].start);}
rects.forEach(r=>{r.onmouseenter=()=>showTok(+r.dataset.i); r.onclick=()=>markSame(seq[+r.dataset.i]);});
tks.forEach(e=>{e.onmouseenter=()=>showTok(+e.dataset.i); e.onclick=()=>markSame(seq[+e.dataset.i]);});
rw.forEach(e=>e.onmouseenter=()=>showWord(+e.dataset.w));
function markSame(t){document.querySelectorAll('.same').forEach(e=>e.classList.remove('same'));
  seq.forEach((u,i)=>{if(u===t){rects[i].classList.add('same'); if(tkByI[i]) tkByI[i].classList.add('same');}});}
document.getElementById('clearSame').onclick=()=>document.querySelectorAll('.same').forEach(e=>e.classList.remove('same'));
document.querySelectorAll('tr[data-lab]').forEach(tr=>{tr.onmouseenter=()=>{markSame(tr.dataset.lab);}});
// ---- decoder
function tokenize(s){return s.match(/\/\/|:_|\.\/|[a-z0-9]|[.>]|\s+/g)||[];}
function runeRow(toks){return '<div class="rr">'+toks.map(t=>/^\s+$/.test(t)?'<span class="sp"></span>':
  (D.key[t]||PUNCT.has(t))?'<img src="'+gsrc(t)+'" style="height:34px" title="'+esc(t+' = '+(D.key[t]||t))+'">':'<span class="unk">'+esc(t)+'</span>').join('')+'</div>';}
const decIn=document.getElementById('decIn'), decOut=document.getElementById('decOut');
decIn.value=D.tok.map(l=>l.join('')).join('\n');
function doDec(){const toks=tokenize(decIn.value.toLowerCase());
  const ipa=toks.map(t=>/^\s+$/.test(t)?' ':PUNCT.has(t)?({'.':'. ','./':'. ','//':' — ',':_':' •_• ','>':' → '}[t]):(D.key[t]===undefined?'?':D.key[t])).join('');
  decOut.innerHTML='<div class="mono" style="font-size:15px;color:var(--accent);word-break:break-all">'+esc(ipa)+'</div>'+runeRow(toks.slice(0,600));}
decIn.oninput=doDec; doDec();
// ---- encoder
const DICT={}; DICT_RAW.split(';').forEach(e=>{const [w,p]=e.split(':'); DICT[w]=p;});
const CODE={}; PH.forEach((p,i)=>CODE[i<26?String.fromCharCode(65+i):String.fromCharCode(97+i-26)]=p);
function pron(w){const c=DICT[w]; if(!c) return null; const out=[]; for(let i=0;i<c.length;i++){const ch=c[i]; if(ch==='0'){out[out.length-1].u=true; continue;} out.push({p:CODE[ch],u:false});} return out;}
const A2L={AA:'q',AE:'j',AH:'m',AO:'1',AW:'jmv',AY:'qs',B:'n',D:'p',DH:'a',EH:'e',ER:'yf',EY:'es',F:'l',G:'4',HH:'5',IH:'b',IY:'s',JH:'7',K:'h',L:'k',M:'3',N:'r',NG:'t',OW:'1g',OY:'1s',P:'w',R:'f',S:'c',SH:'u',T:'o',TH:'z',UH:'g',UW:'g',V:'x',W:'v',Y:'6',Z:'d',CH:'?',ZH:'?'};
const VOW=new Set('AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split(' '));
function enc(){const flap=document.getElementById('cbFlap').checked; const ws=(document.getElementById('encIn').value.toLowerCase().match(/[a-z']+|[.,!?]/g)||[]);
  let html='<div class="rr">', labs=[];
  ws.forEach(w=>{ if(/^[.,!?]$/.test(w)){const t=w==='.'||w==='!'||w==='?'?'.':'//'; html+='<img src="'+gsrc(t)+'" style="height:34px">'; labs.push(t); return;}
    const pr=pron(w); if(!pr){html+='<span class="unk">['+esc(w)+']</span><span class="sp"></span>'; labs.push('['+w+']'); return;}
    let s=''; pr.forEach((x,i)=>{ if(flap && x.p==='T' && i>0 && i<pr.length-1 && (VOW.has(pr[i-1].p)||pr[i-1].p==='N'||pr[i-1].p==='R') && VOW.has(pr[i+1].p) && pr[i+1].u){s+='p';} else s+=A2L[x.p];});
    for(const t of s){ html+= t==='?'?'<span class="unk" title="tʃ/ʒ: rune unknown">?</span>':'<img src="'+gsrc(t)+'" style="height:34px" title="'+esc(t+' = '+D.key[t])+'">'; }
    html+='<span class="sp"></span>'; labs.push(s);});
  document.getElementById('encOut').innerHTML=html+'</div>';
  document.getElementById('encLab').textContent='labels: '+labs.join(' ');}
document.getElementById('encIn').oninput=enc; document.getElementById('cbFlap').onchange=enc; enc();
// ---- keyboard
const ORDER=['b','s','e','j','q','m','2','y','1','g','n','p','4','h','w','o','l','x','z','a','c','d','u','5','7','3','r','t','k','f','v','6','i'];
const kb=document.getElementById('kb'), kbOut=document.getElementById('kbOut'), kbIpa=document.getElementById('kbIpa'); let kbt=[];
ORDER.forEach(t=>{const b=document.createElement('button'); b.innerHTML='<img src="'+gsrc(t)+'" style="height:30px">'+esc(D.key[t]); b.onclick=()=>{kbt.push(t); kbRender();}; kb.appendChild(b);});
function kbRender(){kbOut.innerHTML=kbt.map(t=>t===' '?'<span class="sp"></span>':'<img src="'+gsrc(t)+'" style="height:34px">').join(''); kbIpa.textContent=kbt.map(t=>t===' '?' ':D.key[t]).join('')+'   ['+kbt.join('')+']';}
document.getElementById('kbClear').onclick=()=>{kbt=[];kbRender();};
document.getElementById('kbBack').onclick=()=>{kbt.pop();kbRender();};
document.getElementById('kbSpace').onclick=()=>{kbt.push(' ');kbRender();};
"""
JS = JS.replace('__DATA__', json.dumps(DATA, ensure_ascii=False)).replace('__DICT__', md)
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Decipher my personal runic script: u/TaxxieKab's phonetic rune alphabet (solved)</title>
<style>{CSS}</style></head><body>
{body}
<script>{JS}</script>
</body></html>"""
open('index.html', 'w').write(page)
print('index.html', len(page))
