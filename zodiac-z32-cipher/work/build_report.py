"""Build ../index.html from results/*.json, template.html and report.js."""
import json, math, os, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zdata import *
from trans import all_families
from hyp import hypotheses, latin_words

RES = os.path.join(HERE, 'results')
J = lambda n: json.load(open(os.path.join(RES, n)))
hyp, stats, tr, vig, err, rad = J('hyp.json'), J('stats.json'), J('transpo.json'), J('vig.json'), J('errors.json'), J('radians.json')
nul = J('nulls.json') if os.path.exists(os.path.join(RES, 'nulls.json')) else {}
eng = hyp['_real_english']
E = html.escape

GN = dict(GLYPH)
GN.update({'C': 'letter C (only in Z340)', '|': 'vertical bar (only in Z340)', '?': 'Omega (new)', '[': 'hooked upside-down T (Z13\'s ⊥; not in Z408/Z340)'})
ZF = lambda g: f'<span class="zfont zi">{E(g)}</span>'
UNI = dict(UNI)


def rng(v):
    a, c = min(v), max(v)
    s = lambda x: f'{x:.0f}'.replace('-', '−')
    return f'{s(a)} to {s(c)}'


def fmt(x, d=1):
    return '—' if x is None else f'{x:.{d}f}'


# ---------------------------------------------------------------- key-space bits for every hypothesis
def bits_of(hid):
    b = hyp[hid]['bits']
    if b is not None:
        return b
    if hid == 'H4':
        return math.log2(52) + 4 * math.log2(26)
    if hid == 'H5':
        return math.log2(52) + 2 * math.log2(26)
    if hid == 'H14':
        n = len(set(''.join(latin_words(Z32))))
        return sum(math.log2(26 - i) for i in range(n))
    if hid == 'H15':
        n = len(set(c for c in Z32 if c in set('CJ|OkAMfRTGXFDVHELPW')))
        return sum(math.log2(26 - i) for i in range(n))
    if hid == 'H16':
        return math.log2(52) + 9 * math.log2(26)
    if hid == 'H17':
        return math.log2(52) + 2 * math.log2(26)
    return None


VERDICT = {}
for hid in ('H1', 'H2', 'H3', 'H4', 'H5', 'H16', 'H17'):
    VERDICT[hid] = ('neg', 'ruled out')
VERDICT['H14'] = ('mid', 'no support')
for hid in ('H0', 'H6', 'H7', 'H8', 'H9', 'H10', 'H11', 'H12', 'H13', 'H15', 'H18'):
    VERDICT[hid] = ('mid', 'cannot decide')
tn = J('tienull.json')

# hand verdicts where the numbers need a reading
NOTE = {
    'H0': 'Any glyph sequence gets fluent text. Planted sentences are never recovered: a better-scoring wrong sentence always exists.',
    'H1': 'Solvable by design (planted letters 99% right), but Z32 gives gibberish.',
    'H2': 'Solvable by design (98%), but Z32 gives gibberish.',
    'H3': 'Planted letters mostly recovered (84%). Z32 scores below all 12 planted texts and sits mid-way among its shuffles.',
    'H4': '52 shifted variants of the key; planted 100% letters. Z32 gibberish under all.',
    'H5': 'Same with the Z340 key; planted 99%. Z32 gibberish.',
    'H6': 'Halves the key space, still far too loose: 0 of 12 planted sentences recovered.',
    'H7': 'Same: 0 of 12 planted recovered.',
    'H8': 'Removes 3 glyphs of freedom; nothing changes.',
    'H9': 'Removes 1 glyph of freedom; nothing changes.',
    'H10': 'Removes 2 glyphs of freedom; nothing changes.',
    'H11': f'Removes 5 glyphs of freedom. Above all shuffles, but ordinary against random ties of the same sizes ({tn["H11"]["rank"]}/{len(tn["H11"]["null"])} score higher).',
    'H12': 'Removes 1 glyph of freedom.',
    'H13': f'The one oddity: all ten tied slots become T ("IT IS THAT THAT…"), beating every shuffle and {tn["H13"]["rank"]}/{len(tn["H13"]["null"])} random 9-symbol ties. But 10 T\'s in 32 letters is off the English scale (p ≈ 0.0004), and none of its {len(hyp["H13"]["planted"])} planted ciphers were recovered.',
    'H14': 'Planted 8-word fragments recovered 7 of 12 times. Z32\'s best ("…BLACK MRS WIND UP") scores below 11 of 12 real fragments.',
    'H15': '20 letter classes in 22 letters: nearly free; planted recovered 4 of 12.',
    'H16': 'Planted 92% letters recovered. Z32 gibberish under all 52 shifts.',
    'H17': 'Planted 99%. Z32 gibberish.',
    'H18': f'Fixes 3 positions (ꓘ=P=I, D=N); otherwise free. Above all shuffles, ordinary against random ties ({tn["H18"]["rank"]}/{len(tn["H18"]["null"])} higher).',
}

