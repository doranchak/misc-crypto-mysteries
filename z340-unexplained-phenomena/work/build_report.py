"""Build ../index.html from results/*.json (run the analysis scripts first; see the Files section)."""
import json, os, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
from pivots import find_pivots
from svgcharts import grouped_bars, hbars, lines, dotstrips, legend, S1, S2, S3
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); RES = os.path.join(ROOT, 'results')
S = json.load(open(os.path.join(RES, 'summary.json')))
BOX = json.load(open(os.path.join(RES, 'boxcorners.json')))
ROWM = json.load(open(os.path.join(RES, 'row_multi.json')))
E = html.escape
def f(x, d=2): return f'{x:.{d}f}'
def pct(x): return f'{100 * x:.0f}%'
def zf(s): return f'<span class="zfont zi">{E(s)}</span>'
YT = 'https://www.youtube.com/watch?v=ByMe8D9sxo4'
def ts(sec, label=None):
    m, s = divmod(sec, 60); return f'<a href="{YT}&amp;t={sec}s">{label or f"{m}:{s:02d}"}</a>'
B = S['battery']; CO = S['cycles_orders']; RW = S['rowwindow']; CM = S['choice_model']; CSEC = S['choice_sections']
CAL2 = S['choice_order_calib2']; PER = S['periodic']; REG = S['regions']; REGU = S['regions_uncond']; PIV = S['pivots']
CS_ = S['cycle_search']; POL = S['policies']; CTX = S['context']; PTG = S['ptgrams']; SEAMS = S['choice_seams']
lru = lambda name: CO['orders'][name]['obs']['lru']
z408 = CO['z408']['obs']['lru']; z408p1 = CO['Z408 part1 rows1-8']['obs']['lru']; z408p2 = CO['Z408 part2 rows9-16']['obs']['lru']; z408p3 = CO['Z408 part3 rows17-23']['obs']['lru']
nullmean = CO['null_mean']['lru']

# ---------------- charts ----------------
rw_cats = ['same row', 'adjacent\nrows', '2 rows\napart', '3–5 rows\napart', '6+ rows\napart']
rw_keys = ['same row (cipher grid)', 'adjacent rows, same col or any', 'rows 2 apart', 'rows 3-5 apart', 'rows >=6 apart']
ratio_obs = [RW[k]['obs'] / RW[k]['n'] * 100 for k in rw_keys]; ratio_exp = [RW[k]['exp'] / RW[k]['n'] * 100 for k in rw_keys]
CH_ROWS = grouped_bars(rw_cats, [('Z340 as Zodiac wrote it', [round(v, 1) for v in ratio_obs], S1), ('random homophones, same plaintext and key', [round(v, 1) for v in ratio_exp], S2)],
                       ylabel='% of same-letter pairs with the same symbol')
ord_rows = [
    ('Z408 parts 1–2 (rows 1–16)', (z408p1 * 136 + z408p2 * 136) / 272, S2, 'Z408 rows 1–16: Zodiac cycles his homophones'),
    ('Z408 whole (natural order)', z408, S2, f'Z408 all 390 enciphered symbols: {z408:.3f}'),
    ('Z408 part 3 (rows 17–23)', z408p3, S2, f'Z408 part 3: cycles break down ({z408p3:.3f})'),
    ('Z340 cipher rows (normal reading)', lru('cipher rows (normal reading)'), S1, ''),
    ('Z340 cipher rows, reversed', lru('cipher rows (normal reading) [reversed]'), S1, ''),
    ('Z340 rows 10–20 then 1–9', lru('cipher rows, sections (2, 3, 1)'), S1, ''),
    ('Z340 sections in order 2, 1, 3', lru('cipher rows, sections (2, 1, 3)'), S1, ''),
    ('Z340 triangle-method grid rows', lru('triangle grid rows (row r starts at col 2r)'), S1, ''),
    ('Z340 top/bottom interleaved', lru('top/bottom interleave (1,20,2,19,...)'), S1, ''),
    ('Z340 plaintext order (untransposed)', lru('plaintext order (untransposed)'), S1, ''),
    ('Z340 anti-diagonals by section', lru('anti-diagonals, by section'), S1, ''),
    ('Z340 cipher columns', lru('cipher columns'), S1, ''),
]
CH_ORDERS = legend([('Z408', S2), ('Z340', S1)]) + hbars([(a, round(b, 3), c, d or f'{a}: {b:.3f}') for a, b, c, d in ord_rows], xmax=1.0,
                   refs=[(nullmean, f'random choice ≈ {nullmean:.2f}')], xlabel='share of choices that picked the least-recently-used homophone')
CH_SEARCH = dotstrips([
    ('96 lattice paths: random homophones', CS_['lattice_null'], None, S2),
    ('96 lattice paths: Z340', [], CS_['lattice_real'][0], S1),
    ('row order+direction search: random', CS_['anneal_null'], None, S2),
    ('row order+direction search: row-rule model', CS_['anneal_model'], None, S3),
    ('row order+direction search: Z340', [], CS_['anneal_real'], S1),
], 0.3, 1.0, refs=[(z408, f'Z408 natural order {z408:.2f}')], xlabel='best least-recently-used rate the search could find')
kx = list(range(1, 171))
CH_KAS = lines(kx, [('Z340 doublets', PER['kasiski_obs'], S1, False), ('expected with random homophones (same plaintext)', [round(v, 2) for v in PER['kasiski_null_mean']], S2, False)],
               marks=[(78, 'shift 78')], ylabel='same symbol at distance d', xlabel='shift d')
CH_PER = lines(kx, [('Z340 repeated bigrams', PER['obs'], S1, False), ('expected with random homophones (same plaintext)', [round(v, 2) for v in PER['null_mean']], S2, False)],
               marks=[(19, 'period 19'), (39, '39')], ylabel='repeated bigrams', xlabel='period')
rot = S['choice_rotscan']['real']
CH_ROT = lines(list(range(1, 21)), [('log-likelihood of the choice model', [v + 335 for v in rot], S1, False)], marks=[(10, 'row 10'), (12, 'row 12')],
               ylabel='log-likelihood + 335', xlabel='row where the writing starts (then wraps round)')

# ---------------- tables ----------------
def p_fmt(p):
    return '<0.001' if p < 0.001 else (f'{p:.3f}' if p < 0.01 else f'{p:.2f}')
def two(p_ge, p_le): return p_fmt(min(p_ge, p_le))
BAT_ROWS = [
    ('rows with no repeated symbol', 'rows with no repeated symbol', 'Explained by the row rule', 'ok'),
    ('within-row duplicate symbols', 'duplicate symbols within rows', 'Explained by the row rule', 'ok'),
    ('starts whose longest non-repeating run is exactly 17', 'starting points whose longest non-repeating run is exactly 17 (Jarl\'s "26 row-sized chunks")', 'Mostly explained by the row rule (19 of 26)', 'part'),
    ('position of first repeated symbol', 'position of the first repeated symbol', 'Explained by the row rule', 'ok'),
    ('period-19 bigram repeats', 'period-19 repeated bigrams', 'Explained by the transposition; the peak is ~9 too high', 'part'),
    ('mirrored period-15 bigram repeats', 'period-15 repeated bigrams after mirroring', 'Same pairs as period 19, same verdict', 'part'),
    ('period-39 bigram repeats', 'period-39 repeated bigrams', 'The pivots (two arms 39 cells apart)', 'part'),
    ('Kasiski doublets at shift 78', 'same symbol at distance 78 (Kasiski)', 'Explained: plaintext + transposition', 'ok'),
    ('period-1 bigram repeats', 'ordinary repeated bigrams', 'Normal', 'ok'),
    ('repeated trigrams', 'repeated trigrams', 'Chance (p ≈ 0.08)', 'ok'),
    ("'+' symbols on prime positions", "'+' on prime positions (of 24)", 'Fixed by the plaintext: + is the only H', 'ok'),
    ("'B' symbols on prime positions", "'B' on prime positions (of 12)", 'Normal', 'ok'),
    ('symbols (n>=2) absent from rows 7-14', 'symbols (used ≥2×) absent from rows 7–14', 'Explained: chance + plaintext W/Y', 'ok'),
    ('bigram repeats: top half minus bottom half', 'repeated bigrams, top half minus bottom half (9 − 1)', 'Not explained (look-elsewhere?)', 'no'),
    ('bigram repeats: even positions minus odd positions', 'repeated bigrams, even minus odd positions (10 − 2)', 'Not explained (look-elsewhere?)', 'no'),
    ('pivots (arms of 3)', 'pivots', 'Not explained (1 in 9,000–17,000)', 'no'),
]
def bat_table():
    out = ['<table class="data"><thead><tr><th>Observation</th><th class="num">Z340</th><th class="num">All 340 symbols shuffled<br><span class="small">(pre-solution view)</span></th><th class="num">Random homophones,<br>Zodiac\'s plaintext + key</th><th class="num">Row-rule model<br><span class="small">(fitted to Z340)</span></th><th>Verdict</th></tr></thead><tbody>']
    for key, label, verdict, cls in BAT_ROWS:
        b = B[key]; o = b['obs']
        cell = lambda x: f"{abs(b[x]['mean']) if abs(b[x]['mean']) < 0.05 else b[x]['mean']:.1f} <span class='small'>(p {two(b[x]['p_ge'], b[x]['p_le'])})</span>" if not (b[x]['p_ge'] == 1 and b[x]['p_le'] == 1) else f"{b[x]['mean']:.0f} <span class='small'>(fixed)</span>"
        out.append(f"<tr><td style='min-width:170px'>{E(label)}</td><td class='num'><b>{o}</b></td><td class='num'>{cell('pre')}</td><td class='num'>{cell('cond')}</td><td class='num'>{cell('model')}</td><td><span class='v {cls}'>{E(verdict)}</span></td></tr>")
    out.append('</tbody></table>')
    return ''.join(out)
