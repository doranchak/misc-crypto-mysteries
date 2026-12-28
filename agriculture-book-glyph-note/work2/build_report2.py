"""Build ../index.html (solved version) from results2/*, work2/key_cs.json and work2/reading_cs.json.
Round-1 material (the AI-redrawn first image) is summarised in its own section; its files stay in work/ and results/."""
import json, os, re, html
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda *p: json.load(open(os.path.join(HERE, *p)))
gl = J('results2', 'glyphs2.json'); key = J('work2', 'key_cs.json'); rd = J('work2', 'reading_cs.json')
st = J('results2', 'stats2.json'); rc = J('results2', 'redraw_compare.json')
st1 = J('results', 'stats.json'); sv1 = J('results', 'solver_scores.json'); ru1 = J('results', 'rules.json')
E = html.escape
IMW, IMH = 2288, 2864

# glyph look-alikes: reuse the round-1 table, add the classes that only exist in the real photo
src = open(os.path.join(HERE, 'work', 'build_report.py')).read()
ns = {}; exec(src[src.index('META = {'):src.index('\n}\n') + 3], ns); META = ns['META']
META.update({
    'DROP': ('⬮', 'filled teardrop'), 'BREV': ('ꓭ', 'reversed B'), 'ISER': ('Ɪ', 'I with serifs'),
    'NCURL': ('ȵ', 'n with a curl'), 'ZS': ('Ƨ', 'reversed S / zigzag'), 'CAP': ('∩', 'arch'),
    'PIX': ('ㅊ', 'splayed T with an extra stroke'), 'EIGHTT': ('ꝸ', '8 with a triangular lower loop'),
    'QUAD': ('⊞', 'four-lobed box'), 'LPAR': ('(', 'opening bracket'), 'PI': ('ㅈ', 'T with splayed legs'),
    'H': ('∩̍', 'arch with a stem on top'), 'SQD': ('▣', 'square with inner square'), 'DAG': ('⋈', 'bow-tie'),
})
inv = {g: l for l, gs in key.items() for g in gs}
LET = [l for l in key if l.strip() and l not in ',.#']
FILL = key[' ']
def lab(L): return {' ': 'word gap / filler', ',': 'comma', '.': 'full stop', '#': 'end mark'}.get(L, L)
def show(L): return {' ': '·', '#': '◊'}.get(L, L)

seq = [{'ln': ln, 'i': i + 1, 'c': c, 'b': b} for ln, v in gl.items() for i, (c, b) in enumerate(v)]
assert not (set(g['c'] for g in seq) - set(META)), set(g['c'] for g in seq) - set(META)
assert not (set(g['c'] for g in seq) - set(inv)), set(g['c'] for g in seq) - set(inv)
cnt = Counter(g['c'] for g in seq); nb = sum(len(v) for k, v in gl.items() if k[0] == 'B'); N = len(seq)
first = {}
for g in seq: first.setdefault(g['c'], g['b'])

def crop(b, h=30):
    x0, y0, x1, y1 = b[0] - 4, b[1] - 4, b[2] + 4, b[3] + 4; s = min(h / (y1 - y0), 1.0)
    return (f'<span class="g" style="width:{(x1 - x0) * s:.1f}px;height:{(y1 - y0) * s:.1f}px;'
            f'background-size:{IMW * s:.1f}px {IMH * s:.1f}px;background-position:{-x0 * s:.1f}px {-y0 * s:.1f}px"></span>')

# decoded text per line
dec = {ln: ''.join(inv[x[0]] for x in v) for ln, v in gl.items()}
def rawline(ln): return re.sub(' +', ' ', dec[ln].replace('#', '')).strip()

# ---------- key table ----------
keyrows = []
for L in LET + [' ', ',', '.', '#']:
    gs = sorted(key[L], key=lambda c: -cnt.get(c, 0)); tot = sum(cnt.get(c, 0) for c in gs)
    cells = ''.join(f'<span class="kg" data-c="{c}" title="{c}: {E(META[c][1])}">{crop(first[c], 28)}<b>{cnt.get(c, 0)}</b></span>' for c in gs if c in cnt)
    keyrows.append(f'<tr><td class="kl">{E(lab(L))}</td><td class="n">{tot}</td><td class="n">{len([c for c in gs if c in cnt])}</td><td>{cells}</td></tr>')