rows = []
for h in hypotheses():
    hid = h['id']; o = hyp[hid]
    top = o['z32_top'][0] if o['z32_top'] else None
    n = nul.get(hid, {})
    nv = n.get('null') or []
    nulltxt = f'{rng(nv)} ({n.get("rank")}/{len(nv)} ≥ Z32)' if nv else '—'
    planted_n = len(o['planted'])
    exact = sum(p['exact'] for p in o['planted'])
    tag, vt = VERDICT[hid]
    rows.append(f'<tr><td class="mono">{hid}</td><td><b>{E(h["title"])}</b><br><span class="small">{E(h["why"])}</span></td>'
                f'<td class="num">{fmt(bits_of(hid), 0)}</td><td class="num">{exact}/{planted_n}</td><td class="num">{o["planted_acc"]*100:.0f}%</td>'
                f'<td class="mono small">{E(top["seg"]) if top else "—"}{(" <span class=small>(" + E(top["variant"]) + ")</span>") if top and top.get("variant") else ""}</td>'
                f'<td class="num">{fmt(top["total"] if top else None)}</td><td class="num">{nulltxt}</td>'
                f'<td><span class="tag {tag}">{vt}</span><br><span class="small">{E(NOTE.get(hid, ""))}</span></td></tr>')
HYP_TABLE = '\n'.join(rows)

# candidates per hypothesis (details)
cand_html = []
for h in hypotheses():
    o = hyp[h['id']]
    items = ''.join(f'<li><span class="mono">{E(c["seg"])}</span> <span class="small">{c["total"]:.1f}{(" · " + E(c["variant"])) if c.get("variant") else ""}</span></li>' for c in o['z32_top'][:10])
    cand_html.append(f'<details><summary>{h["id"]}: {E(h["title"])} — top Z32 readings</summary><ol class="cands">{items}</ol></details>')
CANDS = '\n'.join(cand_html)

# planted examples for the free key
free_pl = hyp['H0']['planted'][:6]
FREE_PLANTED = ''.join(f'<tr><td class="mono small">{E(p["P"])}</td><td class="mono small">{E(p["top"])}</td><td class="num">{p["truth_score"]:.1f}</td><td class="num">{p["top_score"]:.1f}</td></tr>' for p in free_pl)

# transcription table
trows = []
for i, g in enumerate(Z32):
    fams = [f for f, s in FAMILY.items() if g in s]
    trows.append(f'<tr><td class="num">{i+1}</td><td class="zfont zt">{E(g)}</td><td class="mono">{E(g)}</td><td>{E(GN.get(g, g))}</td>'
                 f'<td class="num"><b>{K408.get(g, "—")}</b></td><td class="num"><b>{K340.get(g, "—")}</b></td><td class="small">{E(", ".join(fams))}</td></tr>')
TRANS_TABLE = '\n'.join(trows)

# family statistics table
FAMNAME = {'filled-square': 'filled squares ■ ◪ (◩)', 'square': 'all squares ■ ◪ ◩ ⊡ □', 'triangle': 'triangles △ ▲ (dotted △)',
           'circle': 'circles O ⊙ ⊕ ● ◐… Ω', 'filled': 'any solid fill', 'dotted': 'dotted glyphs', 'reversed-letter': 'reversed letters'}
frows = []
for f, row in stats['families'].items():
    cells = []
    for kn in ('Z408', 'Z340'):
        r = row.get(kn)
        if not r:
            cells.append('<td>—</td><td></td>'); continue
        mem = ' '.join(f'{ZF(m)}={l}' for m, l in r['members'].items())
        cells.append(f'<td class="small">{mem}</td><td class="num">{r["same_pairs"]}/{r["pairs"]} (exp {r["null_mean"]:.1f}, p={r["p_ge"]:.2f})</td>')
    frows.append(f'<tr><td>{E(FAMNAME.get(f, f))}</td>{"".join(cells)}</tr>')
FAM_TABLE = '\n'.join(frows)

inv = stats['inventory']; sp = stats['shared_pairs']

