"""Build ../index.html from results/*.json (glyph boxes, stats, solver scores, image checks)."""
import json, os, html
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda f: json.load(open(os.path.join(HERE, 'results', f)))
gl = R('glyphs.json'); st = R('stats.json'); ru = R('rules.json'); fo = R('forensics.json'); sv = R('solver_scores.json')

META = {  # class id: (display, description)
    'GT': ('>', 'chevron / greater-than'), 'C': ('C', 'round C'), 'LB': ('⊏', 'square C'),
    'RB': ('⊐', 'square reversed C'), 'RBD': ('∋', 'square reversed C with a dot inside'),
    'EREV': ('Ǝ', 'reversed E / squared 3'), 'TRI': ('△', 'triangle'), 'TRID': ('◬', 'triangle with dot'),
    'TRIF': ('▲', 'filled triangle'), 'ATRI': ('Ⱥ', 'tall triangle with crossbar'), 'AARR': ('⍋', 'A with arrowhead top'),
    'AARCH': ('Ⴄ', 'A with inner arch'), 'LAM': ('Λ', 'lambda / caret'), 'LAMF': ('ᐱ', 'lambda with dotted feet'),
    'LAMDD': ('ʌ≐', 'caret joined to dash-and-dots'), 'SQ': ('□', 'square'), 'SQD': ('⊡', 'square with dot'),
    'SQX': ('⊠', 'square with X'), 'SQF': ('■', 'filled square / block'), 'SQH': ('◩', 'half-filled square'),
    'POST': ('♀', 'box or circle on a post with a foot to the right'), 'PAR2': ('‖', 'double bar'),
    'PAR3': ('⫴', 'triple bar'), 'BAR': ('|', 'single bar'), 'DOT': ('·', 'dot'),
    'DD': ('≐', 'dash with three dots above'), 'OBAR': ('⟜', 'circle with tail'), 'SEVN': ('ℷ', '7 with zigzag tail'),
    'SEV7': ('ㄱ', 'plain 7 / gamma-hook'), 'JJ': ('Ɉ', 'J with top bar'), 'JBOX': ('ᒍ▫', 'J with square flag'),
    'DN': ('↓', 'down arrow'), 'UP': ('↑', 'up arrow'), 'HARP': ('⥮', 'up/down harpoon'), 'INF': ('∞', 'infinity / figure 8 on its side'),
    'MBAR': ('m̄', 'pointed m with overbar'), 'MZ': ('ʍ', 'pointed cursive m'), 'MV': ('ʌʌ', 'double peak (M without stems)'),
    'MR': ('m', 'round m'), 'MBOLD': ('Ⅿ', 'heavy M'), 'PIM': ('ᗰ', 'square-shouldered m (Π with middle leg)'),
    'PI2': ('Π', 'capital pi'), 'PI': ('π', 'small pi'), 'PIH': ('ҭ', 'pi with hooked leg'), 'DE': ('Д', 'Д-like box with feet'),
    'SL': ('/', 'slash'), 'BSL': ('\\', 'backslash'), 'GAM': ('Γ', 'gamma / corner'), 'HCIRC': ('◐', 'half-filled circle'),
    'THETA': ('⊖', 'circle with bar / half-filled'), 'O': ('○', 'circle'), 'ODOT': ('⊙', 'circle with dot'),
    'EYE': ('◉', 'eye (oval with inner circle)'), 'BULL': ('◎', 'bullseye'), 'OCURL': ('ʘ', 'circle with inner curl'),
    'OSL': ('ø', 'circle with slash'), 'SIG': ('ơ', 'circle with hook'), 'FISH': ('∝', 'fish / sideways alpha'),
    'FDOT': ('●', 'filled circle'), 'FDOTI': ('ⓘ', 'filled circle with i mark'), 'FDOTT': ('♩', 'filled circle with tail'),
    'F': ('F', 'F'), 'F4': ('Ғ', 'F with looped 4-like stem'), 'FT': ('₣', 'F with crossed stem'), 'FP': ('₱', 'P with bar'),
    'PLUS': ('+', 'plus'), 'OTH': ('ᛟ', 'othala-like loop with crossed legs'), 'LOOP': ('ℓ', 'big loop with curled tail'),
    'CHI': ('χ', 'chi with flag'), 'HH': ('╫', 'two hooked bars (⊣⊢)'), 'CL': ('ᑕl', 'C joined to a bar'),
    'NREV': ('И', 'reversed N'), 'NFLAG': ('ɲ', 'n with a flag on its right leg'), 'NI': ('ni', 'cursive "ni"'),
    'YR': ('ᛦ', 'inverted psi / yr rune'), 'PSI': ('Ψ', 'psi'), 'MAG': ('⚲', 'magnifier (circle with tail)'),
    'KI': ('己', 'hooked cross with three arms'), 'HEART': ('♡', 'heart'), 'STAR': ('★', 'filled star'),
    'E3': ('ξ', 'triple-bump 3'), 'SS': ('ϟϟ', 'double lightning stroke'), 'B13': ('ß', '"/3" or ß-like'),
    'THREE': ('3', 'digit 3'), 'DIAM': ('◇', 'diamond'), 'DIAMF': ('◆', 'filled diamond'), 'DAG': ('ᛞ', 'bow-tie (dagaz-like)'),
    'ODIA': ('ö', 'o with two dots'), 'TIL': ('∿', 'tilde / wave'), 'TILH': ('↝', 'wave with hook'), 'W': ('W', 'pointed W'),
    'WR': ('ɯ', 'rounded w'), 'EQW': ('≊', 'wave over equals'), 'YA': ('Я', 'reversed R'), 'U': ('U', 'U'), 'E': ('E', 'E'),
    'CROSSO': ('⌖', 'circle on a cross'), 'V': ('V', 'V'), 'SQRT': ('√', 'open triangle with flag (√-like)'),
    'ALPHA': ('α', 'alpha'), 'TWO': ('2', 'digit 2'), 'EIGHT': ('8', 'digit 8'), 'G8': ('Ꮾ', '8 with inner loop'),
    'AMP': ('&', 'ampersand'), 'AT': ('@', 'at sign'), 'DASH': ('−', 'short dash'), 'RPAR': (')', 'closing bracket'),
    'COLON': (':', 'colon'), 'HBAR': ('ħ', 'h with crossbar'), 'H': ('h', 'h'), 'ETA': ('η', 'eta'), 'ZBAR': ('Ƶ', 'Z with bar'),
    'ONE': ('1', 'flagged 1'), 'ZL': ('Ꝫ', 'looped Z / 2'), 'ZT': ('Ꮓ', 'Z with curled tail'), 'Z3': ('ʓ', '3 with curled tail'),
    'PQ': ('Ձ', 'looped 2 with stroke'), 'Z7': ('ℨ', '7 with crossbar and curl'), 'HCUR': ('ℋ', 'cursive H'),
    'CURLY': ('ʆ', 'S-curve with hooks'),
}

