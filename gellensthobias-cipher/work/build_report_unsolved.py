"""Build gellensthobias-cipher/index.html (analysis report; cipher not solved).
Inputs: work/transcription_v2.txt, work/scan2_main.txt, work/scan2_rest.txt, img/line_*.jpg"""
import re, html, collections, os
HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, 'work')

# ---------- transcription ----------
lines = []
for l in open(os.path.join(W, 'transcription_v2.txt'), encoding='utf-8'):
    m = re.match(r'^([TL]\d+):(.*)$', l.rstrip('\n'))
    if m: lines.append((m.group(1), m.group(2).strip()))
GLYPH = {  # code -> (display, description)
    'X': ('X', 'big cross'), 'h': ('M', 'tall double-peak with long right leg'), 'k': ('ʀ', 'tall stem with knot/foot'),
    'W': ('Ω', 'omega with feet'), 'T': ('Ɪ', 'I-beam: top bar, stem, curled foot'), 'P': ('Π', 'box'),
    'K': ('≺', 'open angle'), 'd': ('∂', 'loop + ascender'), 'a': ('ɑ', 'loop (x-height)'), 'e': ('e', 'e-loop'),
    'o': ('o', 'closed o'), 'x': ('x', 'cursive x (ɔc)'), 'i': ('ι', 'short stroke (lone word ×3)'),
    'L': ('λ', 'pointed tall hump'), 'b': ('6', 'loop with tall back'), 'G': ('Γ', 'gamma'), 'J': ('J', 'long J'),
    'Z': ('Ӿ', 'stem with two crossbars (title only)'), 'n': ('∩', 'hump — ambiguous with connectors'),
    'u': ('∪', 'cup — ambiguous with connectors'), 'r': ('ɾ', 'small hook — ambiguous with connectors'),
    'c': ('ɔ', 'reversed c'), 'm': ('ɱ', 'hump with tail'), 'y': ('ɣ', 'rare'), '(': ('(', 'final curl (L21)'),
}
def render(body):
    out = []
    for w in body.split():
        if w in '|,-':
            out.append({'|': '|', ',': ',', '-': '—'}[w]); continue
        s = ''
        for g in re.findall(r"[A-Za-z(]['_-]*", w):
            ch = GLYPH.get(g[0], (g[0], ''))[0]
            if "'" in g: ch += '̇'
            if '-' in g: ch += '̄'
            if '_' in g: ch += '̲'
            s += ch
        out.append(s)
    return ' '.join(out)
counts = collections.Counter()
for _, body in lines:
    for w in body.split():
        if w in '|,-': continue
        for g in re.findall(r"[A-Za-z(]['_-]*", w): counts[g[0]] += 1
N = sum(counts.values())

# ---------- scans ----------
def readscan(p):
    rows = []
    if not os.path.exists(p): return rows
    for l in open(p, encoding='utf-8'):
        m = re.match(r'^(\S+)\s+solve=(-?[\d.]+) ctrl=(-?[\d.]+) diff=(-?[\d.]+)', l)
        if m: rows.append((m.group(1), float(m.group(2)), float(m.group(3)), float(m.group(4))))
    return rows
NAMES = {'en_big': 'English', 'en': 'English (Wikipedia)', 'de_big': 'German', 'de': 'German (Wikipedia)', 'es': 'Spanish',
         'pt': 'Portuguese', 'it': 'Italian', 'fr': 'French', 'nl': 'Dutch', 'pl': 'Polish', 'ru': 'Russian', 'uk': 'Ukrainian',
         'be': 'Belarusian', 'bg': 'Bulgarian', 'mk': 'Macedonian', 'sr': 'Serbian', 'hr': 'Croatian', 'sl': 'Slovene',
         'sk': 'Slovak', 'cs': 'Czech', 'lt': 'Lithuanian', 'lv': 'Latvian', 'el': 'Greek', 'fi': 'Finnish', 'hu': 'Hungarian',
         'tr': 'Turkish', 'ro': 'Romanian', 'sv': 'Swedish', 'da': 'Danish', 'no': 'Norwegian'}
