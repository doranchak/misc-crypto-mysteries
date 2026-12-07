"""Build ../index.html from results/*.json, leads.json, report.js and base_style.css."""
import json, os, sys, math, html, collections, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z408lib import *
import svgcharts as SV
E = html.escape
RES = os.path.join(HERE, 'results')
J = lambda n: json.load(open(os.path.join(RES, n)))
st, ng, tr, sl, cp, cm, ch, by = (J('stats.json'), J('ngram_nulls.json'), J('transpo.json'), J('slip_nulls.json'),
                                   J('copytest.json'), J('copymap.json'), J('chaintest.json'), J('bayes.json'))
corp = J('corpus.json')
ana4 = J('anagram_top20000_w4.json'); ana5 = J('anagram_top12000_w5.json')
leads = json.load(open(os.path.join(HERE, 'leads.json'))) if os.path.exists(os.path.join(HERE, 'leads.json')) else {'items': [], 'facts': [], 'notes': ''}
ZF = lambda g: f'<span class="zfont zi">{E(g)}</span>'
num = lambda x, d=0: f'{x:,.{d}f}'.replace('-', '−')
def pfmt(p):
    if p == 0: return '0'
    if p < 1e-3: return f'{p:.1e}'.replace('e-0', '×10<sup>−').replace('e-', '×10<sup>−') + '</sup>'
    return f'{p:.3f}' if p < 0.1 else f'{p:.2f}'

# ------------------------------------------------------------------ data for the page script
CYCS = st['cycles']
cyc = [None] * 408; last = {}
for i, s in enumerate(C):
    L = KEY[s]
    if L in CYCS:
        if L in last:
            c = CYCS[L]; cyc[i] = int(s == c[(c.index(last[L]) + 1) % len(c)])
        last[L] = s
zc = ''.join(open(os.path.join(D, 'z340-untransposed.txt')).read().split()); zp = ''.join(open(os.path.join(D, 'z340-untransposed-pt.txt')).read().split())
k340 = {}
for s, l in zip(zc, zp): k340.setdefault(s, l)
chain_path = ch['obs']['1'][1]
pull = []
for t in range(18):
    i = 390 + t; c = i % 17; r = i // 17
    on_chain = [(rr - 1) * 17 + cc - 1 for rr, cc in chain_path if cc - 1 == c and r == 23]
    if on_chain: pull.append(on_chain[0]); continue
    srcs = [q * 17 + c for q in range(r - 1, -1, -1) if C[q * 17 + c] == C[i]]
    pull.append(srcs[0] if srcs else i)
phr = corp['PH'] / corp['windows']
pattern = st['last_pattern']
data = {'cipher': C, 'plain': P, 'key': KEY, 'homs': {k: v for k, v in HOMS.items()}, 'last': LAST, 'lastp': LASTP,
        'symbols': sorted(SYMS, key=lambda s: (KEY[s], s)), 'cycles': CYCS, 'cyc': cyc, 'chain': chain_path,
        'copymap': {'free': cm['free'], 'column': cm['column']}, 'pulldown': pull, 'pattern': pattern,
        'key340': k340, 'phrate': f'1 in {round(1 / phr):,}'}

# ------------------------------------------------------------------ helpers for figures
def stack_rows():
    """rows 8, 16, 24 (last row of each mailed part) aligned, with same-column matches marked"""
    R = ROWS; out = ['<table class="stack"><tr><th></th>' + ''.join(f'<th class="num">{c + 1}</th>' for c in range(17)) + '</tr>']
    for r in (7, 15, 23):
        cells = []
        for c in range(17):
            s = R[r][c]
            m = (r == 23 and (s == R[7][c] or s == R[15][c])) or (r != 23 and s == R[23][c])
            cells.append(f'<td class="{"mt" if m else ""}" data-tip="row {r + 1}, column {c + 1}: {E(s)} = {KEY[s]}"><span class="zfont zg2">{E(s)}</span><br><span class="gl2">{P[r * 17 + c]}</span></td>')
        lab = {7: 'Row 8 (end of part 1)', 15: 'Row 16 (end of part 2)', 23: 'Row 24 (end of part 3)'}[r]
        out.append(f'<tr><th>{lab}</th>{"".join(cells)}</tr>')
    out.append('</table>')
    return ''.join(out)