seq = []
for ln, v in gl.items():
    for i, (lab, b) in enumerate(v):
        seq.append({'ln': ln, 'i': i + 1, 'c': lab, 'b': b})
missing = sorted(set(g['c'] for g in seq) - set(META))
assert not missing, missing
cnt = Counter(g['c'] for g in seq)
cb = Counter(g['c'] for g in seq if g['ln'][0] == 'B'); ck = Counter(g['c'] for g in seq if g['ln'][0] == 'K')
order = sorted(cnt, key=lambda k: (-cnt[k], k))

# plain transcription files
with open(os.path.join(HERE, 'results', 'transcription_ids.txt'), 'w') as f, \
        open(os.path.join(HERE, 'results', 'transcription_unicode.txt'), 'w') as g:
    f.write('# class IDs per line; B = blue block, K = black block. Class table in index.html\n')
    g.write('# approximate Unicode look-alikes, one glyph per space-separated token\n')
    for ln, v in gl.items():
        f.write(f'{ln}: ' + ' '.join(x[0] for x in v) + '\n')
        g.write(f'{ln}: ' + ' '.join(META[x[0]][0] for x in v) + '\n')

E = html.escape
def crop(b, h=30, extra=''):
    x0, y0, x1, y1 = b; pad = 2; x0 -= pad; y0 -= pad; x1 += pad; y1 += pad
    s = min(h / (y1 - y0), 1.6)
    return (f'<span class="g" {extra} style="width:{(x1 - x0) * s:.1f}px;height:{(y1 - y0) * s:.1f}px;'
            f'background-size:{1024 * s:.1f}px {1536 * s:.1f}px;background-position:{-x0 * s:.1f}px {-y0 * s:.1f}px"></span>')

def p(x): return f'{x:.4f}'.rstrip('0').rstrip('.') if isinstance(x, float) else str(x)

# ---------- sections ----------
fine, coarse = st['basic_fine'], st['basic_coarse']
bb = st['blue_black']; rep = st['repeats_fine']; eh = st['english_homophonic_controls']
nb = sum(len(v) for k, v in gl.items() if k[0] == 'B'); nk = len(seq) - nb

classrows = []
for k in order:
    first = next(g for g in seq if g['c'] == k)
    classrows.append(f'<tr data-c="{k}" class="crow"><td>{crop(first["b"], 34)}</td><td class="mono">{k}</td>'
                     f'<td class="uni">{E(META[k][0])}</td><td class="n">{cnt[k]}</td><td class="n">{cb[k]}</td><td class="n">{ck[k]}</td>'
                     f'<td class="small">{E(META[k][1])}</td></tr>')

translines = []
for ln, v in gl.items():
    cells = []
    for i, (lab, b) in enumerate(v):
        cells.append(f'<span class="tc" data-c="{lab}" data-k="{ln}.{i + 1}">{crop(b, 30)}<i>{E(META[lab][0])}</i><b>{lab}</b></span>')
    translines.append(f'<div class="tl"><span class="lnl">{ln}</span>{"".join(cells)}</div>')

def reprow(n):
    r = rep[str(n)]
    eng = eh.get(str(n), {'mean': float('nan'), 'sd': 0})
    return (f'<tr><td>{n}-grams</td><td class="n">{r["observed"]}</td><td class="n">{r["null_mean"]} ± {r["null_sd"]}</td>'
            f'<td class="n">{r["p_ge"]:.4f}</td><td class="n">{eng["mean"] if n < 5 else "–"}{(" ± " + str(eng["sd"])) if n < 5 else ""}</td></tr>')

longest = st['longest_repeats'][0]
langs = ['en', 'german', 'french', 'spanish', 'italian', 'dutch', 'portuguese', 'swedish', 'danish', 'finnish']
lname = {'en': 'English (Reddit 5-grams)', 'german': 'German', 'french': 'French', 'spanish': 'Spanish', 'italian': 'Italian',
         'dutch': 'Dutch', 'portuguese': 'Portuguese', 'swedish': 'Swedish', 'danish': 'Danish', 'finnish': 'Finnish'}