scan = sorted(readscan(os.path.join(W, 'scan2_main.txt')) + readscan(os.path.join(W, 'scan2_rest.txt')), key=lambda r: -r[3])
best = scan[0][3] if scan else 1

eq = readscan(os.path.join(W, 'scan2_equal.txt'))
EQN = {'en380': 'English', 'el': 'Greek', 'de380': 'German', 'sk': 'Slovak'}
equal_block = ''
if eq:
    equal_block = ('<p><b>Same-size check</b> (each corpus cut to about 380 KB, 10 restarts): '
                   + ', '.join(f'{EQN.get(r[0], r[0])} {r[3]:.3f}' for r in sorted(eq, key=lambda r: -r[3])) + '.</p>')

def esc(s): return html.escape(s)
rows_tx = []
for nm, body in lines:
    lab = {'T1': 'Title 1', 'T2': 'Title 2'}.get(nm, 'Line ' + str(int(nm[1:])) if nm.startswith('L') else nm)
    rows_tx.append(f'<div class="ln"><div class="lab">{lab}</div><img src="img/line_{nm}.jpg" alt="{lab}">'
                   f'<div class="tx">{esc(render(body))}</div><div class="code">{esc(body)}</div></div>')
rows_gl = ''.join(f'<tr><td class="g">{esc(GLYPH.get(c, (c, ""))[0])}</td><td><code>{esc(c)}</code></td>'
                  f'<td>{esc(GLYPH.get(c, ("", ""))[1])}</td><td class="n">{v}</td><td class="n">{100*v/N:.1f}%</td></tr>'
                  for c, v in counts.most_common())
rows_sc = ''.join(f'<tr><td>{esc(NAMES.get(r[0], r[0]))}</td><td class="n">{r[1]:.3f}</td><td class="n">{r[2]:.3f}</td>'
                  f'<td class="n"><b>{r[3]:.3f}</b></td><td><span class="bar" style="width:{max(2, int(160*r[3]/best))}px"></span></td></tr>'
                  for r in scan)