# sweeps: transposition + keyword
sweep_rows, sweep_chart = [], []
for kn in ('Z340', 'Z408'):
    o = tr[kn]
    t0 = o['z32_top'][0]
    sweep_rows.append(f'<tr><td>{kn} key + 97,749 reading orders</td><td class="num">{o["z32_max"]:.1f}</td><td class="num">{rng(o["null_max"])}</td>'
                      f'<td class="num">{sum(p["acc"] == 1 for p in o["planted"])}/{len(o["planted"])} exact</td><td class="mono small">{E(t0["seg"])}<br><span class="small">{E("; ".join(t0.get("orders", [])[:2]))}</span></td></tr>')
    sweep_chart.append({'label': f'{kn} key + 97,749 reading orders', 'z32': o['z32_max'], 'nulls': o['null_max'], 'planted': [p['max'] for p in o['planted']], 'text': t0['seg']})
BASEN = {'latin': 'letter glyphs as themselves', 'z340': 'Z340 key letters', 'z408': 'Z408 key letters'}
for kn in ('latin', 'z340', 'z408'):
    o = vig[kn]; t0 = o['z32_top'][0]
    kw, typ, al = t0['tag'].split('|')
    sweep_rows.append(f'<tr><td>Keyword cipher on {BASEN[kn]} ({vig["n_keywords"]:,} keywords × 3 types × 2 alignments)</td><td class="num">{o["z32_max"]:.1f}</td>'
                      f'<td class="num">{rng(o["null_max"])}</td><td class="num">{sum(p["acc"] >= 0.7 for p in o["planted"])}/{len(o["planted"])} ≥70% letters</td>'
                      f'<td class="mono small">{E(t0["seg"])}<br><span class="small">key {E(kw)}, {typ}, advances on {al}</span></td></tr>')
    sweep_chart.append({'label': f'keyword cipher, {BASEN[kn]}', 'z32': o['z32_max'], 'nulls': o['null_max'], 'planted': [p['max'] for p in o['planted']], 'text': t0['seg']})
SWEEP_TABLE = '\n'.join(sweep_rows)

# errors (key slips)
err_series = []
for name, c in err.items():
    main = not name.startswith('random')
    err_series.append({'name': name + ' key' if main else name, 'main': main, 'color': '--series-1' if name == 'Z340' else '--series-2',
                       'pts': [[x['k'], round(x['total'], 1), x['seg'] if main else ''] for x in c]})
rand10 = sorted(c[-1]['total'] for n, c in err.items() if n.startswith('random'))
ERR_TABLE = ''.join(f'<tr><td class="num">{x["k"]}</td><td>{"".join(ZF(g) for g in x["freed"])}</td><td class="num">{x["total"]:.1f}</td><td class="mono small">{E(x["seg"])}</td>'
                    f'<td class="num">{err["Z408"][x["k"]]["total"]:.1f}</td><td class="mono small">{E(err["Z408"][x["k"]]["seg"])}</td></tr>' for x in err['Z340'])

# hypothesis chart rows
SHORT = {'H0': 'free key', 'H1': 'Z408 key', 'H2': 'Z340 key', 'H3': 'Z408 or Z340 letter', 'H4': 'Z408 key shifted', 'H5': 'Z340 key shifted',
         'H6': 'Z408 groups, new letters', 'H7': 'Z340 groups, new letters', 'H8': 'pairs shared by both keys', 'H9': '■ = ◪',
         'H10': '■ = ▲ = ◪', 'H11': 'shape families', 'H12': 'ꟻ = F', 'H13': 'all 9 symbols one letter', 'H15': 'symbols are nulls',
         'H16': 'letters as themselves', 'H17': 'look-alike reading', 'H18': 'only what keys agree on'}
hyp_chart = []
for h in hypotheses():
    hid = h['id']
    if hid == 'H14':
        continue   # different scale (word-bigram sum)
    o = hyp[hid]
    pl = [p.get('top_score') for p in o['planted'] if p.get('top_score') is not None]
    hyp_chart.append({'label': f'{hid} {SHORT[hid]}', 'z32': o['z32_top'][0]['total'] if o['z32_top'] else None,
                      'nulls': nul.get(hid, {}).get('null', []), 'planted': [p.get('truth_score') for p in o['planted'] if p.get('truth_score') is not None],
                      'text': o['z32_top'][0]['seg'] if o['z32_top'] else ''})

# radians
RAD_EX = ''.join(f'<li class="mono small">{E(s)}</li>' for s in rad['free']['examples'])