def src_table():
    rows = []
    for t in range(18):
        f, c = cm['free'][t], cm['column'][t]
        fs = '; '.join(f'r{x["row"]} c{x["col"]} ({x["p"] * 100:.0f}%)' for x in f['sources']) or '—'
        cs = '; '.join(f'r{x["row"]} c{x["col"]} ({x["p"] * 100:.0f}%)' for x in c['sources']) or '—'
        rows.append(f'<tr><td class="num">{391 + t}</td><td>{ZF(LAST[t])}</td><td class="mono">{LASTP[t]}</td><td>{fs}</td><td class="num">{f["p_random"] * 100:.0f}%</td><td>{cs}</td><td class="num">{c["p_random"] * 100:.0f}%</td></tr>')
    return ('<div class="tablewrap"><table><tr><th class="num">Pos.</th><th>Symbol</th><th>Key letter</th><th>Copy model (any position): likely sources</th><th class="num">not copied</th>'
            '<th>Copy model (same column only): likely sources</th><th class="num">not copied</th></tr>' + ''.join(rows) + '</table></div>')

def key_table():
    rows = []
    for L in sorted(HOMS):
        rows.append(f'<tr><td class="mono"><b>{L}</b></td><td>{ZF(" ".join(HOMS[L]))}</td><td class="mono small">{E(" ".join(HOMS[L]))}</td><td class="num">{len(HOMS[L])}</td><td class="num">{sum(1 for s in LAST if KEY[s] == L)}</td></tr>')
    return ('<div class="tablewrap"><table><tr><th>Letter</th><th>Z408 symbols</th><th>font codes</th><th class="num">homophones</th><th class="num">in last 18</th></tr>' + ''.join(rows) + '</table></div>')

# ------------------------------------------------------------------ charts
ngsets = ng['sets']
rr = []
kinds = {'Z408 body plaintext windows (as enciphered)': ('Z408 plaintext, 18-letter stretches', 'eng'),
         'Z340 plaintext windows': ('Z340 plaintext, 18-letter stretches', 'eng'),
         'Zodiac letters, random 18-letter windows': ('Zodiac\'s letters, 18-letter stretches', 'eng'),
         'Filler: copied fragments (1-4 symbols) of the body': ('Filler: copied 1–4 symbol fragments', 'fill'),
         'Shuffled EBEORIETEMETHHPITI': ('The same 18 letters, shuffled', 'self'),
         'Filler: symbols drawn with Z408 body frequencies': ('Filler: random symbols (body frequencies)', 'fill'),
         'Filler: 18 symbols drawn uniformly from the 54-symbol key': ('Filler: random symbols (uniform)', 'fill')}
for k, (lab, kind) in kinds.items():
    v = ngsets[k]; rr.append((lab, v['p05'], v['median'], v['p95'], v['frac_le_target'], kind))
chart_ng = SV.range_rows(rr, ng['target']['total'], 'English score (5-gram + word model; higher = more English-like)', 'English scores of 18-letter strings')

hist = corp['hamhist']
chart_ham = SV.log_bars([(k, hist[k]) for k in range(19)], highlight=lambda l, v: l == 0, xlabel='letters that differ from EBEORIETEMETHHPITI', ylabel='corpus windows',
                        title='Hamming distance histogram', tipfmt=lambda l, v: f'{v:,} windows differ in {l} letter{"s" if l != 1 else ""}' + (' (the Z408 solution quoted in a book)' if l == 0 else ''))