# ---------- reading ----------
readrows = []
for ln in gl:
    r = rd['lines'][ln]
    readrows.append(f'<tr><td class="mono lnk">{ln}</td><td class="mono small">{E(rawline(ln))}</td><td class="cz">{E(r["cz"])}</td>'
                    f'<td class="small">{E(r.get("slip", ""))}</td></tr>')
inter = ''.join(f'<div class="il"><span class="mono lnk">{ln}</span><img loading="lazy" src="results2/interlinear/{ln}.jpg" alt="line {ln} with decoded letters"></div>' for ln in gl)

# ---------- transcription ----------
translines = []
for ln, v in gl.items():
    cells = ''.join(f'<span class="tc" data-c="{c}" data-k="{ln}.{i + 1}">{crop(b, 30)}<i>{E(show(inv[c]))}</i><b>{c}</b></span>' for i, (c, b) in enumerate(v))
    translines.append(f'<div class="tl"><span class="lnl">{ln}</span>{cells}</div>')
with open(os.path.join(HERE, 'results2', 'transcription2_ids.txt'), 'w') as f, open(os.path.join(HERE, 'results2', 'transcription2_unicode.txt'), 'w') as g, \
        open(os.path.join(HERE, 'results2', 'plaintext.txt'), 'w') as h:
    f.write('# real photo (images/photo2.png): class IDs per line; B = blue block, K = black block\n')
    g.write('# real photo: approximate Unicode look-alikes, one glyph per token\n')
    h.write('# decoded with work2/key_cs.json (raw, no diacritics) | reading with diacritics and slips fixed\n')
    for ln, v in gl.items():
        f.write(f'{ln}: ' + ' '.join(x[0] for x in v) + '\n'); g.write(f'{ln}: ' + ' '.join(META[x[0]][0] for x in v) + '\n')
        h.write(f'{ln:4s} {rawline(ln):40s} | {rd["lines"][ln]["cz"]}\n')
    h.write('\n' + rd['en_blue'] + '\n\n' + rd['en_black'] + '\n')

# ---------- solver results ----------
def parse(fn):
    d = defaultdict(dict); wc = {}; mode = 0
    for line in open(os.path.join(HERE, 'results2', fn)):
        p = line.split()
        if not p: continue
        if p[0] == 'WORDCOV': mode = 1; continue
        if mode: wc[p[0]] = (float(p[1]), float(p[2]), p[3]); continue
        if fn == 'solver2_spaced.txt': d['cs27'][p[0]] = [float(x) for x in p[1:]]
        else: d[p[0]][p[1]] = float(p[2])
    return d, wc
sv, _ = parse('solver2_scores.txt'); sp, wc = parse('solver2_spaced.txt'); sp = sp['cs27']
def mean(xs): return sum(xs) / len(xs)
lname = {'cs5': 'Czech', 'sk5': 'Slovak', 'pl5': 'Polish', 'en5': 'English', 'german': 'German', 'french': 'French', 'spanish': 'Spanish',
         'italian': 'Italian', 'dutch': 'Dutch', 'portuguese': 'Portuguese', 'swedish': 'Swedish', 'danish': 'Danish', 'finnish': 'Finnish'}
solrows = []
for l in lname:
    d = sv[l]; sh = [v for k, v in d.items() if k.startswith('shuf')]
    ctl = [v for k, v in d.items() if k.startswith('ctrl') and not k.endswith('_rev')]; ctr = [v for k, v in d.items() if k.startswith('ctrl') and k.endswith('_rev')]
    solrows.append(f'<tr><td>{lname[l]}</td><td class="n">{d["real"]:.0f}</td><td class="n">{d["real_rev"]:.0f}</td><td class="n">{d["real"] - d["real_rev"]:+.0f}</td>'
                   f'<td class="n">{mean(sh):.0f}</td><td class="n">{(f"{mean(ctl):.0f}" if ctl else "–")}</td><td class="n">{(f"{mean(ctr):.0f}" if ctr else "–")}</td></tr>')