solrows = []
for l in langs:
    d = sv[l]; sh = [v for k, v in d.items() if k.startswith('shuf')]; m = sum(sh) / len(sh)
    solrows.append(f'<tr><td>{lname[l]}</td><td class="n">{d["real"]:.0f}</td><td class="n">{d["real_rev"]:.0f}</td>'
                   f'<td class="n">{d["real"] - d["real_rev"]:+.0f}</td><td class="n">{m:.0f} (n={len(sh)})</td><td class="n">{d["real"] - m:+.0f}</td></tr>')
en = sv['en']

# rule spacing chart (inline SVG)
spc = ru['spacing']; W, H0 = 640, 170; bw = W / len(spc)
lo, hi = 40, 55
bars = []
for i, v in enumerate(spc):
    h = (v - lo) / (hi - lo) * (H0 - 30)
    bars.append(f'<rect x="{i * bw + 2:.1f}" y="{H0 - 18 - h:.1f}" width="{bw - 4:.1f}" height="{h:.1f}" fill="#60a5fa"><title>gap {i + 1}: {v} px</title></rect>')
mean_y = H0 - 18 - (ru['spacing_mean'] - lo) / (hi - lo) * (H0 - 30)
svg = (f'<svg width="{W}" height="{H0}" style="background:#fff;border:1px solid #d5dae3;border-radius:6px">'
       + ''.join(bars) +
       f'<line x1="0" x2="{W}" y1="{mean_y:.1f}" y2="{mean_y:.1f}" stroke="#b91c1c" stroke-dasharray="4 3"/>'
       f'<text x="4" y="12" font-size="11" fill="#4a5363">spacing between consecutive ruled lines, px (axis from {lo} to {hi}); dashed = mean {ru["spacing_mean"]}</text>'
       f'<text x="4" y="{H0 - 4}" font-size="11" fill="#4a5363">top of page → bottom (30 gaps)</text></svg>')

data_js = json.dumps({'g': [[g['ln'], g['i'], g['c'], g['b']] for g in seq],
                      'meta': {k: META[k] for k in cnt}, 'cnt': cnt, 'order': order,
                      'reps': [{'n': len(x['gram'].split()), 'gram': x['gram'], 'pos': x['positions']} for x in st['longest_repeats']]},
                     ensure_ascii=False)
# all repeats n>=3 for the highlighter
seqc = [g['c'] for g in seq]
reps3 = []
for n in (6, 4, 3):
    d = defaultdict(list)
    for i in range(len(seqc) - n + 1):
        if i < nb < i + n: continue
        d[tuple(seqc[i:i + n])].append(i)
    for k, v in d.items():
        if len(v) > 1:
            # skip sub-grams of an already listed longer repeat
            if any(all(any(q <= pp and pp + n <= q + r['n'] for q in r['pos']) for pp in v) for r in reps3): continue
            reps3.append({'n': n, 'gram': ' '.join(k), 'pos': v})
data_js = data_js[:-1] + ',"reps3":' + json.dumps(reps3) + '}'
where = lambda i: f'{seq[i]["ln"]}.{seq[i]["i"]}'