KM = 6
def med(name, k):
    v = sorted((c[k] if c[k] is not None else None) for c in sl['sets'][name] if c[k] is not None)
    return v[len(v) // 2] if v else None
slip_series = [('last 18', sl['target'], 'var(--bad)', False),
               ('genuine text, 2% slips', [med('genuine Zodiac text + 2% slips', k) for k in range(KM + 1)], 'var(--series-1)', False),
               ('copied fragments', [med('filler: copied 1-4 symbol fragments', k) for k in range(KM + 1)], 'var(--series-3)', True),
               ('random symbols', [med('filler: random key symbols', k) for k in range(KM + 1)], 'var(--series-2)', True)]
chart_slip = SV.lines(slip_series, list(range(KM + 1)), 'letters the decoder may change (slip budget)', 'best English score', 'Slip budget curves', ylo=40, yhi=160)

ML = by['models']; tg = by['target']
brow = [(ML[k], tg[k], k in (4, 5), f'{ML[k]}: log10 likelihood {tg[k]:.2f}') for k in range(len(ML))]
chart_bayes = SV.hbars(brow, 'log10 probability of the 18 symbols under each model (higher = better explanation)', 'Model comparison')
cls = {}
idx = [1, 3, 4, 5]
for name, L in by['sims'].items():
    cls[name] = collections.Counter(ML[max(idx, key=lambda k: l[k])] for l in L)

cpr = st['cycle_per_row']
chart_cyc = SV.row_bars([(int(r), (v[0] / v[1]) if v[1] else None, f'row {r}: {v[0]} of {v[1]} homophones follow the cycle', int(r) >= 18) for r, v in sorted(cpr.items(), key=lambda x: int(x[0]))], 'Homophone cycling by row')

chart_heat = SV.heat(st['rowmatch'], [str(i + 1) for i in range(24)], 'Same-column symbol matches between rows', special={(7, 23), (23, 7)})

chd = ch['sim']['1']
chart_chain = SV.log_bars([(int(k), v) for k, v in sorted(chd.items(), key=lambda x: int(x[0]))], highlight=lambda l, v: int(l) >= 7, xlabel='longest staircase of same-column sources (columns)', ylabel='simulated rows',
                          title='Staircase null', tipfmt=lambda l, v: f'{v:,} of {ch["sim_n"]:,} simulated genuine rows', obs=(7, 'row 24'))

# ------------------------------------------------------------------ numbers used in the text
T = ng['target']
zl = ngsets['Zodiac letters, random 18-letter windows']
cov = cp
anaex4 = [b[1] for b in ana4['best'][:8]]
anaex5 = [b[1] for b in ana5['best'][:8]]
fams = tr['families']
tr_rows = ''.join(f'<tr><td>{E("as written (no transposition)" if f == "identity" else f)}</td><td class="num">{v["best"][0]:.1f}</td><td class="mono small">{E(v["best"][1])}</td><td class="num">{v["null_median"]:.1f}</td><td class="num">{v["null_max"]:.1f}</td><td class="num">{v["p_ge"]:.2f}</td></tr>' for f, v in sorted(fams.items(), key=lambda x: x[1]['p_ge']))
slip_rows = ''.join(f'<tr><td class="num">{k}</td><td class="mono">{E(sd[1])}</td><td class="mono small">{E(sd[2])}</td><td class="num">{sd[0]:.1f}</td></tr>' for k, sd in J('slipdec_target.json')['18'])
slip17 = ''.join(f'<tr><td class="num">{k}</td><td class="mono">{E(sd[1])}</td><td class="mono small">{E(sd[2])}</td><td class="num">{sd[0]:.1f}</td></tr>' for k, sd in J('slipdec_target.json')['17'])
free = J('freekey.json')
free_h = ''.join(f'<li class="mono">{E(x[1])} <span class="small">({x[0]:.0f})</span></li>' for x in free['hom'][:6])
free['simple'] = [x for x in free['simple'] if not any(w in x[1] for w in ('FUCK', 'SHIT', 'CUNT'))]
free_s = ''.join(f'<li class="mono">{E(x[1])} <span class="small">({x[0]:.0f})</span></li>' for x in free['simple'][:6])
pfit = corp['P_examples']
kfit = corp['K_examples']
leads_rows = ''.join(
    f'<tr><td><b>{E(it["name"])}</b><div class="small">{it["claim"]}</div></td><td class="small">{it["source"]}</td><td class="small">{it["test"]}</td><td><span class="tag {it["tag"]}">{E(it["verdict"])}</span></td></tr>'
    for it in leads['items'])
facts_html = ''.join(f'<li>{f}</li>' for f in leads.get('facts', []))

with open(os.path.join(HERE, 'template.html')) as f: tpl = f.read()
css = open(os.path.join(HERE, 'base_style.css')).read().replace('<style>', '').replace('</style>', '')
js = open(os.path.join(HERE, 'report.js')).read()
V = dict(CSS=css, JS=js, DATA=json.dumps(data, separators=(',', ':')).replace('</', '<\\/'),
         STACK=stack_rows(), SRC_TABLE=src_table(), KEY_TABLE=key_table(),
         CHART_NG=chart_ng, CHART_HAM=chart_ham, CHART_SLIP=chart_slip, CHART_BAYES=chart_bayes, CHART_CYC=chart_cyc, CHART_HEAT=chart_heat, CHART_CHAIN=chart_chain,
         T_TOTAL=f'{T["total"]:.0f}', ZL_GT=f'{(1 - zl["frac_le_target"]) * 100:.1f}',
         WIN=f'{corp["windows"] / 1e9:.2f}', PS=f'{corp["PS"]:,}', PH=f'{corp["PH"]:,}', PH_RATE=data['phrate'], BEST_HAM=str(corp['best_ham_other']), BEST_HAM_N=f'{corp["best_ham_other_n"]:,}',
         K_EX=''.join(f'<li class="mono">{E(x)}</li>' for x in kfit), P_EX=', '.join(f'<span class="mono">{E(x)}</span>' for x in pfit),
         ANA4_N=f'{ana4["n_sets"]:,}', ANA5_N=f'{ana5["n_sets"]:,}', ANA_EX=''.join(f'<li class="mono">{E(x)}</li>' for x in anaex5[:6]),
         ANA_NEAR=str(corp['A_near']), ANA_EXACT=str(corp['A_exact_other']),
         TR_ROWS=tr_rows, TR_N=f'{tr["n_perms"]:,}', TR_NULL=str(tr['nnull']),
         SLIP_ROWS=slip_rows, SLIP17=slip17, FREE_H=free_h, FREE_S=free_s,
         P_CORR=pfmt(cov['p_corr']), P_MAX=pfmt(cov['p_max_samecol']), P_RUN=pfmt(cov['p_run']), P_COV3=pfmt(cov['p_cov3']), P_COV2=pfmt(cov['p_cov2']),
         SIM_N=f'{cov["sim_n"]:,}', CH_N=f'{ch["sim_n"]:,}', CH_P=pfmt(ch['p']['1']), CH_HITS=f'{sum(v for k, v in chd.items() if int(k) >= 7):,}',
         BF_ENG=f'{tg[4] - tg[1]:.1f}', BF_ENG5=f'{tg[4] - tg[2]:.1f}', BF_RAND=f'{tg[4] - tg[3]:.1f}',
         LL_ROWS=''.join(f'<tr><td>{E(ML[k])}</td><td class="num">{tg[k]:.2f}</td><td class="num">{by["target17"][k]:.2f}</td></tr>' for k in range(len(ML))),
         CLS_ROWS=''.join(f'<tr><td>{E(n)}</td>' + ''.join(f'<td class="num">{cls[n].get(ML[k], 0)}</td>' for k in idx) + '</tr>' for n in by['sims']),
         CLS_HEAD=''.join(f'<th class="num">{E(ML[k])}</th>' for k in idx), BY_N=str(len(next(iter(by['sims'].values())))),
         UNI=''.join(f'<tr><td>{E(k)}</td><td class="num">{v:.2f}</td></tr>' for k, v in st['unigram_ll'].items()),
         OV32=str(st['overlap']['Z32'][0]), OV32P=f'{st["overlap"]["Z32"][1]:.2f}', OV13=str(st['overlap']['Z13'][0]), OV13P=f'{st["overlap"]["Z13"][1]:.2f}',
         K340=''.join(k340.get(s, '?') for s in LAST),
         LEADS_ROWS=leads_rows, LEADS_N=str(len(leads['items'])), FACTS=facts_html, LEADS_NOTE=leads.get('notes', ''),
         EPS=''.join(f'<tr><td class="num">{0 if e < 1e-6 else e * 100:g}%</td><td class="num">{l:.2f}</td></tr>' for e, l in cm['eps_curve']))
from math import comb
pk = lambda k: sum(comb(18, j) * 0.02 ** j * 0.98 ** (18 - j) for j in range(k, 19))
acc = [cls[n].get(lab, 0) / sum(cls[n].values()) for n, lab in zip(by['sims'], [ML[1], ML[3], ML[4], ML[5]])]
V.update(P2=f'{pk(2)*100:.0f}%', P3=f'{pk(3)*100:.1f}%', P4=f'{pk(4)*100:.2f}%', P4INV=f'{round(1/pk(4), -2):,.0f}',
         CLS_RANGE=f'{min(acc)*100:.0f}–{max(acc)*100:.0f}%')
for k, v in V.items():
    tpl = tpl.replace('%%' + k + '%%', v)
import re
left = re.findall(r'%%[A-Z0-9_]+%%', tpl)
assert not left, left
open(os.path.join(HERE, '..', 'index.html'), 'w').write(tpl)
print('wrote index.html', len(tpl))