c27 = [sp[f'ctrl_cs27_{k}'] for k in range(3)]; c27r = [sp[f'ctrl_cs27_{k}_rev'][0] for k in range(3)]
sh27 = [sp[f'shuf{k}'][0] for k in range(6)]
real27, rev27 = sp['real'][0], sp['real_rev'][0]
wcrows = ''.join(f'<tr><td>{n}</td><td class="n">{wc[n][0]:.0f}</td><td class="n">{wc[n][1]:.2f}</td><td class="n">{wc[n][2]}</td></tr>'
                 for n in ['real', 'real_rev'] + [f'shuf{k}' for k in range(6)] if n in wc)
names = {'real': 'note, forwards', 'real_rev': 'note, backwards'}
wcrows = wcrows.replace('<td>real</td>', '<td>note, forwards</td>').replace('<td>real_rev</td>', '<td>note, backwards</td>')
for k in range(6): wcrows = wcrows.replace(f'<td>shuf{k}</td>', f'<td>shuffled glyphs #{k + 1}</td>')

# ---------- stats ----------
bs = st['basic']; ec = st['english_homophonic_controls']; cc = st['czech_homophonic_controls']; rp = st['repeats']
def srow(name, obs, sh, e, c):
    return f'<tr><td>{name}</td><td class="n">{obs}</td><td class="n">{sh}</td><td class="n">{e}</td><td class="n">{c}</td></tr>'
statrows = ''.join([
    srow('repeated 2-grams', rp['2']['observed'], f"{rp['2']['null_mean']} ± {rp['2']['null_sd']}", f"{ec['2']['mean']} ± {ec['2']['sd']}", f"{cc['2']['mean']} ± {cc['2']['sd']}"),
    srow('repeated 3-grams', rp['3']['observed'], f"{rp['3']['null_mean']} ± {rp['3']['null_sd']}", f"{ec['3']['mean']} ± {ec['3']['sd']}", f"{cc['3']['mean']} ± {cc['3']['sd']}"),
    srow('repeated 4-grams', rp['4']['observed'], f"{rp['4']['null_mean']} ± {rp['4']['null_sd']}", f"{ec['4']['mean']} ± {ec['4']['sd']}", f"{cc['4']['mean']} ± {cc['4']['sd']}"),
    srow('same glyph twice in a row', st['doubles']['observed'], f"{st['doubles']['null_mean']} ± {st['doubles']['null_sd']}", f"{ec['doubles']['mean']} ± {ec['doubles']['sd']}", f"{cc['doubles']['mean']} ± {cc['doubles']['sd']}"),
    srow('same glyph within 2 places', st['near_repeats_d2']['observed'], f"{st['near_repeats_d2']['null_mean']} ± {st['near_repeats_d2']['null_sd']}", f"{ec['near2']['mean']} ± {ec['near2']['sd']}", f"{cc['near2']['mean']} ± {cc['near2']['sd']}"),
    srow('same glyph within 5 places', st['near_repeats_d5']['observed'], f"{st['near_repeats_d5']['null_mean']} ± {st['near_repeats_d5']['null_sd']}", f"{ec['near5']['mean']} ± {ec['near5']['sd']}", f"{cc['near5']['mean']} ± {cc['near5']['sd']}"),
])
longest = st['longest_repeats'][0]
nfill = sum(cnt[c] for c in FILL if c in cnt)

# ---------- data for JS ----------
data_js = json.dumps({'g': [[g['ln'], g['i'], g['c'], g['b']] for g in seq], 'meta': {k: META[k] for k in cnt}, 'cnt': cnt,
                      'key': {c: inv[c] for c in cnt}, 'order': sorted(cnt, key=lambda k: (LET + [' ', ',', '.', '#']).index(inv[k]) * 1000 - cnt[k]),
                      'fill': [c for c in sorted(FILL, key=lambda c: -cnt.get(c, 0)) if c in cnt], 'W': IMW, 'H': IMH}, ensure_ascii=False)