def pol_table():
    keys = [('same_row_pairs', 'same-row repeats'), ('rows_no_repeat', 'rows w/o repeat'), ('run17', 'run-17 spike'), ('lru_cipher', 'LRU, rows'),
            ('lru_plain', 'LRU, plaintext'), ('evenness_chi2', 'usage χ²'), ('bigram_rep_p19', 'period-19'), ('pivots', 'pivots')]
    act = POL['actual']
    out = ['<table class="data small"><thead><tr><th>Homophone rule (simulated 300× on Zodiac\'s grid and key)</th>' + ''.join(f'<th class="num">{E(b)}</th>' for a, b in keys) + '<th class="num">fits</th></tr></thead><tbody>']
    out.append('<tr class="actual"><td><b>Z340 as written</b></td>' + ''.join(f'<td class="num"><b>{act[a]:.2f}</b></td>' if isinstance(act[a], float) else f'<td class="num"><b>{act[a]}</b></td>' for a, b in keys) + '<td></td></tr>')
    for name, st in POL['policies'].items():
        n_ok = 0; cells = ''
        for a, b in keys:
            s = st[a]; ok = 0.025 <= s['pct'] <= 0.975; n_ok += ok
            cells += f"<td class='num {'ok' if ok else 'bad'}' title='mean {s['mean']:.3f}, 95% range {s['q025']:.2f}–{s['q975']:.2f}'>{s['mean']:.2f}</td>"
        out.append(f'<tr><td>{E(name)}</td>{cells}<td class="num">{n_ok}/{len(keys)}</td></tr>')
    out.append('</tbody></table>')
    return ''.join(out)
def piv_grid(which):
    """static grid figure: which='cipher' -> symbols, 'plain' -> letters of the transposed plaintext"""
    pc = {}
    for i, p in enumerate(PIV['list']):
        cls = 'pA' if i == 0 else 'pB'
        for r, c in p['cells_h'] + p['cells_v']: pc[(r - 1) * 17 + c - 1] = cls
        r, c = p['corner_rc']; pc[(r - 1) * 17 + c - 1] = cls + ' pc'
    out = ['<div class="sgrid">']
    for r in range(20):
        for c in range(17):
            p = r * 17 + c; ch = z.C[p] if which == 'cipher' else z.P[p]
            out.append(f'<span class="{"zfont " if which == "cipher" else ""}{pc.get(p, "")}">{E(ch)}</span>')
    out.append('</div>')
    return ''.join(out)