# reading orders for the visualizer
fam = all_families()
def rank_of(perm):
    r = [0] * 32
    for k, j in enumerate(perm):
        r[j] = k
    return r
orders = [{'name': 'as written (row by row)', 'rank': list(range(32))}]
for nm in ['2x17 cols fr0fc0', '2x16 cols fr0fc0', 'decimate a=19 b=0', '2x17 step(1,2) from (0,0)', '4x8 cols fr0fc0', '8x4 cols fr0fc0']:
    if nm in fam:
        orders.append({'name': nm, 'rank': rank_of(fam[nm])})
orders.append({'name': 'reversed', 'rank': [31 - i for i in range(32)]})
for kn in ('Z340', 'Z408'):
    for t in tr[kn]['z32_top'][:2]:
        for nm in t.get('orders', [])[:1]:
            orders.append({'name': f'best {kn} order: {nm}', 'rank': rank_of(fam[nm])})

order340 = list(dict.fromkeys(Z340)); order408 = list(dict.fromkeys(Z408[:390]))
data = {
    'z32': Z32, 'k408': K408, 'k340': K340, 'order408': order408, 'order340': order340,
    'glyphName': {g: GN.get(g, g) for g in set(Z32) | set(K408) | set(K340)}, 'uni': UNI,
    'nonLatin': [g for g in dict.fromkeys(Z32) if g in '9#[8?6j%z'],
    'groups408': [sorted(v) for v in groups(K408).values()], 'groups340': [sorted(v) for v in groups(K340).values()],
    'hyps': [{'id': h['id'], 'title': h['title'], 'top': [{'pt': c['pt'], 'seg': c['seg'], 'total': c['total']} for c in hyp[h['id']]['z32_top'][:5]]} for h in hypotheses()],
    'orders': orders, 'english': eng, 'hypChart': hyp_chart, 'sweepChart': sweep_chart, 'errSeries': err_series,
}

tok = {
    'DATA': json.dumps(data, separators=(',', ':')).replace('</', '<\\/'),
    'JS': open(os.path.join(HERE, 'report.js')).read(),
    'CSS': open(os.path.join(HERE, 'base_style.css')).read().replace('<style>', '').replace('</style>', ''),
    'HYP_TABLE': HYP_TABLE, 'CANDS': CANDS, 'TRANS_TABLE': TRANS_TABLE, 'FAM_TABLE': FAM_TABLE, 'SWEEP_TABLE': SWEEP_TABLE,
    'ERR_TABLE': ERR_TABLE, 'FREE_PLANTED': FREE_PLANTED, 'RAD_EX': RAD_EX,
    'ENG_MED': f'{eng["median"]:.0f}', 'ENG_P10': f'{eng["p10"]:.0f}', 'ENG_P90': f'{eng["p90"]:.0f}',
    'H0_BITS': f'{bits_of("H0"):.0f}', 'RAD_N': f'{rad["templates_32"]:,}', 'RAD_FREE': str(rad['free']['count']),
    'RAD_Z340': str(rad['Z340']['min_mismatch']), 'RAD_Z408': str(rad['Z408']['min_mismatch']),
    'P408': f'{inv["p_only408_zero"]:.3f}', 'P340': f'{inv["p_only340_le2"]:.3f}', 'SP_OBS': str(sp['observed']),
    'SP_EXP': f'{sp["null_mean"]:.1f}', 'SP_P': f'{sp["p_ge"]:.2f}', 'FAM': f"{tr['family_size']:,}",
    'ERR340': f'{err["Z340"][-1]["total"]:.0f}', 'ERR408': f'{err["Z408"][-1]["total"]:.0f}',
    'ERR_RAND': f'{rand10[0]:.0f}–{rand10[-1]:.0f}', 'ERR_RAND_MED': f'{rand10[len(rand10)//2]:.0f}',
    'NKW': f'{vig["n_keywords"]:,}',
    'TN13': f'{tn["H13"]["rank"]}/{len(tn["H13"]["null"])}',
    'H13PL': str(len(hyp['H13']['planted'])),
}
page = open(os.path.join(HERE, 'template.html')).read()
for k, v in tok.items():
    page = page.replace('%%' + k + '%%', v)
left = [x for x in set(__import__('re').findall(r'%%([A-Z0-9_]+)%%', page))]
assert not left, left
open(os.path.join(HERE, '..', 'index.html'), 'w').write(page)
print('wrote index.html', len(page))