rt = rc['total']; nal = rt['same'] + rt['different']
URL = 'https://www.reddit.com/r/codes/comments/1yv09ev/could_someone_please_decipher_what_is_written_here/'
URL2 = 'https://www.reddit.com/r/codes/comment/1yv09ev/comment/19ursb5ouqxr6/'
T = {
    '@@N@@': N, '@@NB@@': nb, '@@NK@@': N - nb, '@@TYPES@@': bs['types'], '@@NFILLC@@': len([c for c in FILL if c in cnt]), '@@NFILL@@': nfill,
    '@@KEYROWS@@': ''.join(keyrows), '@@READROWS@@': ''.join(readrows), '@@INTER@@': inter, '@@TRANS@@': ''.join(translines),
    '@@ENB@@': E(rd['en_blue']), '@@ENK@@': E(rd['en_black']),
    '@@CZB@@': E(' '.join(rd['lines'][f'B{i}']['cz'] for i in range(1, 13))), '@@CZK@@': E(' '.join(rd['lines'][f'K{i}']['cz'] for i in range(1, 12))),
    '@@SOLROWS@@': ''.join(solrows), '@@WCROWS@@': wcrows, '@@STATROWS@@': statrows,
    '@@R27@@': f'{real27:.0f}', '@@V27@@': f'{rev27:.0f}', '@@S27@@': f'{mean(sh27):.0f}', '@@S27MAX@@': f'{max(sh27):.0f}',
    '@@C27@@': f'{min(c[0] for c in c27):.0f}–{max(c[0] for c in c27):.0f}', '@@C27ACC@@': f'{min(c[1] for c in c27) * 100:.1f}–{max(c[1] for c in c27) * 100:.0f}%',
    '@@C27R@@': f'{min(c27r):.0f}–{max(c27r):.0f}',
    '@@CSR@@': f"{sv['cs5']['real']:.0f}", '@@CSV@@': f"{sv['cs5']['real_rev']:.0f}",
    '@@CSC@@': f"{min(v for k, v in sv['cs5'].items() if k.startswith('ctrl') and not k.endswith('_rev')):.0f}–{max(v for k, v in sv['cs5'].items() if k.startswith('ctrl') and not k.endswith('_rev')):.0f}",
    '@@WCR@@': f"{wc['real'][1]:.2f}" if 'real' in wc else '?', '@@WCRL@@': wc['real'][2] if 'real' in wc else '?',
    '@@WCS@@': f"{min(wc[f'shuf{k}'][1] for k in range(6)):.2f}–{max(wc[f'shuf{k}'][1] for k in range(6)):.2f}",
    '@@WCV@@': f"{wc['real_rev'][1]:.2f}" if 'real_rev' in wc else '?',
    '@@IC@@': f"{bs['IC']:.4f}", '@@SING@@': bs['singletons'],
    '@@LONG@@': E(' '.join(META[c][0] for c in longest['gram'].split())), '@@LONGPOS@@': ' and '.join(longest['positions']),
    '@@RSAME@@': rt['same'], '@@RDIFF@@': rt['different'], '@@RNAL@@': nal, '@@RPCT@@': f"{rt['different'] / nal * 100:.0f}",
    '@@LAL@@': rc['letters_in_photo_aligned'], '@@LSAME@@': rc['same_letter_in_first_image'], '@@LNOT@@': rc['first_image_class_not_in_key'],
    '@@LPCT@@': f"{(1 - rc['same_letter_in_first_image'] / rc['letters_in_photo_aligned']) * 100:.0f}",
    '@@T1@@': st1['basic_fine']['types'], '@@EN1@@': f"{sv1['en']['real']:.0f}", '@@EN1R@@': f"{sv1['en']['real_rev']:.0f}",
    '@@RU1MIN@@': ru1['spacing_min'], '@@RU1MAX@@': ru1['spacing_max'],
    '@@DATA@@': data_js, '@@URL@@': URL, '@@URL2@@': URL2,
}
page = open(os.path.join(HERE, 'work2', 'report_template.html')).read()
for k, v in T.items(): page = page.replace(k, str(v))
left = re.findall(r'@@[A-Z0-9]+@@', page); assert not left, left
open(os.path.join(HERE, 'index.html'), 'w').write(page)
print('wrote index.html', len(page))