page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>gellensthobias notebook cipher — analysis (unsolved)</title>
<style>
:root{{--ink:#1d2330;--mut:#5b6472;--line:#d9dde4;--bg:#fbfbfa;--acc:#2f5d8a;--warn:#8a5a00}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}}
main{{max-width:1000px;margin:0 auto;padding:28px 20px 60px}}
h1{{font-size:1.7rem;margin:.2em 0}} h2{{font-size:1.25rem;margin:2em 0 .6em;border-bottom:1px solid var(--line);padding-bottom:.25em}}
.status{{display:inline-block;background:#fff4dc;color:var(--warn);border:1px solid #f0d59a;border-radius:6px;padding:2px 10px;font-weight:600}}
.src{{color:var(--mut);font-size:.93rem}} a{{color:var(--acc)}}
.grid{{display:grid;grid-template-columns:330px 1fr;gap:22px;align-items:start}}
.grid img{{width:100%;border:1px solid var(--line);border-radius:6px}}
@media(max-width:760px){{.grid{{grid-template-columns:1fr}}}}
.ln{{border:1px solid var(--line);border-radius:6px;background:#fff;margin:10px 0;padding:8px 10px}}
.ln img{{width:100%;display:block}} .lab{{font-size:.8rem;color:var(--mut)}}
.tx{{font-size:1.25rem;letter-spacing:.04em;margin-top:4px}} .code{{font-family:ui-monospace,Menlo,monospace;font-size:.8rem;color:var(--mut)}}
table{{border-collapse:collapse;width:100%;font-size:.93rem;background:#fff}} td,th{{border-bottom:1px solid var(--line);padding:4px 8px;text-align:left}}
td.n{{text-align:right;font-variant-numeric:tabular-nums}} td.g{{font-size:1.3rem;text-align:center}}
.bar{{display:inline-block;height:10px;background:var(--acc);border-radius:2px}}
.note{{background:#fff;border-left:4px solid var(--acc);padding:8px 14px;margin:12px 0}}
li{{margin:.3em 0}}
</style></head><body><main>
<h1>Handwritten notebook cipher (u/gellensthobias)</h1>
<p><span class="status">Not solved — analysis report</span></p>
<p class="src">Source: “Deciphering this is probs fairly easy for…”, posted by u/gellensthobias to
<a href="https://www.reddit.com/r/Cipher/comments/1y6epwc/deciphering_this_is_probs_fairly_easy_for/">r/Cipher</a> and
<a href="https://www.reddit.com/r/secretCodes/comments/1y6epmo/deciphering_this_is_probs_fairly_easy_for/">r/secretCodes</a>.
Both threads were unreachable from this environment, so neither the post text nor any comments or hints were used.</p>

<div class="grid">
<a href="original.png"><img src="img/page_small.jpg" alt="Original photo of the notebook page"></a>
<div>
<h2 style="margin-top:0">Summary</h2>
<p>One page of squared notebook paper, in pencil: a two-line title and 21 body lines, written in a connected,
Latin-cursive-like hand with an invented letter set (Ω, Π, Ɪ, ≺, a knotted ʀ, a big X, a tall M, ∂, and so on).
It also has marks above and below some letters (bars, dots, acute strokes), full stops written as “|”, and one comma.</p>
<p>The text behaves like natural language, which is consistent with a simple letter-for-letter alphabet. I tested 25 languages.
None stands out decisively. With equal-size corpora, Greek scores slightly highest and English sits mid-pack, but no language produces readable text. The bottleneck is the transcription: in this cursive, hump, cup and hook shapes are hard to tell
apart from the strokes that join letters. A solver calibration (below) shows that this amount of segmentation noise is
enough to hide the plaintext even from a solver that cracks a clean cipher of the same length instantly.</p>
</div></div>

<h2>Draft transcription (v2)</h2>
<p>Each line strip comes from the photo (straightened slightly for the tilted lower lines), with my glyph-by-glyph reading underneath.
Word gaps are as written. The hump, cup and hook shapes (∩ ∪ ɾ) and the loop shapes (ɑ / ∂ / o) are the least certain.
Some of them are probably connecting strokes rather than letters.</p>
{''.join(rows_tx)}

<h2>Glyph inventory</h2>
<p>{N} glyphs in {len(counts)} working classes (marks above and below letters not counted separately).</p>
<table><tr><th>glyph</th><th>code</th><th>description</th><th>count</th><th>share</th></tr>{rows_gl}</table>

<h2>What the text does look like</h2>
<ul>
<li><b>Language-like statistics.</b> Index of coincidence 0.064 (English is about 0.066–0.073; random over 25 symbols is 0.04).
Bigram repetition is 11σ above a glyph-shuffled control. This is not random scribble.</li>
<li><b>Repeated words, written the same way each time:</b> ɔ∩∪ʀX ×3 (lines 6, 11, 15), ʀXuⲒ ×2 (lines 1, 5) plus ʀXuΩ̄ (line 2),
ʀXM ×3 (title, lines 2 and 13), and a one-letter word ι ×3 (lines 4, 13 and 18, the last right after a comma).</li>
<li><b>Strong positional habits.</b> M ends a word in 15 of its 25 occurrences; Ɪ ends a word in 8 of 13; X (22×) is word-initial 8 times
and follows ʀ 10 times and Ɪ 3 times — only once anything else. If this is English, that pattern fits <i>e</i> (word-final), <i>s</i> (plural) and <i>h</i> (after t/s).</li>
<li><b>One hypothesis, English:</b> the most consistent English reading of the anchors is ʀXM = “the”, ʀXuⲒ = “this”, lone ι = “I”, line 18 opens
“XM∂M ,” = “here,”, and line 13 ends “ι X∩ɾM ʀXM” = “I h??e the” (have / hope?). The title’s second line reads
“… | the h?·est”. These are suggestive, not proven: the same key does not produce consistent words elsewhere
(e.g. line 6 ends “XnΩ ʀΩ”, which has no good English fit with ʀ = t).
The shapes also suggest a Greek-influenced design (Ω, Π, Γ, λ, ι; X ≈ χ, ∂ ≈ δ, ʀ ≈ κ, Ɪ ≈ cursive τ; accent strokes above letters).
A Greek-model solve maps the lone ι to η, the common one-letter article, but the other words it produces are not Greek.</li>
<li><b>Optional bars.</b> The same word ɔ∩∪ʀX carries a bar over ʀ once and not the other two times. So the bars look like
a writing habit rather than separate letters, much like the optional bars over т and under ш in Russian handwriting.</li>
</ul>

<h2>Language scan (robust solver)</h2>
<p>For each language, a smoothed 4-gram model drives a simulated-annealing substitution solver (8–10 restarts).
It solves the real transcription and a glyph-shuffled control of the same shape. The <b>gap</b> (log-probability per glyph, solve minus control)
measures how much better the real text fits that language than shuffled glyphs do. None of these runs produced readable text.
The gaps are also sensitive to corpus size: English with a large corpus (545 KB) gives 0.33, but with a smaller Wikipedia corpus only 0.17.
So the ranking below is only a weak signal.</p>
<table><tr><th>language</th><th>solve</th><th>control</th><th>gap</th><th></th></tr>{rows_sc}</table>
{equal_block}
<div class="note"><b>Calibration.</b> On a planted English cipher of the same length, this solver reads the text back perfectly when the
transcription is clean. It stays readable up to about 10% wrong glyphs + 10% inserted strokes + 5% dropped glyphs, and fails above about 15/15/7%.
The draft transcription scores like the failing range, so I estimate its segmentation error at above 25%.</div>

<h2>Ruled out or tested</h2>
<ul>
<li>Ordinary handwriting in disguise: the page rotated 180°, mirrored, or flipped vertically does not read as Latin, Cyrillic or Greek cursive.</li>
<li>Kurrent / Sütterlin (old German script): compared against reference charts. The shapes don’t match: this hand is upright and rounded,
and Ω, Π, X, ≺ and Ɪ have no Kurrent equivalents. A German-model solve produces no German words.</li>
<li>Reversed letters in each word, reversed whole text, ignoring word gaps: all fit worse than normal reading order.</li>
<li>Latin-looking letters (a, e, o, n, u, r, i, x) kept at face value with only the symbols substituted: gibberish.</li>
<li>Treating any single ambiguous class as connector strokes (deleting it), or merging look-alike loop/hook classes: none beat the base transcription.</li>
<li>Latent split (each ambiguous occurrence may be one of two letters, or a connector): the gain over the control dropped to 0.11, so this only fits noise.</li>
<li>Homophonic key (several glyphs for one letter, e.g. final forms) with English anchors pinned: no consistent text.</li>
</ul>

<h2>What would most likely crack it</h2>
<ul>
<li><b>The thread itself:</b> comments, or a hint from the poster (language, or whether letters have final forms).</li>
<li><b>A sharper or closer photo of lines 1–12.</b> These are lighter and more ambiguous than the darker lines 15–21.</li>
<li><b>A clean re-segmentation of the hump/cup/hook strokes</b>, done word by word against the repeated words
(ɔ∩∪ʀX, ʀXuⲒ, ʀXM), then re-running the solver. Once the noise is under about 20%, the calibration says the solver should read it.</li>
</ul>
<p class="src">Working files: <code>work/</code> (transcriptions, solvers <code>fastlm.py</code>, <code>scan2.py</code>, <code>variants.py</code>,
<code>latent.py</code>, noise calibration <code>noisy2.py</code>). Built by <code>build_report.py</code>.</p>
</main></body></html>'''
open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8').write(page)
print('wrote index.html', len(page), 'bytes;', len(scan), 'languages')