viol = [[a, b] for a in range(340) for b in range(a + 1, 340) if a // 17 == b // 17 and z.C[a] == z.C[b] and len(z.HOMS[z.P[a]]) > 1]
pivcells = sorted({(r - 1) * 17 + c - 1 for p in PIV['list'] for r, c in p['cells_h'] + p['cells_v']})
pivcorners = [(p['corner_rc'][0] - 1) * 17 + p['corner_rc'][1] - 1 for p in PIV['list']]
boxcells = [5 * 17 + 8, 4 * 17 + 8, 5 * 17 + 7, 18 * 17 + 13, 19 * 17 + 13, 18 * 17 + 14]
DATA = dict(C=z.C, P=z.P, PTO=z.PT_ORDER, KEY=z.KEY, HOMS={l: list(h) for l, h in z.HOMS.items()}, viol=viol, pivotCells=pivcells,
            pivotCorners=pivcorners, boxCells=boxcells)
rows_txt = lambda s: '\n'.join(s[i:i + 17] for i in range(0, 340, 17))
VIDEO = [
    (57, 'Other letters repeat the opening "I hope you…" wording', 'Documentary, not tested'),
    (102, 'Diagonal handwriting on the envelopes starts with the Z340 mailing', 'Documentary, not tested'),
    (119, 'A 1969 article: a student\'s "three-tiered diagonal structure" (found by Cragle)', 'Documentary, not tested'),
    (155, 'How close others came: Jarl\'s transposition, Israelite Wolfman (PARADISE), Starliper (GAS CHAMBER), Dan Olson (two parts)', 'History'),
    (237, 'Period-19 bigrams: ' + 'backwards P + plus = CH, circle + plus = TH', '§6: transposition (+ an unexplained excess)'),
    (290, 'Repeating trigrams FB-backwards-C (FEE) and I-filled-circle-F (EVF) were false clues', '§6: chance'),
    (359, 'Were the hyphens at both ends of row 10 a marker for section 2?', '§6: plausible but unprovable'),
    (412, 'The pivots (R J I and backwards-B, dot, backwards-C); "about 1 in 17,000"', '§4: still unexplained'),
    (544, 'Box corners (A S E) with O and C in the same places', '§6: chance'),
    (590, 'How did he pick homophones? Z408 cycles strongly, Z340 weakly, not stronger untransposed', '§3: the row rule'),
    (669, 'He avoided repeats in row-sized chunks (Jarl\'s 26 chunks)', '§3: the row rule'),
    (695, 'Symbols that avoid the middle rows; Sam\'s top-and-bottom idea; a second set in the untransposed text', '§5: chance + plaintext'),
    (743, 'Helen Fouché Gaines on attacking an unknown amateur cipher', 'Background'),
    (817, 'Open questions: how he made the key, whether he forced patterns', 'Summary'),
]
video_rows = ''.join(f'<tr><td>{ts(t)}</td><td>{E(d)}</td><td>{E(v)}</td></tr>' for t, d, v in VIDEO)

p_both_u = 1 / PIV['p_both_uniform']; p_both_w = 1 / PIV['p_both_usage']
pv1, pv2 = PIV['list']
ctl = CM['cipher rows (L→R, top→bottom)']['full']['coef']
sec1, sec23 = CSEC['split']['sec1'], CSEC['split']['sec23']
k78 = PER['k78']
pat = PIV['patterns']
regc, regu = REG['cipher grid'], REG['untransposed grid']
html_out = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Z340's leftover mysteries: pivots, cycles and avoided regions, tested against the solution</title>
<style>
@font-face{{font-family:'zodiac';src:url('font/z340-z408-combined-font-monospaced-webfont.woff2') format('woff2'),url('font/z340-z408-combined-font-monospaced-webfont.woff') format('woff')}}
:root{{--bg:#ffffff;--bg2:#f6f7f9;--text:#191919;--text-2:#666666;--grid:#e3e5e8;--border:#d6d9de;--accent:#257de0;--ok:#0a7a2a;--warn:#9a6200;--bad:#b3261e;--hl:#257de0;--hl2:#cfe3fa}}
@media (prefers-color-scheme: dark){{:root{{--bg:#191919;--bg2:#222426;--text:#efefef;--text-2:#9c9c9c;--grid:#33363a;--border:#3a3d42;--accent:#338ced;--ok:#4cc46b;--warn:#e0a640;--bad:#ff7b72;--hl:#338ced;--hl2:#24405f}}}}
body{{margin:0;background:var(--bg);color:var(--text);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}}
main{{max-width:1000px;margin:0 auto;padding:24px 20px 80px}}
h1{{font-size:27px;line-height:1.25;margin:8px 0 6px}} h2{{font-size:21px;margin:42px 0 10px;padding-top:10px;border-top:1px solid var(--border)}} h3{{font-size:16.5px;margin:24px 0 6px}}
a{{color:var(--accent)}} code,pre,textarea{{font-family:ui-monospace,Menlo,Consolas,monospace}} pre{{background:var(--bg2);padding:10px;border-radius:6px;overflow:auto;font-size:13px;line-height:1.35}}
.small{{font-size:12.5px;color:var(--text-2)}} .lead{{font-size:16px}}
.zfont,.zg{{font-family:'zodiac',monospace}} .zi{{font-size:17px;color:var(--accent)}}
.toc{{columns:2;font-size:14px;background:var(--bg2);padding:10px 16px 10px 30px;border-radius:8px}} .toc li{{break-inside:avoid}}
table.data{{border-collapse:collapse;width:100%;font-size:13.5px;margin:8px 0}} table.data th,table.data td{{border-bottom:1px solid var(--grid);padding:5px 6px;vertical-align:top;text-align:left}}
table.data th{{font-weight:600;color:var(--text-2);border-bottom:1px solid var(--border)}} td.num,th.num{{text-align:right;white-space:nowrap}}
table.small{{font-size:12px}} td.ok{{color:var(--ok)}} td.bad{{color:var(--bad);font-weight:600}} tr.actual td{{background:var(--bg2)}}
.v{{font-weight:600;white-space:nowrap}} .v.ok{{color:var(--ok)}} .v.part{{color:var(--warn)}} .v.no{{color:var(--bad)}}
.v.ok::before{{content:"✓ "}} .v.part::before{{content:"◐ "}} .v.no::before{{content:"? "}}
.chart{{width:100%;height:auto;display:block;margin:4px 0 10px}} .chart .tk{{font-size:11px;fill:var(--text-2)}} .chart .tl{{font-size:12px;fill:var(--text)}} .chart .vl{{font-size:11px;fill:var(--text)}}
.legend{{display:flex;gap:16px;flex-wrap:wrap;font-size:12.5px;color:var(--text-2);margin:6px 0 0}} .legend i{{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:5px;vertical-align:-1px}}
.fig{{border:1px solid var(--border);border-radius:8px;padding:10px 12px;margin:12px 0}} .fig .cap{{font-size:13px;color:var(--text-2);margin-top:4px}}
.callout{{background:var(--bg2);border-left:3px solid var(--accent);padding:8px 12px;border-radius:4px;margin:10px 0}}
.sgrid{{display:grid;grid-template-columns:repeat(17,1fr);gap:1px;max-width:420px;font:600 13px/20px ui-monospace,Menlo,monospace;text-align:center}}
.sgrid .zfont{{font-size:17px;font-weight:400}} .sgrid span{{border-radius:3px}} .sgrid .pA{{background:#f47230;color:#fff}} .sgrid .pB{{background:#257de0;color:#fff}} .sgrid .pc{{outline:2px solid var(--text);}}
.twogrid{{display:flex;gap:28px;flex-wrap:wrap}}
#vgrid{{display:grid;grid-template-columns:22px repeat(17,minmax(26px,1fr));gap:2px;max-width:640px;user-select:none}}
#vgrid .rl{{font-size:10.5px;color:var(--text-2);text-align:right;padding-right:3px;align-self:center}}
.vc{{background:var(--bg2);border-radius:4px;text-align:center;cursor:pointer;padding:1px 0 0;line-height:1;transition:opacity .1s}}
.vc .zg{{display:block;font-size:20px;line-height:24px}} .vc .lt{{display:block;font:600 9.5px/11px ui-monospace,Menlo,monospace;color:var(--text-2);min-height:11px}}
.vc.secstart,.rl.secstart{{margin-top:6px}} .vc.hl{{background:var(--hl);color:#fff}} .vc.hl .lt{{color:#fff}} .vc.hl2{{background:var(--hl2)}}
.vc.ov-viol{{box-shadow:inset 0 0 0 2px #ec4647}} .vc.ov-piv{{box-shadow:inset 0 0 0 2px #f47230}} .vc.ov-pivc{{box-shadow:inset 0 0 0 3px #f47230}} .vc.ov-box{{box-shadow:inset 0 0 0 2px #00b894}}
.vc.ov-band{{box-shadow:inset 0 0 0 2px #6a4ce2}} .vc.inband{{background:repeating-linear-gradient(45deg,var(--bg2),var(--bg2) 4px,var(--grid) 4px,var(--grid) 6px)}}
.vc.faded{{opacity:.18}} .vc.cur{{outline:2px solid var(--text)}}
.ctl{{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;margin:8px 0;font-size:13.5px}} select,input,button,textarea{{font-size:13.5px;background:var(--bg);color:var(--text);border:1px solid var(--border);border-radius:5px;padding:3px 6px}}
button{{cursor:pointer}} #vseq .zg{{font-size:20px;margin-right:3px}} .big{{font-size:28px;vertical-align:middle}}
.zline{{font-family:'zodiac',monospace;font-size:22px;letter-spacing:4px;line-height:28px;white-space:pre}}
.kchip{{display:inline-flex;align-items:center;gap:3px;margin:0 8px 2px 0}} .kchip .zg{{font-size:19px}}
#keytable td,#symtable td{{padding:3px 6px}}
</style></head><body><main>
<h1>Z340's leftover mysteries, tested against the solution</h1>
<p class="small">A study for doranchak, 2026-12-14, following his video <a href="{YT}"><i>Let's Crack Zodiac – Episode 9 – Odds and Ends</i></a> (June 2021) and the Z340 part of the <a href="https://zodiackillerciphers.com/wiki/index.php?title=Encyclopedia_of_observations">Encyclopedia of observations</a>.</p>

<div class="callout lead"><b>Short answer.</b> Most of the leftover oddities have one cause. Zodiac did not cycle through his homophones as he had in Z408. He enciphered his already-transposed grid row by row and avoided giving a letter a symbol it already had in the same row (and, less strictly, in the row above). In section 1 he never broke that rule when he had a choice: 0 repeats in 70 chances, against 13.8 expected at random. That one rule explains the "missing" cycles, the 9 repeat-free rows, Jarl's 17-symbol chunks and the late first repeat. No reading order brings back Z408-style cycles. The symbols that avoid the middle rows are what random homophones give for this plaintext (10 observed, 10.3 expected). The Kasiski spike at 78 and most of the period-19 peak follow from the plaintext plus the transposition. The <b>pivots stay unexplained</b>: they are the only two pivot-shaped letter patterns in Zodiac's transposed grid, both got identical symbols, and the odds of that are about 1 in 9,000–17,000. Nothing in the transposition or in his homophone habits explains them.</div>

<ol class="toc">
<li><a href="#summary">Verdicts at a glance</a></li>
<li><a href="#data">Data, method and reference models</a></li>
<li><a href="#rule">What happened to the homophone cycles: the row rule</a></li>
<li><a href="#pivots">The pivots</a></li>
<li><a href="#regions">Symbols that avoid the middle rows</a></li>
<li><a href="#others">Other observations from the video and the Encyclopedia</a></li>
<li><a href="#viz">Interactive visualizer and cycle explorer</a></li>
<li><a href="#coder">Encoder / decoder</a></li>
<li><a href="#transcription">Transcription and full key</a></li>
<li><a href="#video">Topics in the video, with timestamps</a></li>
<li><a href="#sources">Sources and credits</a></li>
<li><a href="#files">Files and how to rerun</a></li>
</ol>

<h2 id="summary">1 · Verdicts at a glance</h2>
<table class="data"><thead><tr><th>Phenomenon</th><th>Verdict</th><th>Key evidence</th></tr></thead><tbody>
<tr><td>Weak homophone cycles (Z408 cycles strongly)</td><td><span class="v ok">Explained</span></td><td>A different rule: within a row of the final grid a letter's symbol is not reused. Same-letter, same-row symbol repeats: {ROWM['obs']} where random choice gives {ROWM['exp']:.1f} ± {ROWM['sd']:.1f} (letters with a choice of symbol). The cycle measure is {pct(lru('cipher rows (normal reading)'))} in cipher order and {pct(lru('plaintext order (untransposed)'))} in plaintext order (random ≈ {pct(nullmean)}; Z408 {pct(z408)}, parts 1–2 {pct(z408p1)}–{pct(z408p2)}).</td></tr>
<tr><td>Did the transposition destroy cycles? Can a transformation restore them?</td><td><span class="v ok">No and no</span></td><td>Cycles made before transposing would survive in plaintext order. They do not ({pct(lru('plaintext order (untransposed)'))}). Across 96 lattice ("knight-like") paths the best is {pct(CS_['lattice_real'][0])}. Searching all row orders and directions gives {pct(CS_['anneal_real'])}, the same as ciphers simulated with the row rule ({pct(sum(CS_['anneal_model']) / len(CS_['anneal_model']))}). Both are far below Z408.</td></tr>
<tr><td>Section 1 vs sections 2–3</td><td><span class="v ok">Supported</span></td><td>Section 1 is stricter: row-avoidance coefficient {sec1['same_row']} vs {sec23['same_row']}, least-recently-used preference +{sec1['lru']} vs +{sec23['lru']}. Likelihood-ratio {CSEC['LR']:.1f} on 4 df, p ≈ {CSEC['p_chi2_df4']:.3f}; bootstrap p &lt; 0.02.</td></tr>
<tr><td>Order in which the sections were enciphered</td><td><span class="v part">Suggestive</span></td><td>The choice model fits best if section 2 was written before section 1 (ΔLL = +{CAL2['real']['c2']:.1f} for order 2→1→3, +{CAL2['real']['c']:.1f} for rows 10–20 then 1–9). Simulated normal-order ciphers almost never do that well (0 of 100 and 5 of 100). This matches Jarl's finding that cycles look best with the cipher shifted 11 rows down. Several orders were tried, so this is a lead, not a result.</td></tr>
<tr><td>9 rows without repeats; Jarl's 26 row-sized chunks; first repeat at position 19</td><td><span class="v ok">Explained</span></td><td>Same row rule. The fitted model gives {B['rows with no repeated symbol']['model']['mean']:.1f} repeat-free rows (p = {B['rows with no repeated symbol']['model']['p_ge']:.2f}), {B['starts whose longest non-repeating run is exactly 17']['model']['mean']:.0f} of the 26 chunks, and a first repeat at {B['position of first repeated symbol']['model']['mean']:.0f}. Random homophones would give 1.4 rows, 6 chunks, position 10.</td></tr>
<tr><td>The pivots</td><td><span class="v no">Still unexplained</span></td><td>Zodiac's transposed plaintext grid holds exactly {PIV['letter_level_pivots']} pivot-shaped letter patterns (OSE/OSE+A, ENE/ENE+O). Both kept identical symbols: about 1 in {p_both_u:,.0f} (uniform choice) or 1 in {p_both_w:,.0f} (his own symbol frequencies). They do not come from the transposition, and neither the row rule nor cycling produces them (≈0.01 per simulated cipher). He did not generally preserve visible repeats either: {pat['horizontal trigram']['preserved'] + pat['vertical trigram']['preserved']} of {pat['horizontal trigram']['letter_repeats'] + pat['vertical trigram']['letter_repeats']} repeated letter trigrams kept their symbols, about the {pat['horizontal trigram']['expected'] + pat['vertical trigram']['expected']:.1f} chance predicts. Luck or a deliberate one-off; the data cannot tell.</td></tr>
<tr><td>Symbols that avoid the middle 8 rows</td><td><span class="v ok">Explained (chance + plaintext)</span></td><td>Random homophones on Zodiac's plaintext leave {regc['null_n_avoiders_mean']:.1f} symbols absent from rows 7–14 (observed {regc['n_avoiders']}, p = {regc['p_n_avoiders']:.2f}). The letters W and Y never fall in those rows, so their 4 symbols are absent automatically. Once the band itself is chosen after the fact, p = {REGU['cipher grid']['p_best_band']:.2f} even against plain shuffles. Untransposed version: {regu['n_avoiders']} vs {regu['null_n_avoiders_mean']:.1f}.</td></tr>
<tr><td>Period-19 bigram peak (and mirrored period 15)</td><td><span class="v part">Mostly explained</span></td><td>{PER['p19_occ_ptadj']} of the {PER['p19_occ_total']} repeated period-19 bigram occurrences are plaintext neighbours. Given the plaintext, the expected count rises from {B['period-19 bigram repeats']['pre']['mean']:.1f} (shuffles) to {B['period-19 bigram repeats']['cond']['mean']:.1f}. The observed 37 is still ~9 too high (p ≈ {B['period-19 bigram repeats']['model']['p_ge']:.2f} under the row-rule model), mostly from TH/HE/HA. There is no general context habit (p = {CTX['previous plaintext letter']['p_cond']:.2f}).</td></tr>
<tr><td>Kasiski spike at shift 78</td><td><span class="v ok">Explained</span></td><td>Shift 78 maps to plaintext distance 5 (9 of the 18 doublets). With random homophones, 78 already has the highest expected doublet count of all 170 shifts ({k78['null_mean']:.1f} vs a typical 5.0). The leftover excess is within look-elsewhere noise (p = {PER['kasiski_max_z_p']:.2f}).</td></tr>
<tr><td>"+" avoids prime positions, "+" does not cycle, "+" is the most common duplicate in rows</td><td><span class="v ok">Explained</span></td><td>"+" is the only symbol for H (24 H's). Its positions are fixed by the plaintext and the transposition, it has nothing to cycle with, and the row rule cannot avoid it. Only 1 of 24 on a prime has p = {S['plus_primes']['p_le1']:.3f}: a property of where the H's fall, not a design.</td></tr>
<tr><td>Repeating trigrams FB-backwards-C, |-●-F; box corners</td><td><span class="v ok">Chance</span></td><td>Horizontal repeats of letter trigrams in the transposed grid: {pat['horizontal trigram']['preserved']} of {pat['horizontal trigram']['letter_repeats']} kept their symbols ({pat['horizontal trigram']['expected']:.2f} expected, p = {pat['horizontal trigram']['p_hi']:.2f}). Repeated L-shaped "box corners" in the cipher: {BOX['obs']}, vs {BOX['cond_mean']:.1f} expected (p = {BOX['p']:.2f}).</td></tr>
<tr><td>Hyphens at both ends of row 10</td><td><span class="v part">Plausible</span></td><td>Both are S. The right-hand one is the S of the literal LIFE IS, which sits outside the transposed stream. It is one of only 6 avoidable same-row repeats in the whole cipher, so it may have been written at a different moment. Whether it was meant as a marker cannot be tested.</td></tr>
<tr><td>Top/bottom-half and even/odd bigram biases</td><td><span class="v no">Not explained</span></td><td>Both p ≈ 0.005 given the plaintext, and the row rule does not help. They were picked out of many possible splits, so chance is the most likely reading.</td></tr>
<tr><td>Last two rows (words reversed)</td><td><span class="v no">Not explained</span></td><td>LIFE, BE, AN, ONE, IN, PARADICE are reversed; WILL, EASY, DEATH are not. No rule found (see also von zur Gathen 2023).</td></tr>
</tbody></table>

<h2 id="data">2 · Data, method and reference models</h2>
<p><b>Cipher.</b> The 340 symbols are in the ASCII coding of doranchak's Zodiac font (identical to the copy in <a href="https://github.com/doranchak/zodiac-cipher-explorer">zodiac-cipher-explorer</a>/zodiac.js, 340/340). <b>Plaintext and key</b> are the solved ones (Oranchak, Blake, Van Eycke 2020): 63 symbols for 21 letters, with Zodiac's own slips kept (FAN, BRINGO, BECAASE, SOOHER, PARADLCE, WORV, VNOW). <b>Transposition</b>: sections 1 and 2 are 9×17 blocks; plaintext letter k sits at row k mod 9, column 2k mod 17. In section 2 the literal LIFE IS (row 10, columns 12–17) is skipped, and the row-15 copy slip is reproduced. Rows 19–20 are plain text with reversed words. The rebuilt map reproduces both untransposed transcriptions exactly (<code>work/z340lib.py</code> asserts this).</p>
<p><b>Why the solution changes the tests.</b> Before 2020 every observation could only be compared with <i>shuffles</i> of the 340 symbols. With the key and plaintext known, each observation can be split into three parts. (1) The plaintext and the transposition: positions of letters are fixed. (2) Zodiac's homophone choices: which of a letter's symbols went into each of that letter's cells. (3) Chance. Three reference distributions do this split:</p>
<ul>
<li><b>Shuffle</b>: all 340 symbols permuted (the pre-solution test).</li>
<li><b>Random homophones</b>: Zodiac's plaintext, transposition and key fixed; each letter's actual symbols are randomly permuted among that letter's cells (symbol counts preserved). Whatever survives this null is due to <i>how he chose homophones</i>.</li>
<li><b>Row-rule model</b>: a conditional-logit model of each choice, fitted to Z340 (§3), simulated 3,000 times. Whatever survives <i>this</i> is not explained by his homophone habits either.</li>
</ul>
<p><b>Cycle measure.</b> For each letter with ≥2 symbols, walk through its occurrences in a chosen reading order. Once all of its symbols have appeared, count how often the next symbol is the <i>least recently used</i> one (LRU rate). Strict cycling gives 100%. Random choice gives about {pct(nullmean)} for Z340's key (it depends on the number of homophones). Z408 scores {pct(z408)} overall: {pct(z408p1)} and {pct(z408p2)} in parts 1 and 2, and {pct(z408p3)} in part 3, where its cycles are known to collapse. The report also uses perfect 2-symbol cycles and alternation scores (<code>results/cycles_orders.json</code>). They agree.</p>

<h2 id="rule">3 · What happened to the homophone cycles: the row rule</h2>
<h3>3.1 The signal: no repeats within a row of the final grid</h3>
<p>Take every pair of cells that hold the same plaintext letter and ask how often they carry the same symbol. Compare that with random homophones. Only the <b>row of the final cipher grid</b> matters. Same row: {RW['same row (cipher grid)']['obs']} pairs vs {RW['same row (cipher grid)']['exp']:.1f} expected (z = {RW['same row (cipher grid)']['z']}). Adjacent rows: {RW['adjacent rows, same col or any']['obs']} vs {RW['adjacent rows, same col or any']['exp']:.1f} (z = {RW['adjacent rows, same col or any']['z']}). Further apart: no effect. Same column, same diagonal, same anti-diagonal, and the rows of the <i>untransposed</i> text show nothing (z between −1.3 and +0.7; <code>results/coselect.json</code>).</p>
<div class="fig">{CH_ROWS}<div class="cap">Share of same-letter cell pairs that carry the same symbol, by row distance in the final grid. Pairs are counted over all letters (single-symbol letters such as H = "+" are always "same"). Excluding them: {ROWM['obs']} same-row repeats vs {ROWM['exp']:.1f} ± {ROWM['sd']:.1f} expected. Section 1: <b>0 of 70</b> opportunities (13.8 expected). Sections 2–3: 6 of 97 (20.3 expected). One of those six involves the literal LIFE IS.</div></div>
<p>So the encipherment was done <b>after</b> the transposition, on the final 9×17 grids, by someone looking along rows. A sliding window of 17 in writing order does not fit better than grid rows (coefficient {S['choice_window']['win16']['coef']['win16']}, ΔLL +{S['choice_window']['win16']['ll'] - S['choice_window']['base']['ll']:.2f}). The rule is tied to rows, not to "the last 17 symbols".</p>

<h3>3.2 A model of each choice</h3>
<p>Each of the 273 enciphered cells whose letter has ≥2 symbols is a choice among that letter's symbols. A conditional-logit model gives every candidate symbol a score from what had already been written: <i>already used for this letter in the same row</i>, <i>in the row above</i>, <i>least recently used</i>, <i>most recently used</i>, <i>same symbol as the last time this plaintext bigram occurred</i>, plus a popularity term per symbol. Fitted in normal reading order (log-likelihood {CM['cipher rows (L→R, top→bottom)']['full']['ll']:.1f} vs {CM['cipher rows (L→R, top→bottom)']['full']['ll_uniform']:.1f} for uniform choice):</p>
<table class="data"><thead><tr><th>Feature</th><th class="num">Coefficient</th><th>Meaning</th></tr></thead><tbody>
<tr><td>already used for this letter in the same row</td><td class="num">{ctl['same_row']}</td><td>chosen e<sup>{ctl['same_row']}</sup> ≈ {1/2.718281828**ctl['same_row']:.0f}× less often</td></tr>
<tr><td>used for this letter in the row above</td><td class="num">{ctl['row_above']}</td><td>≈ {1/2.718281828**ctl['row_above']:.1f}× less often</td></tr>
<tr><td>least recently used symbol of the letter</td><td class="num">+{ctl['lru']}</td><td>mild cycling preference (≈ {2.718281828**ctl['lru']:.1f}×)</td></tr>
<tr><td>most recently used symbol of the letter</td><td class="num">{ctl['mru']}</td><td>avoids immediate reuse</td></tr>
<tr><td>same symbol as the previous occurrence of the plaintext bigram</td><td class="num">{ctl['bigram_ctx']}</td><td>no word/bigram memory</td></tr>
</tbody></table>
<p>Fitted separately, <b>section 1</b> (rows 1–9) shows a much stricter version: same-row {sec1['same_row']}, row above {sec1['row_above']}, LRU +{sec1['lru']}. <b>Sections 2–3</b> show same-row {sec23['same_row']}, row above {sec23['row_above']}, LRU +{sec23['lru']}. The split model is better by LR = {CSEC['LR']:.1f} (4 df, p = {CSEC['p_chi2_df4']:.4f}). Ciphers simulated from the pooled model never reached it (bootstrap mean {CSEC['boot_LR']['mean']:.1f}, 95th percentile {CSEC['boot_LR']['q95']:.1f}). Zodiac was careful in section 1 and looser later. That mirrors Z408, whose cycles collapse in part 3.</p>

<h3>3.3 No reading order restores Z408-style cycles</h3>
<div class="fig">{CH_ORDERS}<div class="cap">Least-recently-used rate in different reading orders. Random choice gives about {nullmean:.2f}. Z340's best natural orders reach 0.45; Z408 reaches 0.73 overall and 0.85–0.94 in parts 1–2. Hover for values. {len(CO['orders'])} orders in total are listed in <code>results/cycles_orders.json</code>.</div></div>
<p>If Zodiac had cycled in plaintext order and then transposed, the cycles would still be there in plaintext order. They are not ({pct(lru('plaintext order (untransposed)'))}, random {pct(nullmean)}). If he had cycled along the rows he wrote, cipher order would be near 100%; it is {pct(lru('cipher rows (normal reading)'))}. The modest cipher-order signal (z = {CO['orders']['cipher rows (normal reading)']['z']['lru']}) is what the row rule produces by itself (simulations: 0.30–0.44 depending on the variant, §3.4). Two broader searches look for a hidden order. Both are run on Z340 and on control ciphers with the same plaintext and key, so the search's own power to overfit is measured:</p>
<div class="fig">{CH_SEARCH}<div class="cap">Best LRU rate found by (top) 96 lattice paths per 9×17 section, step k → (a·k mod 9, b·k mod 17), which include the knight's path and every "diagonal" path; and (bottom) 5,000 steps of simulated annealing over the order and direction of the 20 rows. Dots: 30 random-homophone ciphers (orange) and 30 row-rule ciphers (aqua). Triangle: Z340. Z340's {CS_['anneal_real']:.2f} is what the row rule gives; Z408 already scores {z408:.2f} without any search.</div></div>

<h3>3.4 Which rule fits everything at once?</h3>
<p>Thirteen candidate rules, each applied 300 times to Zodiac's grid and key. A cell is green when Z340's value lies inside the rule's central 95% range, red when it does not (hover for the range). Strict cycling in either order fails badly. Random choice fails every row statistic. Avoiding the current row and the row above, with otherwise random choice, fits most columns. It misses the cycle score slightly and the period-19 bigram count and the pivots clearly. The fitted conditional-logit model (§3.2) is the version used in the battery of §6.</p>
{pol_table()}
<p class="small">LRU = least-recently-used rate; usage χ² = how unevenly each letter's symbols are used (Z340 {S['evenness']['z340']:.1f} on 42 df: more even than random, p = 0.014, but far less even than Z408's 6.3 on 31 df).</p>

<h3>3.5 Which section came first?</h3>
<p>The model can also be fitted with the cells taken in other writing orders. The "least recently used" and "most recently used" terms depend on what was written before, so they reveal where cycles join up. Starting the writing at each row in turn (and wrapping round) gives the best fit when the writing starts at row 10–12, the top of section 2:</p>
<div class="fig">{CH_ROT}<div class="cap">Log-likelihood of the choice model when the 20 rows are written starting at row s and wrapping round. Ciphers simulated in normal order show a best-minus-row-1 margin of {sum(S['choice_rotscan']['sim_margins']) / len(S['choice_rotscan']['sim_margins']):.1f} on average (95th percentile {sorted(S['choice_rotscan']['sim_margins'])[int(.95 * len(S['choice_rotscan']['sim_margins'])) - 1]:.1f}). Z340's margin is {max(rot) - rot[0]:.1f}.</div></div>
<p>Allowing section-specific rule strengths, the order <b>section 2 → section 1 → section 3</b> fits better than 1 → 2 → 3 by ΔLL = {CAL2['real']['c2']:.1f}. In 100 ciphers simulated in normal order the difference averaged {CAL2['c2']['mean']:.1f} ± {CAL2['c2']['sd']:.1f} and never reached {CAL2['real']['c2']:.1f}. The simpler "rows 10–20 then 1–9" gains {CAL2['real']['c']:.1f} (p = {CAL2['c']['p']:.2f}). A plain memory reset at row 10 gains nothing ({CAL2['real']['b']:.2f}). Jarl Van Eycke found in 2018, without the key, that "decreasingly random cycles … peak when the cipher is shifted 11 rows downwards". That is the same seam. The likely reading is that the cycle-like state at the end of section 2 runs on into the top of section 1, so section 2 may have been enciphered first. About six orders were compared, so treat this as a lead.</p>
<p class="small">Leave-one-row-out check of the Encyclopedia note "removing row 14 improves perfect cycles": dropping any single row changes Z340's count of perfect same-letter 2-cycles from 5 to between 2 and 9. Rows 13–15 give the largest gains (row 15 holds Zodiac's copy slip), but this is within the scatter of such scans.</p>

<h2 id="pivots">4 · The pivots</h2>
<div class="twogrid"><div><div class="small">Cipher (pivots coloured; black outline = corner)</div>{piv_grid('cipher')}</div><div><div class="small">Transposed plaintext under the same cells</div>{piv_grid('plain')}</div></div>
<p>Pivot 1: corner at row {pv1['corner_rc'][0]}, column {pv1['corner_rc'][1]} (position {pv1['pos']}), trigram {zf(pv1['symbols'])} read both left-to-right and top-to-bottom, letters <b>{pv1['letters']}</b> + corner {pv1['corner_letter']}. Pivot 2: corner at row {pv2['corner_rc'][0]}, column {pv2['corner_rc'][1]} (position {pv2['pos']}), {zf(pv2['symbols'])} = <b>{pv2['letters']}</b> + corner {pv2['corner_letter']}. In the message, the horizontal arms are plaintext letters {', '.join(map(str, pv1['pt_h']))} and {', '.join(map(str, pv2['pt_h']))}. The vertical arms are {', '.join(map(str, pv1['pt_v']))} and {', '.join(map(str, pv2['pt_v']))}. Every pair of matching cells lies on one anti-diagonal, 26, 52 or 78 letters apart in the plaintext; the top cell of pivot 1 is the one exception, being the last row of section 1. Unfolded, pivot 1's letters come from SO<b>O</b>HER, BECAU<b>S</b>E, HAV<b>E</b>, P<b>O</b>INT, HA<b>S</b>, WH<b>E</b>RE and SL<b>A</b>VES. Pivot 2's come from "BECAUSE <b>E</b> NOW", <b>E</b>NOUGH, SLAV<b>E</b>S, PARADIC<b>E</b>, WHE<b>N</b>, EVERYON<b>E</b> and F<b>O</b>R. The message itself has no pattern there.</p>
<ul>
<li><b>The transposition does not make pivots.</b> doranchak's earlier test ciphers already suggested this (video {ts(452, '7:32')}). Here it is exact: the transposed plaintext grid contains exactly {PIV['letter_level_pivots']} pivot-shaped letter patterns, and the two cipher pivots are those two.</li>
<li><b>Both survived encipherment.</b> With uniform choice that has probability 1/{1/pv1['p_uniform']:.0f} × 1/{1/pv2['p_uniform']:.0f} = 1 in {p_both_u:,.0f}, the figure in the video. With Zodiac's actual symbol frequencies it is 1/{1/pv1['p_usage']:.0f} × 1/{1/pv2['p_usage']:.0f} = 1 in {p_both_w:,.0f}.</li>
<li><b>His habits do not make pivots.</b> The pivot cells sit in different rows, so the row rule cannot force matches; if anything, avoiding the row above works against pivot 1. None of the 13 simulated rules gives more than 0.03 pivots per cipher, and the fitted model gives 0.01.</li>
<li><b>No general highlighting.</b> If Zodiac had deliberately preserved repeated letter patterns he could see in his grid, other repeats would have survived too. Of the 14 horizontal and 14 vertical repeats of letter trigrams in the grid, {pat['horizontal trigram']['preserved']} and {pat['vertical trigram']['preserved']} kept identical symbols. Chance predicts {pat['horizontal trigram']['expected']:.2f} and {pat['vertical trigram']['expected']:.2f}. The two horizontal ones are exactly the "false clue" trigrams of the video (FEE, EVF). Smaller L-shapes ("box corners", arms of 2): {pat['box corner (arms of 2)']['letter_patterns']} letter patterns, {pat['box corner (arms of 2)']['preserved']} preserved (the inner parts of the pivots), {pat['box corner (arms of 2)']['expected']:.2f} expected.</li>
<li><b>No positional mechanism.</b> Pivot pairs share an anti-diagonal and a checkerboard colour. Across the whole cipher, same-letter cells on the same anti-diagonal share a symbol no more often than chance (z = +0.7), and same colour only weakly (z = +1.9, p = 0.04).</li>
</ul>
<p><b>Verdict.</b> The pivots are a genuine 1-in-10,000-ish event given Zodiac's plaintext, transposition and key, and no mechanism found here produces them. Two readings remain: luck (the patterns were noticed <i>because</i> they were rare, so the probability overstates the surprise), or a one-off deliberate choice when Zodiac saw OSE/OSE and ENE/ENE in his grid. The ciphertext alone cannot decide between them. The period-39 bigram peak and the pivots' "positions 195 and 234 are 39 apart" are the same geometry: corner to corner is 2 rows + 5 columns = 39 cells.</p>

<h2 id="regions">5 · Symbols that avoid the middle rows</h2>
<p>The video ({ts(695, '11:35')}) highlights ten symbols ({zf(')13:>CHPWk')}) that never occur in rows 7–14, and another set that avoids the middle of the untransposed text. With the key known, the test is: given where each letter sits, how many symbols would avoid rows 7–14 if Zodiac had picked his homophones at random?</p>
<table class="data"><thead><tr><th></th><th class="num">Symbols (used ≥2×) absent from rows 7–14</th><th class="num">Random homophones, same plaintext</th><th class="num">p</th><th class="num">Band chosen after the fact: p</th></tr></thead><tbody>
<tr><td>Cipher grid</td><td class="num">{regc['n_avoiders']} <span class="small">{E(' '.join(regc['avoiders']))}</span></td><td class="num">{regc['null_n_avoiders_mean']:.1f}</td><td class="num">{regc['p_n_avoiders']:.2f}</td><td class="num">{regc['p_best_band']:.2f} <span class="small">(shuffles: {REGU['cipher grid']['p_best_band']:.2f})</span></td></tr>
<tr><td>Untransposed grid</td><td class="num">{regu['n_avoiders']} <span class="small">{E(' '.join(regu['avoiders']))}</span></td><td class="num">{regu['null_n_avoiders_mean']:.1f}</td><td class="num">{regu['p_n_avoiders']:.2f}</td><td class="num">{regu['p_best_band']:.2f} <span class="small">(shuffles: {REGU['untransposed grid']['p_best_band']:.2f})</span></td></tr>
</tbody></table>
<p>There is nothing to explain beyond chance. A symbol used n times misses a band covering 40% of the grid with probability ≈ 0.6<sup>n</sup>. Z340 has many symbols used 2–5 times, so about ten such absences are normal. Four of the ten (W, {zf(')')}, {zf('C')}, {zf('3')}) are forced, because the plaintext letters <b>W and Y never land in rows 7–14</b>: their positions mod 9 happen to avoid those rows of each section. Even before the solution, the band effect was not significant once the band's choice is accounted for. The real cipher's most extreme band is <i>less</i> extreme than the best band of a typical shuffle (p = {REGU['cipher grid']['p_best_band']:.2f}), because the row rule spreads symbols out. Sam Blake's "enciphered from the top and bottom at once" order gives a weaker cycle signal than ordinary reading (LRU {lru('top/bottom interleave (1,20,2,19,...)'):.2f} vs {lru('cipher rows (normal reading)'):.2f}), so it is not supported either. Try other bands in the visualizer (overlay "symbols absent from a band").</p>

<h2 id="others">6 · Other observations from the video and the Encyclopedia</h2>
<p>Each observation is measured three ways: against shuffles (what was possible before 2020), against random homophones on Zodiac's plaintext, and against the fitted row-rule model. p-values are one-sided in the direction of the observation, from 3,000 simulations each.</p>
{bat_table()}
<h3>6.1 Period 19, mirrored period 15, period 39</h3>
<p>The knight's move puts plaintext neighbours one row down and two columns right: 19 cells later in the cipher, or 15 cells later once the rows are mirrored. Of the {PER['p19_occ_total']} occurrences of repeated period-19 bigrams, {PER['p19_occ_ptadj']} are plaintext neighbours. That is why period 19 is the expected peak (25.7 with random homophones, against about 20–21 at other periods). The observed 37 is about +3σ above that, and above the row-rule model (p = {B['period-19 bigram repeats']['model']['p_ge']:.3f}). The extra comes from a few pairs next to H: TH used only {zf('G')} {zf('(')} {zf(';')} of the six T symbols (10 times), HE only {zf('B')}/{zf('4')}/{zf('|')}, HA mostly {zf('l')}. Same plaintext bigram → same symbol pair: {PTG['same pt bigram -> same symbol pair (pairs of occurrences)']['obs']} vs {PTG['same pt bigram -> same symbol pair (pairs of occurrences)']['mean']:.1f} expected (p = {PTG['same pt bigram -> same symbol pair (pairs of occurrences)']['p_hi']:.3f}). A general test of whether a letter's symbol depends on the neighbouring plaintext letter is negative (G-test p = {CTX['previous plaintext letter']['p_cond']:.2f} for the previous letter, {CTX['next plaintext letter']['p_cond']:.2f} for the next). So this is a small habit around "+" or luck, amplified by the fact that period 19 was singled out <i>because</i> it was the peak.</p>
<div class="fig">{CH_PER}<div class="cap">Repeated bigrams at every period (cipher read in rows), against the random-homophone expectation for Zodiac's plaintext. Hover for values.</div></div>
<h3>6.2 The Kasiski spike at shift 78</h3>
<p>A step of 78 cells is 5 rows down and 7 columns left. Inside a 9×17 section that is exactly <b>+5 letters</b> in the plaintext. {k78['pt_offsets'].get('5', 0)} of the 18 doublets are such pairs. With random homophones, shift 78 has the highest expected doublet count of all shifts ({k78['null_mean']:.1f}; the average shift has 5.0), because many plaintext letters repeat at distance 5 and some of those letters have a single symbol. The rest of the spike is ordinary noise: a z-score this high at some shift among the 170 occurs in {pct(PER['kasiski_max_z_p'])} of random-homophone ciphers. Bart Wenmeckers' related widths 39 and 78 and the "pivots at period 39" come from this same geometry and from the pivots (§4).</p>
<div class="fig">{CH_KAS}<div class="cap">Same-symbol pairs at each shift (Kasiski), against the random-homophone expectation given Zodiac's plaintext and transposition.</div></div>
<h3>6.3 Smaller items</h3>
<ul>
<li><b>"+" on primes, "+" average position 171, "+" does not cycle, "+" duplicated in rows</b> (Dan Johnson, Jarl, vtschoir): "+" is H's only symbol. Everything about it is a fact about the 24 H's of the plaintext after transposition. 14 of its positions are even, and 7 of the 10 odd ones are multiples of 3, which leaves 1 prime (hypergeometric p = {S['plus_primes']['p_le1']:.3f}).</li>
<li><b>The repeated trigrams {zf('FBc')} and {zf('|5F')}</b>, the second "in the same columns, 8 lines apart" (Tahoe27): letters FEE and EVF repeat in the transposed grid. F and V have one symbol each, so the chance of the symbols matching was 1/5–1/6 for EVF and about 1/25 for FEE. Among 14 such letter repeats, two matches is unremarkable (p = {pat['horizontal trigram']['p_hi']:.2f}).</li>
<li><b>Box corners</b> ({ts(544, '9:04')}): {zf('|')} above {zf('*')} with {zf('-')} beside it, and the 180°-rotated copy in rows 19–20, are letters E, A, S in both places ({E(' / '.join(BOX['video_pair_letters']))}). Repeated L-trominoes of symbols occur {BOX['obs']} times in Z340 vs {BOX['cond_mean']:.1f} expected with random homophones (p = {BOX['p']:.2f}). The O and C two cells away are a further after-the-fact match.</li>
<li><b>Hyphens in row 10</b> ({ts(359, '5:59')}): row 10 reads SAASOHOSHAC + LIFEIS. Its four S's got {zf('-')} {zf('U')} {zf('J')} {zf('-')}. The duplicate breaks the row rule, but the second {zf('-')} is the S of LIFE IS, which is not part of the transposed stream and was probably written at another moment. Whether the matching ends were meant as a section marker cannot be tested.</li>
<li><b>Top/bottom-half and even/odd bigram biases</b> (doranchak, daikon): with the plaintext known they are still unusual (p ≈ 0.004–0.007 under all three references). The row rule does not create them, and section-specific rule strength does not either. They were found among many possible ways of cutting the cipher, so they are filed as unexplained, probably chance.</li>
<li><b>Last two rows</b>: EFIL WILL EB NA EASY ENO NI ECIDARAP DEATH. Six words reversed, three not, with no length or position rule. Joachim von zur Gathen (2023) counts the same three-forward, six-backward split.</li>
<li><b>Coincidences that need no test</b>: "BOUTME" read in both sections (rando), the F/K mirror symmetry (GC), the AEN letters of the pivots (Sam Fisher; A, E and N are among the most common letters). These are post-hoc matches on a 340-cell text and carry no information about the method.</li>
</ul>

<h2 id="viz">7 · Interactive visualizer and cycle explorer</h2>
<p class="small">Click a symbol to highlight it (dark) and the other symbols of the same letter (light). "Untransposed" shows the cells in plaintext order. Overlays: red = the {len(viol)} avoidable same-row repeats; orange = pivots, aqua = box corners; purple = symbols absent from a chosen band of rows (band hatched). The step slider replays a writing order cell by cell.</p>
<div class="ctl">
<label>View <select id="vview"><option value="cipher">cipher grid</option><option value="untr">untransposed (plaintext order)</option></select></label>
<label><input type="checkbox" id="vlet" checked> letters</label>
<label>Overlay <select id="vover"><option value="none">none</option><option value="viol">avoidable same-row repeats</option><option value="piv">pivots and box corners</option><option value="band">symbols absent from a band</option></select></label>
<span id="bandctl" style="display:none">rows <input id="b0" type="number" min="1" max="20" value="7" style="width:48px"> to <input id="b1" type="number" min="1" max="20" value="14" style="width:48px"></span>
<button id="vclear">clear selection</button>
</div>
<div class="ctl"><label>Reading/writing order <select id="vorder"></select></label>
<label>step <input id="vstep" type="range" min="1" max="340" value="340" style="width:200px"> <span id="vstepv">all</span></label>
<label>Letter <select id="vletter"></select></label></div>
<div id="vgrid"></div>
<div id="bandinfo" class="small" style="margin-top:6px"></div>
<div id="vinfo" class="callout" style="margin-top:8px"></div>
<div class="small" id="vlru"></div>
<div id="vseq" style="margin:6px 0;line-height:28px"></div>
<div class="small" id="selftest"></div>

<h2 id="coder">8 · Encoder / decoder</h2>
<h3>Encipher text the Z340 way</h3>
<p class="small">Uses Zodiac's Z340 key. K becomes V, as he did in WORV and VNOW; J, Q, X and Z have no symbol and are dropped. Full 153-letter blocks get the knight's-move transposition and the remainder is written row by row. Homophone rules: random, Z408-style strict cycling in plaintext order, strict cycling along the rows, or Zodiac's Z340 row rule (avoid symbols already used for the letter in this row and the row above). The stats line lets you compare the result's fingerprint with Z340's.</p>
<textarea id="etext" rows="4" style="width:100%;box-sizing:border-box">I HOPE YOU ARE HAVING LOTS OF FUN IN TRYING TO CATCH ME THAT WASNT ME ON THE TV SHOW WHICH BRINGS UP A POINT ABOUT ME I AM NOT AFRAID OF THE GAS CHAMBER BECAUSE IT WILL SEND ME TO PARADICE ALL THE SOONER BECAUSE I NOW HAVE ENOUGH SLAVES TO WORK FOR ME WHERE EVERYONE ELSE HAS NOTHING WHEN THEY REACH PARADICE SO THEY ARE AFRAID OF DEATH I AM NOT AFRAID BECAUSE I KNOW THAT MY NEW LIFE WILL BE AN EASY ONE IN PARADICE DEATH</textarea>
<div class="ctl"><label>Rule <select id="epolicy"><option value="rowrule">Zodiac's Z340 row rule</option><option value="random">random</option><option value="cycle-pt">strict cycling in plaintext order (Z408 style)</option><option value="cycle-row">strict cycling along rows</option></select></label>
<label><input type="checkbox" id="etrans" checked> knight's-move transposition</label><label>seed <input id="eseed" type="number" value="1" style="width:70px"></label><button id="ego">Encipher</button></div>
<div id="eout" style="margin:6px 0"></div>
<div class="small" id="estats"></div>
<textarea id="eascii" rows="4" style="width:100%;box-sizing:border-box;margin-top:6px" readonly></textarea>
<h3>Decode (Z340 key)</h3>
<p class="small">Paste symbols in the font's ASCII coding (prefilled with Z340). Left: the letter under each symbol, in cipher order. Right: the same letters untransposed. A 340-symbol input uses Zodiac's exact Z340 scheme (knight's move in two 9×17 sections, LIFE IS skipped, the row-15 slip, reversed words in the last two rows); other lengths use a generic knight's-move untransposition.</p>
<textarea id="dtext" rows="6" style="width:100%;box-sizing:border-box"></textarea>
<div class="ctl"><button id="dgo">Decode</button></div>
<div class="twogrid"><pre id="dplain"></pre><pre id="duntr"></pre></div>

<h2 id="transcription">9 · Transcription and full key</h2>
<div class="twogrid">
<div><div class="small">Cipher (ASCII font coding), rows 1–20</div><pre>{E(rows_txt(z.C))}</pre></div>
<div><div class="small">Plaintext letter of each cell (as enciphered)</div><pre>{E(rows_txt(z.P))}</pre></div>
<div><div class="small">Cipher untransposed (plaintext order)</div><pre>{E(rows_txt(z.CU))}</pre></div>
<div><div class="small">Plaintext in reading order</div><pre>{E(rows_txt(z.PU))}</pre></div>
</div>
<p>Solution with word breaks and Zodiac's spelling: I HOPE YOU ARE HAVING LOTS OF FAN IN TRYING TO CATCH ME THAT WASNT ME ON THE TV SHOW WHICH BRINGO UP A POINT ABOUT ME I AM NOT AFRAID OF THE GAS CHAMBER BECAASE IT WILL SEND ME TO PARADLCE ALL THE SOOHER BECAUSE E NOW HAVE ENOUGH SLAVES TO WORV FOR ME WHERE EVERYONE ELSE HAS NOTHING WHEN THEY REACH PARADICE SO THEY ARE AFRAID OF DEATH I AM NOT AFRAID BECAUSE I VNOW THAT MY NEW [LIFE IS] LIFE WILL BE AN EASY ONE IN PARADICE DEATH</p>
<h3>Letter → symbols</h3>
<table class="data" id="keytable"><thead><tr><th>Letter</th><th>Symbols (glyph, ASCII code, count)</th><th class="num">Letter count</th></tr></thead></table>
<h3>Symbol → letter</h3>
<table class="data" id="symtable" style="max-width:420px"><thead><tr><th>Glyph</th><th>ASCII</th><th class="num">Letter</th><th class="num">Count</th></tr></thead></table>
<p class="small">Copyable key: {E('; '.join(f"{l}: {' '.join(h)}" for l, h in sorted(z.HOMS.items())))}</p>

<h2 id="video">10 · Topics in the video, with timestamps</h2>
<p class="small"><a href="{YT}">Let's Crack Zodiac – Episode 9 – Odds and Ends</a> (David Oranchak, 9 June 2021, 14:31). The transcript (<code>data/video_ByMe8D9sxo4_transcript.txt</code>, .srt) was made with Whisper large-v3-turbo because YouTube refused the caption download.</p>
<table class="data"><thead><tr><th>Time</th><th>Topic</th><th>Where it is handled here</th></tr></thead><tbody>{video_rows}</tbody></table>

<h2 id="sources">11 · Sources and credits</h2>
<ul class="small">
<li>David Oranchak (doranchak), <a href="{YT}">Let's Crack Zodiac – Episode 9 – Odds and Ends</a>, YouTube 2021, and the video's links: Sam Blake's <a href="https://blog.wolfram.com/2021/03/24/the-solution-of-the-zodiac-killers-340-character-cipher/">Wolfram article</a>, <a href="https://github.com/doranchak/zodiac-killer-ciphers">zodiac-killer-ciphers</a>, Jarl's <a href="https://forum.zodiackillerciphers.com/community/zodiac-cipher-mailings-discussion/z340-multiple-transcription-rectangles/#post-4438">near-complete transposition</a> and <a href="http://zodiackillersite.com/viewtopic.php?p=50807#p50807">row-sized non-repeating segments</a>.</li>
<li><a href="https://zodiackillerciphers.com/wiki/index.php?title=Encyclopedia_of_observations">Encyclopedia of observations</a> (doranchak and contributors). Wikitext saved in <code>data/</code>. Observations tested here are credited there to bentley and Smithy (pivots, 2010), Jarl Van Eycke (row-sized chunks, length-17 spike, cycles shifted 11 rows, regional symbols, row-14 cycles), smokie treats, daikon (period 19, even/odd), Bart Wenmeckers (Kasiski 78, widths 39/78), Dan Johnson (primes), Largo, Mr lowe, Tahoe27, GC, rando, cragle, Sam Fisher (AEN), Dan Olson (FBI, row symmetry), vtschoir (Reddit) and others.</li>
<li>D. Oranchak, S. Blake, J. Van Eycke, <i>The Solution of the Zodiac Killer's 340-Character Cipher</i>, <a href="https://arxiv.org/abs/2403.17350">arXiv:2403.17350</a> (2024). Open questions on pivots, cycles and the 9 rows; LaTeX source in doranchak's 340-paper repository.</li>
<li>J. von zur Gathen, <i>Unicity Distance of the Zodiac-340 Cipher</i>, <a href="https://ecp.ep.liu.se/index.php/histocrypt/article/view/395">HistoCrypt 2023</a>. Irregularities: LIFE IS nulls, the skip, and the reversed words.</li>
<li>H. Raddum, M. Sýs, <i>The Zodiac Killer Ciphers</i>, <a href="https://reference-global.com/download/article/10.2478/v10127-010-0007-8.pdf">Tatra Mt. Math. Publ. 45 (2010)</a>. An early homophone-cycle test on Z340.</li>
<li>Jeanne Anderson (FBI CRRU): the triangle construction of the transposition, described in the paper. The prior study <code>(unresolved)/z340-construction-methods/</code> in this repository covers the hand methods.</li>
<li>Zodiac font and transcription: doranchak, <a href="https://github.com/doranchak/zodiac-cipher-explorer">zodiac-cipher-explorer</a>.</li>
</ul>

<h2 id="files">12 · Files and how to rerun</h2>
<p class="small">All scripts are in <code>work/</code> and run with Python 3.11 + numpy/scipy. Machine-readable results are in <code>results/</code>; <code>summary.json</code> collects them. Order: <code>coselect.py</code>, <code>rowwindow.py</code>, <code>cycles_orders.py</code>, <code>regions.py</code>, <code>regions_uncond.py</code>, <code>run_policies.py 300</code>, <code>ptgrams.py</code>, <code>periodic.py</code>, <code>choice_model.py</code>, <code>choice_calib.py</code>, <code>choice_rotscan.py</code>, <code>choice_seams.py</code>, <code>choice_window.py</code>, <code>choice_sections.py</code>, <code>choice_order_calib2.py 100</code>, <code>model_sims.py 3000</code>, <code>battery.py</code>, <code>context.py</code>, <code>cycle_search.py 30 5000</code>, <code>patterns.py</code>, <code>boxcorners.py</code>, <code>summary.py</code>, then <code>build_report.py</code>. <code>z340lib.py</code> holds the data and the exact transposition map (asserted against both untransposed transcriptions). <code>pivots.py</code> finds pivots. <code>policies.py</code> and <code>choice_model.py</code> implement the homophone rules. The page's interactive parts are in <code>work/report.js</code>, inlined at build time.</p>
</main>
<script>window.D = {json.dumps(DATA, separators=(',', ':'))};</script>
<script>{open(os.path.join(HERE, 'report.js')).read()}</script>
</body></html>
'''
open(os.path.join(ROOT, 'index.html'), 'w').write(html_out)
print('wrote index.html', len(html_out))