URL = 'https://www.reddit.com/r/codes/comments/1yv09ev/could_someone_please_decipher_what_is_written_here/'
page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hidden note from an old agriculture book: two-ink glyph page (unsolved)</title>
<style>
body{{font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;max-width:1180px;margin:0 auto;padding:18px 22px 60px;color:#1d2430;line-height:1.5;background:#fbfbfd}}
h1{{font-size:1.55em;margin:.2em 0}}h2{{border-bottom:2px solid #d8dde6;padding-bottom:4px;margin-top:2em}}h3{{margin-bottom:.3em}}
.mono{{font-family:"SF Mono",Menlo,Consolas,monospace}}.small{{font-size:.86em;color:#4a5363}}
table{{border-collapse:collapse;margin:8px 0 16px;font-size:.92em}}td,th{{border:1px solid #d5dae3;padding:4px 7px;vertical-align:middle}}th{{background:#eef1f6}}
td.n{{text-align:right;font-family:"SF Mono",Menlo,monospace}} td.uni{{font-size:1.25em;text-align:center}}
.verdict{{background:#fff4e5;border:1px solid #f0c27a;border-radius:8px;padding:12px 16px}}
.toc{{background:#f1f4f9;border-radius:8px;padding:10px 16px}}.toc a{{margin-right:14px;white-space:nowrap}}
.post{{border-left:3px solid #c9d2e0;padding:4px 10px;margin:8px 0;background:#fff}}
.bad{{color:#b91c1c;font-weight:600}}.ok{{color:#047857;font-weight:600}}
.g{{display:inline-block;background-image:url(images/original.png);background-repeat:no-repeat;vertical-align:middle}}
#viz{{position:relative;width:100%;max-width:1024px;border:1px solid #d5dae3;border-radius:6px;overflow:hidden}}
#viz img{{width:100%;display:block}}
#viz .bx{{position:absolute;border:1px solid rgba(220,38,38,.0);box-sizing:border-box;cursor:pointer}}
#viz.showb .bx{{border-color:rgba(220,38,38,.35)}}
#viz .bx.hl{{background:rgba(250,204,21,.38);border:2px solid #d97706}}
#viz .bx.rp{{background:rgba(34,197,94,.32);border:2px solid #15803d}}
#viz .bx.pin{{background:rgba(244,63,94,.35);border:2px solid #be123c}}
#hoverinfo{{min-height:1.5em;font-family:"SF Mono",Menlo,monospace;font-size:.9em;background:#f1f4f9;padding:4px 8px;border-radius:5px;margin:6px 0}}
.ctrl label{{margin-right:14px;white-space:nowrap}} .ctrl select{{max-width:420px}}
.tl{{display:flex;flex-wrap:wrap;align-items:flex-end;gap:2px;margin:4px 0 10px;padding:4px;background:#fff;border:1px solid #e3e7ee;border-radius:6px}}
.lnl{{font-family:"SF Mono",Menlo,monospace;font-weight:700;color:#be123c;width:34px}}
.tc{{display:inline-flex;flex-direction:column;align-items:center;padding:1px 2px;border-radius:4px;cursor:pointer}}
.tc i{{font-style:normal;font-size:12px;line-height:1.1}} .tc b{{font-size:8.5px;font-weight:400;color:#6b7280;font-family:"SF Mono",Menlo,monospace}}
.tc.hl{{background:#fde68a}} .tc.rp{{background:#bbf7d0}}
tr.crow{{cursor:pointer}} tr.crow.hl{{background:#fef3c7}}
#keytab{{display:flex;flex-wrap:wrap;gap:4px}} #keytab label{{display:inline-flex;align-items:center;gap:3px;border:1px solid #e3e7ee;border-radius:5px;padding:2px 4px;background:#fff;font-size:11px}}
#keytab input{{width:26px;font-family:"SF Mono",Menlo,monospace;text-align:center}}
.out{{background:#fff;border:1px solid #d5dae3;border-radius:6px;padding:8px;font-family:"SF Mono",Menlo,monospace;white-space:pre-wrap;word-break:break-all;min-height:1.5em;font-size:.9em}}
textarea{{width:100%;font-family:"SF Mono",Menlo,monospace;font-size:13px;box-sizing:border-box}}
#encout{{background:#fff;border:1px solid #d5dae3;border-radius:6px;padding:8px;min-height:40px;line-height:2.1}}
.q{{display:inline-block;width:14px;color:#b91c1c;text-align:center}}
</style></head><body>
<h1>Hidden note from an old agriculture book: two-ink glyph page <span class="bad">(unsolved)</span></h1>
<div class="small">r/codes post <a href="{URL}">1yv09ev</a> by u/BodybuilderThink8601 (December 2026). Analysis 2026-12-27.</div>

<div class="toc"><b>Contents:</b>
<a href="#result">Result</a><a href="#source">Source</a><a href="#viz-sec">Visualizer</a><a href="#trans">Transcription</a><a href="#classes">Glyph classes</a><a href="#stats">Statistics</a><a href="#solver">Solver tests</a><a href="#image">Is the image a photo?</a><a href="#workbench">Decoder / encoder</a><a href="#next">What would help</a><a href="#files">Files</a>
</div>

<h2 id="result">Result</h2>
<div class="verdict">
<b>UNSOLVED, and probably not a real cipher.</b> I transcribed all {len(seq)} glyphs ({nb} in blue ink, {nk} in black). Nothing reads as a message in any language or cipher system I tested. Four findings point the same way:
<ol>
<li><b>The picture shows strong signs of being AI-generated, or of being an AI redraw of a real photo.</b> The file is exactly 1024×1536 pixels, a standard portrait output size of OpenAI's image generator. The ruled lines are straight to within {ru['median_within_rule_y_range_px']} px across the whole page, yet the gaps between them jump between {ru['spacing_min']} and {ru['spacing_max']} px with no smooth trend. A printed sheet, whether scanned or photographed, can't look like that. The lighting is perfectly flat, and the paper shows no edges, folds, glue marks or ageing, although the post says the sheet was glued inside an old book. <a href="#image">Details.</a></li>
<li><b>Too many different symbols for an alphabet.</b> I count about {fine['types']} distinct shapes ({coarse['types']} after merging obvious variants), and {fine['singletons']} of them occur only once. They are a grab-bag of keyboard signs, Latin and Cyrillic letters, digits, runes, ♡, ★, @ and &amp;. That is far more than any alphabet, so a simple substitution cipher is ruled out.</li>
<li><b>The glyph order has "motifs" but no language.</b> Short runs repeat more often than chance ({rep['2']['observed']} repeated pairs against {rep['2']['null_mean']} expected; one 6-glyph run appears in both inks). The same glyph almost never comes back within two places ({st['near_repeats_d2']['observed']} times against {st['near_repeats_d2']['null_mean']} expected). That pattern is typical of generated or doodled "code-like" writing. English enciphered with the same number of symbols gives only about {eh['2']['mean']} repeated pairs.</li>
<li><b>A strong homophonic solver finds nothing in 10 languages.</b> It solves English controls of exactly this size and symbol count at 99.7% in about a second. On the note, the best English score is the same forwards ({en['real']:.0f}) as backwards ({en['real_rev']:.0f}), and both sit at the level of <i>reversed</i> English ({en['ctrl1_rev']:.0f}). Real English scores {en['ctrl1']:.0f}. German, French, Spanish, Italian, Dutch, Portuguese, Swedish, Danish and Finnish show the same forwards/backwards symmetry.</li>
</ol>
If the poster ran a real photo through an AI tool to "clean it up", the original marks were redrawn and the real content is gone from this image. Only the unedited photo can settle that (<a href="#next">what to ask for</a>).
</div>

<h2 id="source">Source</h2>
<p>Posted to r/codes by <b>u/BodybuilderThink8601</b>: <a href="{URL}">{URL}</a>, titled “Could someone please decipher what is written here?”</p>
<div class="post">“I have tried contacting various Facebook groups and forums dedicated to cryptography and codebreaking, but so far, I have been unable to find anyone who could help me. I also turned to artificial intelligence for assistance, but it provided no useful explanation or guidance on how to proceed. I do not have a decryption key of any kind. I discovered this mysterious text inside an old book about agriculture. It was written on a separate sheet of paper that had been deliberately concealed between two pages of the book. The edges of those pages had been glued together, effectively hiding the paper from view. I have absolutely no idea what the text says or what it might mean. […]”</div>
<p class="small">The Reddit archive APIs I normally use (Arctic Shift, PullPush) returned errors or nothing for this post on 2026-12-27, so I did not see any replies in the thread. Web searches for the story and the username found no cross-posts. The image analysed is the copy the user supplied: <a href="images/original.png">images/original.png</a> (1024×1536 PNG).</p>

<h2 id="viz-sec">Visualizer</h2>
<p>Hover over a glyph to see its class. Every glyph of the same class lights up yellow. Click to pin a class, and click again to clear it. The drop-down marks exactly repeated runs of three or more glyphs in green.</p>
<div class="ctrl"><label><input type="checkbox" id="showb" checked> show glyph boxes</label>
<label>repeated runs: <select id="repsel"><option value="">(none)</option></select></label>
<label>class: <select id="clsel"><option value="">(none)</option></select></label></div>
<div id="hoverinfo">&nbsp;</div>
<div id="viz" class="showb"><img src="images/original.png" alt="The note: 12 lines of blue glyphs above 11 lines of black glyphs on ruled paper"></div>

<h2 id="trans">Transcription</h2>
<p>Lines B1–B12 are the blue block and K1–K11 the black block. Each glyph shows its crop from the photo, an approximate Unicode look-alike and its class ID. The look-alikes are only a convenience, and the class table below defines the classes. Plain-text versions: <a href="results/transcription_ids.txt">class IDs</a>, <a href="results/transcription_unicode.txt">Unicode look-alikes</a>. Hovering over a glyph here highlights its class here and in the visualizer.</p>
<p class="small">How it was made: the ink was segmented automatically into boxes, then I assigned every box by eye at 4× zoom, merging or splitting boxes where needed (<a href="work/transcription.txt">work/transcription.txt</a>, box numbering in <a href="results/strips/">results/strips/</a>). Several glyph pairs could be read either as one class or two, such as ⊐ / ∋, ʍ / ʌʌ and the A-variants. That is why I also report statistics with variants merged (“coarse”). None of the conclusions depend on these choices.</p>
{''.join(translines)}

<h2 id="classes">Glyph classes</h2>
<p>{fine['types']} classes as transcribed ({fine['singletons']} used once), sorted by count. Click a row to highlight that class. Contact sheets with every instance: <a href="results/classes_0.png">most frequent 40</a>, <a href="results/classes_1.png">the rest</a>.</p>
<p class="small">A few shapes resemble runes or symbols that carry other associations elsewhere: ᛟ (othala-like), ϟϟ (double lightning) and a three-armed hooked cross. They are scattered among hearts, stars, @ signs and digits with no special placement, so I read them as part of the same decorative symbol mix, not as a statement.</p>
<table><tr><th>glyph</th><th>ID</th><th>look-alike</th><th>total</th><th>blue</th><th>black</th><th>description</th></tr>
{''.join(classrows)}</table>

<h2 id="stats">Statistics</h2>
<table><tr><th></th><th>all (fine classes)</th><th>all (coarse: variants merged)</th><th>blue block</th><th>black block</th></tr>
<tr><td>glyphs</td><td class="n">{fine['N']}</td><td class="n">{coarse['N']}</td><td class="n">{st['basic_blue']['N']}</td><td class="n">{st['basic_black']['N']}</td></tr>
<tr><td>distinct classes</td><td class="n">{fine['types']}</td><td class="n">{coarse['types']}</td><td class="n">{st['basic_blue']['types']}</td><td class="n">{st['basic_black']['types']}</td></tr>
<tr><td>classes used once</td><td class="n">{fine['singletons']}</td><td class="n">{coarse['singletons']}</td><td class="n">{st['basic_blue']['singletons']}</td><td class="n">{st['basic_black']['singletons']}</td></tr>
<tr><td>most frequent class share</td><td class="n">{fine['max_share']:.3f}</td><td class="n">{coarse['max_share']:.3f}</td><td class="n">{st['basic_blue']['max_share']:.3f}</td><td class="n">{st['basic_black']['max_share']:.3f}</td></tr>
<tr><td>index of coincidence</td><td class="n">{fine['IC']:.4f}</td><td class="n">{coarse['IC']:.4f}</td><td class="n">{st['basic_blue']['IC']:.4f}</td><td class="n">{st['basic_black']['IC']:.4f}</td></tr>
<tr><td>entropy (bits/glyph)</td><td class="n">{fine['entropy_bits']}</td><td class="n">{coarse['entropy_bits']}</td><td class="n">{st['basic_blue']['entropy_bits']}</td><td class="n">{st['basic_black']['entropy_bits']}</td></tr>
</table>
<p>English letters have an IC of about 0.066 and 26 classes. Even with variants merged, the note has {coarse['types']} classes and an IC of {coarse['IC']:.3f}, so it is not a one-glyph-per-letter alphabet. Its profile is that of a homophonic cipher or a syllabary, or of text that encodes nothing. The two inks use the same symbol set: {bb['shared_types']} classes appear in both, about as many as a random split of the glyphs would give ({bb['shared_types_null_mean']}), and the two frequency profiles correlate at r = {bb['freq_correlation']}. The black block is not a copy of the blue one: their shared pairs of glyphs do not line up along any offset.</p>

<h3>Repeats and near-repeats compared with two baselines</h3>
<p>The first baseline is 2,000 random shuffles of the same {fine['N']} glyphs. The second is 200 English passages from <i>Pride and Prejudice</i>, {fine['N']} letters each, enciphered homophonically with {fine['types']} symbols allocated in proportion to letter frequency.</p>
<table><tr><th>measure</th><th>observed</th><th>shuffles: mean ± sd</th><th>p (shuffle ≥ observed)</th><th>English homophonic: mean ± sd</th></tr>
{reprow(2)}{reprow(3)}{reprow(4)}{reprow(5)}{reprow(6)}
<tr><td>same glyph twice in a row</td><td class="n">{st['doubles']['observed']}</td><td class="n">{st['doubles']['null_mean']} ± {st['doubles']['null_sd']}</td><td class="n">p(≤) = {st['doubles']['p_le']}</td><td class="n">{eh['doubles']['mean']} ± {eh['doubles']['sd']}</td></tr>
<tr><td>same glyph within 2 places</td><td class="n">{st['near_repeats_d2']['observed']}</td><td class="n">{st['near_repeats_d2']['null_mean']} ± {st['near_repeats_d2']['null_sd']}</td><td class="n">p(≤) = {st['near_repeats_d2']['p_le']}</td><td class="n">–</td></tr>
<tr><td>same glyph within 5 places</td><td class="n">{st['near_repeats_d5']['observed']}</td><td class="n">{st['near_repeats_d5']['null_mean']} ± {st['near_repeats_d5']['null_sd']}</td><td class="n">p(≤) = {st['near_repeats_d5']['p_le']}</td><td class="n">{eh['near5']['mean']} ± {eh['near5']['sd']}</td></tr>
</table>
<p>The sequence is clearly not random: it has far more repeated pairs and triples than shuffles, and far fewer immediate repeats. It does not behave like English under a homophonic cipher either, which has <i>fewer</i> repeated pairs than shuffles (about {eh['2']['mean']}) because the homophones spread them out. The repeats are short motifs built from the commonest signs: ⫴≐, /≐, ↓∞, ↑/≐, ≐+/ and +∞Γ⫴. The longest one is
<span class="mono">{E(' '.join(META[c][0] for c in longest['gram'].split()))}</span> ({longest['gram']}), at {where(longest['positions'][0])}–{seq[longest['positions'][0] + longest['n'] - 1]['i']} (blue) and {where(longest['positions'][1])}–{seq[longest['positions'][1] + longest['n'] - 1]['i']} (black). In a homophonic cipher with this many symbols, a repeated plaintext word would rarely come out with the same six homophones twice. In an image generator or a hand imitating “code”, a recurring motif is normal.</p>

<h2 id="solver">Solver tests</h2>
<p>I used a C port of the homophonic solver core from Jarl Van Eycke's AZdecrypt with its 5-gram tables (English from Reddit text, other languages from the Leipzig Wortschatz corpora), running 18 restarts per run. As a <b>planted control</b>, an English passage of the same length was enciphered with {fine['types']} homophones. The solver recovered it at 99.7% in about a second (best score {en['ctrl1']:.0f}). The same control reversed scores {en['ctrl1_rev']:.0f}, so real language loses about 2,000 points when read backwards. Each glyph class was treated as its own cipher symbol, which lets the solver merge variants freely.</p>
<table><tr><th>language model</th><th>note, forwards</th><th>note, backwards</th><th>forwards − backwards</th><th>shuffled note, mean</th><th>note − shuffles</th></tr>
{''.join(solrows)}</table>
<p>In every language the note scores about the same forwards as backwards, and in 7 of 10 it scores slightly <i>better</i> backwards. Its edge over shuffled copies (+540 to +975) comes from the short motifs, which help in either direction. The best English score ({en['real']:.0f}) is at the level of reversed English and about 2,000 below a real solution. The coarse-class version scored {en['coarse']:.0f}. I did not print or keep the solver's output texts, because they are meaningless strings. Not tested: Slavic languages, Hungarian and other languages without a ready 5-gram table, and code systems where one glyph stands for a syllable or a whole word.</p>

<h2 id="image">Is the image a photo?</h2>
<h3>Ruled lines: straight but unevenly spaced</h3>
<p>I measured the centre of each of the 31 ruled lines at 24 positions across the page, to a fraction of a pixel. Each line is straight and level: the median spread of its height across the full width is {ru['median_within_rule_y_range_px']} px and the worst is {ru['max_within_rule_y_range_px']} px, so there is no tilt, perspective or paper curl. But the spacing between lines varies from {ru['spacing_min']} to {ru['spacing_max']} px (mean {ru['spacing_mean']}, sd {ru['spacing_sd']}). It does not drift smoothly but jumps up and down (lag-1 autocorrelation {ru['lag1_autocorr_of_spacing']}):</p>
{svg}
<p>Printed ruling is accurate to a small fraction of a millimetre. A scan would show near-constant spacing, and a photo taken at an angle would show a smooth gradient together with tilted lines. Perfectly straight lines with irregular spacing are what an image generator draws when it renders “lined paper”.</p>
<h3>Other observations</h3>
<ul>
<li><b>Size 1024×1536</b> ({fo['mode']} PNG, with only a {fo['png_exif_bytes']}-byte EXIF block giving colour space and pixel size, no camera data). This is one of the standard output sizes of OpenAI's image model (1024×1024, 1024×1536, 1536×1024). Phone cameras produce 3:4 photos with full EXIF. The user's copy may have been resaved, so this is suggestive, not proof.</li>
<li><b>Flat lighting.</b> The mean brightness of blank paper varies by only {fo['luma_grid_range']} levels between nine regions of the page ({', '.join(map(str, fo['luma_3x3_grid']))}). That looks like a scanner, but a scanner would also reproduce the regular ruling.</li>
<li><b>No physical history.</b> The sheet supposedly lay folded and glued inside an old book, yet it shows no fold lines, page edges, stains, yellowing, glue or bleed-through. It looks like crisp modern notebook paper in two fresh inks.</li>
<li><b>Glyph style.</b> Every stroke ends in the same rounded “bead”, and identical classes are drawn with slightly different proportions each time. The symbol mix (♡ ★ @ &amp; ö Я π ∞ runes, digits) is the kind an image model produces for prompts like “mysterious handwritten code”.</li>
<li>The JPEG 8×8 grid test is inconclusive (phase ratio {fo['blockiness_col_phase_ratio']} / {fo['blockiness_row_phase_ratio']}, where 1.0 means no grid).</li>
</ul>
<p>None of these alone proves generation, but together they fit a generated image (or an AI redraw of a photo) much better than a photo of a real sheet.</p>

<h2 id="workbench">Decoder / encoder workbench</h2>
<p>There is no key, so this is a tool for testing your own ideas. Type a letter (or several) for any class and the transcription below decodes live. Classes left blank show as <span class="mono">·</span>. The encoder draws text with glyph crops from the photo, using the classes you have assigned to each letter and cycling through homophones. You can export and import keys as JSON.</p>
<div id="keytab"></div>
<p><button id="kclear">clear key</button><button id="kexport">export key → box</button><button id="kimport">import key from box</button></p>
<textarea id="kjson" rows="3" placeholder='{{"DD":"e","SL":"t"}}'></textarea>
<h3>Decoded</h3><div class="out" id="decout"></div>
<h3>Encoder</h3>
<textarea id="encin" rows="2" placeholder="type text to draw with the glyphs you assigned"></textarea>
<div id="encout"></div>

<h2 id="next">What would help</h2>
<ul>
<li>The <b>original, unedited photo(s)</b> straight from the phone, with EXIF intact, showing the whole sheet including its edges. Also photos of the book, its title page and the glued pages where the sheet was found.</li>
<li>Confirmation of whether any AI tool, “enhance” or “clean scan” app was used on the picture. The post mentions asking an AI for help.</li>
<li>If the sheet is real, photos at an angle under raking light would show pen indentation. AI images have none.</li>
</ul>

<h2 id="files">Files</h2>
<ul>
<li><a href="images/original.png">images/original.png</a>: the image as supplied</li>
<li><a href="work/transcription.txt">work/transcription.txt</a>: transcription in box-assignment syntax; <a href="results/glyphs.json">results/glyphs.json</a>: every glyph with class and pixel box</li>
<li><a href="results/transcription_ids.txt">transcription_ids.txt</a>, <a href="results/transcription_unicode.txt">transcription_unicode.txt</a>: plain transcriptions</li>
<li><a href="work/segment.py">work/segment.py</a> (ink segmentation → <a href="results/boxes_auto.json">boxes_auto.json</a>), <a href="work/apply.py">work/apply.py</a> (applies the transcription), <a href="work/render_boxes.py">render_boxes.py</a>, <a href="work/classsheet.py">classsheet.py</a>, <a href="work/zoom.py">zoom.py</a></li>
<li><a href="work/stats.py">work/stats.py</a> → <a href="results/stats.json">results/stats.json</a> (control text <a href="work/control_english.txt">work/control_english.txt</a>, an excerpt of <i>Pride and Prejudice</i> from Project Gutenberg #1342)</li>
<li><a href="work/azsolve.c">work/azsolve.c</a>, <a href="work/make_inputs.py">make_inputs.py</a>, <a href="work/run_solver.sh">run_solver.sh</a> → <a href="results/solver_scores.json">results/solver_scores.json</a> (symbol numbering: <a href="results/solver_symbol_ids.json">solver_symbol_ids.json</a>)</li>
<li><a href="work/rules.py">work/rules.py</a> → <a href="results/rules.json">results/rules.json</a>; <a href="work/forensics.py">work/forensics.py</a> → <a href="results/forensics.json">results/forensics.json</a></li>
<li><a href="work/build_report.py">work/build_report.py</a>: builds this page</li>
</ul>
<p class="small">Credits: puzzle posted by u/BodybuilderThink8601 on r/codes. The solver is a port of the AZdecrypt core and uses its n-gram tables, both by Jarl Van Eycke (“jarlve”); the language tables are built from the Leipzig Wortschatz corpora. The English control text is from Project Gutenberg.</p>

<script>
const D={data_js};
const viz=document.getElementById('viz'), info=document.getElementById('hoverinfo');
const boxes=[]; let pinned=null;
D.g.forEach((g,k)=>{{const [ln,i,c,b]=g; const d=document.createElement('div'); d.className='bx';
  const pad=2; d.style.left=((b[0]-pad)/1024*100)+'%'; d.style.top=((b[1]-pad)/1536*100)+'%';
  d.style.width=((b[2]-b[0]+2*pad)/1024*100)+'%'; d.style.height=((b[3]-b[1]+2*pad)/1536*100)+'%';
  d.dataset.c=c; d.dataset.k=k; viz.appendChild(d); boxes.push(d);}});
const tcs=[...document.querySelectorAll('.tc')], crows=[...document.querySelectorAll('tr.crow')];
function desc(k){{const [ln,i,c]=D.g[k]; const m=D.meta[c]; return ln+'.'+i+'  '+c+'  '+m[0]+'  ('+D.cnt[c]+'×)  '+m[1];}}
function hl(c){{[...boxes,...tcs,...crows].forEach(e=>e.classList.toggle('hl',!!c&&e.dataset.c===c));}}
function over(k){{info.textContent=desc(k); hl(pinned||D.g[k][2]);}}
function out(){{hl(pinned); if(!pinned) info.innerHTML='&nbsp;';}}
function pin(c){{pinned=(pinned===c)?null:c; document.getElementById('clsel').value=pinned||''; hl(pinned);
  boxes.forEach(e=>e.classList.toggle('pin',!!pinned&&e.dataset.c===pinned));}}
boxes.forEach(d=>{{d.onmouseenter=()=>over(+d.dataset.k); d.onmouseleave=out; d.onclick=()=>pin(d.dataset.c);}});
tcs.forEach((t,k)=>{{t.onmouseenter=()=>over(k); t.onmouseleave=out; t.onclick=()=>pin(t.dataset.c);}});
crows.forEach(r=>{{r.onclick=()=>{{pin(r.dataset.c); viz.scrollIntoView({{behavior:'smooth'}});}};}});
document.getElementById('showb').onchange=e=>viz.classList.toggle('showb',e.target.checked);
const rs=document.getElementById('repsel');
D.reps3.forEach((r,j)=>{{const o=document.createElement('option'); o.value=j;
  o.textContent=r.n+' glyphs ×'+r.pos.length+': '+r.gram.split(' ').map(c=>D.meta[c][0]).join(' ')+'   ('+r.pos.map(p=>D.g[p][0]+'.'+D.g[p][1]).join(', ')+')'; rs.appendChild(o);}});
rs.onchange=()=>{{const on=new Set(); if(rs.value!==''){{const r=D.reps3[+rs.value]; r.pos.forEach(p=>{{for(let q=0;q<r.n;q++) on.add(p+q);}});}}
  boxes.forEach((e,k)=>e.classList.toggle('rp',on.has(k))); tcs.forEach((e,k)=>e.classList.toggle('rp',on.has(k)));}};
const cs=document.getElementById('clsel');
D.order.forEach(c=>{{const o=document.createElement('option'); o.value=c; o.textContent=c+'  '+D.meta[c][0]+'  ('+D.cnt[c]+')'; cs.appendChild(o);}});
cs.onchange=()=>{{pinned=null; if(cs.value) pin(cs.value); else {{hl(null); boxes.forEach(e=>e.classList.remove('pin'));}}}};
// workbench
const key={{}}; const kt=document.getElementById('keytab');
function cropHTML(b,h){{const pad=2,x0=b[0]-pad,y0=b[1]-pad,x1=b[2]+pad,y1=b[3]+pad,s=Math.min(h/(y1-y0),1.6);
  return '<span class="g" style="width:'+((x1-x0)*s).toFixed(1)+'px;height:'+((y1-y0)*s).toFixed(1)+'px;background-size:'+(1024*s).toFixed(1)+'px '+(1536*s).toFixed(1)+'px;background-position:'+(-x0*s).toFixed(1)+'px '+(-y0*s).toFixed(1)+'px"></span>';}}
const firstBox={{}}; D.g.forEach(g=>{{if(!(g[2] in firstBox)) firstBox[g[2]]=g[3];}});
D.order.forEach(c=>{{const l=document.createElement('label'); l.title=c+' ('+D.cnt[c]+'×) '+D.meta[c][1];
  l.innerHTML=cropHTML(firstBox[c],22)+'<input data-c="'+c+'" maxlength="4">'; kt.appendChild(l);}});
const inputs=[...kt.querySelectorAll('input')];
function decode(){{let s='',ln=null; D.g.forEach(g=>{{if(g[0]!==ln){{if(ln) s+='\\n'; s+=g[0].padEnd(4); ln=g[0];}} s+=(key[g[2]]||'·');}});
  document.getElementById('decout').textContent=s; encode();}}
inputs.forEach(i=>i.oninput=()=>{{const v=i.value.trim(); if(v) key[i.dataset.c]=v; else delete key[i.dataset.c]; decode();}});
document.getElementById('kclear').onclick=()=>{{for(const k in key) delete key[k]; inputs.forEach(i=>i.value=''); decode();}};
document.getElementById('kexport').onclick=()=>{{document.getElementById('kjson').value=JSON.stringify(key);}};
document.getElementById('kimport').onclick=()=>{{try{{const o=JSON.parse(document.getElementById('kjson').value);
  for(const k in key) delete key[k]; Object.assign(key,o); inputs.forEach(i=>i.value=key[i.dataset.c]||''); decode();}}catch(e){{alert('bad JSON');}}}};
function encode(){{const t=document.getElementById('encin').value.toLowerCase(); const inv={{}};
  for(const c in key){{const v=key[c].toLowerCase(); (inv[v]=inv[v]||[]).push(c);}} const used={{}}; let h='';
  for(const ch of t){{ if(ch===' '){{h+='&nbsp;&nbsp;';continue;}} if(ch==='\\n'){{h+='<br>';continue;}}
    const L=inv[ch]; if(!L){{h+='<span class="q">?</span>';continue;}} const j=(used[ch]=(used[ch]||0)+1)-1; h+=cropHTML(firstBox[L[j%L.length]],30);}}
  document.getElementById('encout').innerHTML=h||'<span class="small">(nothing to draw yet)</span>';}}
document.getElementById('encin').oninput=encode; decode();
</script>
</body></html>
'''
open(os.path.join(HERE, 'index.html'), 'w').write(page)
print('wrote index.html', len(page))
