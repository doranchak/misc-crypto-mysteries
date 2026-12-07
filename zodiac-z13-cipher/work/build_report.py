"""Build zodiac-z13-cipher/index.html from the scan + name-generator results.
usage: python build_report.py CORPUS_AGG_JSON NAMES_JSON DL_DIR
"""
import sys, os, json, math, csv, re, itertools, collections
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import z13lib as z

CORP, NAMES, DL = sys.argv[1], sys.argv[2], sys.argv[3]
corp = json.load(open(CORP))
names = json.load(open(NAMES))
keys = json.load(open(os.path.join(ROOT, 'data', 'z408_z340_fontcodes.json')))


def r3(x):
    return float('%.3g' % x) if x else 0


def min_slips(p, simple):
    p = z.letters(p)
    if len(p) != 13:
        return None
    for k in range(0, 8):
        for comb in itertools.combinations(range(13), k):
            sk = set(comb)
            cl, own, ok = [None] * 8, {}, True
            for i in range(13):
                if i in sk:
                    continue
                c, x = z.CLS[i], p[i]
                if cl[c] is None:
                    cl[c] = x
                elif cl[c] != x:
                    ok = False
                    break
                if simple:
                    if x not in own:
                        own[x] = c
                    elif own[x] != c:
                        ok = False
                        break
            if ok:
                return k
    return 8


def slips(es):
    return [[i + 1, z.slip_kind(i)[0]] for i in es]


# ---------------- corpus ----------------
st = corp['stats']
rows = corp['rows']
SRCLAB = {'gutenberg': 'Gutenberg', 'wikipedia': 'Wikipedia', 'subtitles': 'Subtitles', 'bookcorpus': 'BookCorpus',
          'lyrics': 'Lyrics', 'ao3': 'AO3', 'bible': 'Bibles', 'poetry': 'Poetry', 'film scripts': 'Film scripts', 'creepypasta': 'Creepypasta'}


def crow(r):
    src = sorted(r['src'].items(), key=lambda kv: -kv[1])
    return [r['p'], r['tier'], r['n'], r['nameis'], r3(r['Ls']), r3(r['Lh']), r3(r['Lm']),
            ', '.join(f"{SRCLAB.get(s, s)} {n}" for s, n in src[:4]), slips(r['es']), slips(r['eh'])]


degenerate = collections.Counter()
keep = []
for t in 'ABCD':
    rr = [r for r in rows if r['tier'] == t]
    nd = [r for r in rr if r['Lm'] > 0]
    degenerate[t] = len(rr) - len(nd)
    fl = [r for r in nd if len(set(r['p'].replace(' ', ''))) <= 4]
    degenerate['filler'] += len(fl)
    nd = [r for r in nd if len(set(r['p'].replace(' ', ''))) > 4]
    nd.sort(key=lambda r: (-r['n'], -r['Lm']))
    keep += nd[:4000] if t == 'D' else nd
corpus_rows = [crow(r) for r in keep]
nameis_rows = [crow(r) for r in sorted([r for r in rows if r['nameis']], key=lambda r: -r['nameis'])]
slipkind = collections.Counter()
for r in rows:
    if r['tier'] == 'B':
        slipkind['B_distinct'] += 1
        slipkind['B_simple1_distinct'] += bool(r['es'])
        slipkind['B_occ'] += r['n']
        slipkind['B_simple1_occ'] += r['n'] if r['es'] else 0
src_rows = []
for s, w in sorted(st['windows_by_source'].items(), key=lambda kv: -kv[1]):
    tt = st['src_tier'].get(s, {})
    src_rows.append([SRCLAB.get(s, s), w, tt.get('A', 0), tt.get('B', 0), tt.get('C', 0), tt.get('D', 0)])
with open(os.path.join(ROOT, 'data', 'corpus_phrase_fits.tsv'), 'w') as f:
    f.write('tier\toccurrences\tafter_NAME_IS\tphrase\tL_simple\tL_hom\tL_mix\tslips_simple\tslips_hom\tfiller\tsources\n')
    for r in sorted(rows, key=lambda r: (r['tier'], -r['n'])):
        filler = int(r['Lm'] == 0 or len(set(r['p'].replace(' ', ''))) <= 4)
        f.write(f"{r['tier']}\t{r['n']}\t{r['nameis']}\t{r['p']}\t{r['Ls']:.3g}\t{r['Lh']:.3g}\t{r['Lm']:.3g}\t{','.join(str(i + 1) for i in r['es'])}\t{','.join(str(i + 1) for i in r['eh'])}\t{filler}\t{'; '.join(f'{SRCLAB.get(s, s)} {n}' for s, n in sorted(r['src'].items(), key=lambda kv: -kv[1]))}\n")
corpus = dict(total=st['total_windows'], occ=st['tier_occurrences'], distinct=st['tier_distinct'], degenerate=dict(degenerate), filler=degenerate['filler'],
              rate=st['base_rate'], cum=st['base_rate_cumulative'], meanL=st['mean_L'], sources=src_rows,
              rows=corpus_rows, nameis=nameis_rows, slipkind=dict(slipkind))

# ---------------- names ----------------
def nrow(h, extra=()):
    return [h['name'], h['tier'], r3(h['Ls']), r3(h['Lh']), r3(h['Lm']), slips(h['es']), slips(h['eh'])] + list(extra)


gen = names['generated']
pats = []
for pat, g in gen['patterns'].items():
    T = g['stats']
    top = {t: [nrow(h, [round(h['logprior'], 2)]) for h in g['top_by_tier'][t][:(1000 if t in 'AB' else 150)]] for t in 'ABCD'}
    pats.append(dict(pattern=pat, prior=T['prior'], tested=T['tested'], tiers=T['tiers'], mass=T['mass_frac'], logmass=T['logmass'],
                     meanL=T['mean_L'], top=top))
sources = {}
cb = names['callbook']
# callbook hits name private individuals: keep only tier/slip data in the public page, details go to the gitignored private/ folder
sources['callbook'] = dict(entries=cb['entries'], people=cb['people'], orgs=cb['orgs'], strings=cb['strings13'],
                           hits=[['(withheld)', h['tier'], r3(h['Ls']), r3(h['Lh']), r3(h['Lm']), slips(h['es']), slips(h['eh']), 'nickname' if z.letters(h['name']) != z.letters(h['person']) else 'as listed'] for h in cb['hits']])
priv = os.path.join(os.path.dirname(ROOT), 'private', 'zodiac-z13')
os.makedirs(priv, exist_ok=True)
with open(os.path.join(priv, 'callbook_fits.tsv'), 'w') as f:
    f.write('spelling\ttier\tlisted_as\tcall\ttown\tslips_simple\tslips_homophonic\tL_mix\n')
    for h in cb['hits']:
        f.write(f"{h['name']}\t{h['tier']}\t{h['person']}\t{h['call']}\t{h['town']}\t{[i + 1 for i in h['es']]}\t{[i + 1 for i in h['eh']]}\t{h['Lm']:.3g}\n")
cs = names['case']
sources['case'] = dict(people=cs['people'], groups=cs['groups'], strings=cs['strings13'],
                       hits=[nrow(h, [h['person'], h['group']]) for h in {h['name'].replace('.', ''): h for h in cs['hits']}.values()])
l2 = names['list2014']
sources['list2014'] = dict(names=l2['names'], strings=l2['strings13'], hits=[nrow(h, [h['rank'], h['form']]) for h in l2['hits']])
wt = names['wikititle']
sources['wikititle'] = dict(strings=wt['strings13'], hits=[nrow(h) for h in sorted(wt['hits'], key=lambda h: h['tier'])])

# tested name spellings for the suspects/case list (for the proposals table)
proposals = []
PROPS = [
    ('ALFRED E NEUMAN', 'MAD magazine mascot; Craig P. Bauer\'s favoured reading', 'https://www.history.com/articles/the-zodiac-ciphers-what-we-know'),
    ('MARVIN MERRILL', 'Alex Baber (2024-25), alias of Marvin Margolis; reached through an extra permutation/keyword step, not as a straight substitution', 'https://doranchak.github.io/z13-black-dahlia/'),
]
for p, note, url in PROPS:
    s = z.letters(p)
    c = z.classify(s)
    sc = z.score(s)
    proposals.append(dict(p=p, note=note, url=url, tier=c['tier'], ms=min_slips(s, True), mh=min_slips(s, False), Lm=r3(sc['L_mix'])))
sys.path.insert(0, HERE)
from names_common import SUSPECT_GROUPS, variants
suspects = []
for disp, names_, status in SUSPECT_GROUPS:
    best, n13 = None, 0
    for nm in names_:
        vs = sorted(v for v in variants(nm) if len(z.letters(v)) == 13)
        n13 += len(vs)
        for v in vs:
            k = (min_slips(v, False), min_slips(v, True))
            if best is None or k < best[0]:
                best = (k, v)
    suspects.append(dict(name=disp, status=status, n13=n13, best=best[1] if best else None,
                         ms=best[0][1] if best else None, mh=best[0][0] if best else None))

# ---------------- JS generator lists ----------------
fn = collections.defaultdict(lambda: [0.0, 0.0])
years = set()
with open(os.path.join(DL, 'ssa', 'baby-names.csv')) as f:
    for row in csv.DictReader(f):
        y = int(row['year'])
        if 1900 <= y <= 1955:
            years.add(y)
            fn[row['name'].upper()][0 if row['sex'] == 'boy' else 1] += float(row['percent'])
first = collections.Counter()
for nm, (m, w) in fn.items():
    first[z.letters(nm)] += 0.85 * m / len(years) + 0.15 * w / len(years)
tot = sum(first.values())
sur = collections.Counter()
with open(os.path.join(DL, 'census', 'Names_2010Census.csv')) as f:
    for row in csv.DictReader(f):
        if row['name'] != 'ALL OTHER NAMES':
            sur[z.letters(row['name'])] += int(row['count'])
stot = sum(sur.values())
ini = collections.Counter()
for k, v in first.items():
    ini[k[0]] += v / tot
genlists = dict(first=[[k, round(math.log10(v / tot), 3)] for k, v in first.most_common(1500)],
                last=[[k, round(math.log10(v / stot), 3)] for k, v in sur.most_common(30000) if 2 <= len(k) <= 12],
                mid=[k for k, v in first.most_common(150)],
                ini={k: round(math.log10(v), 3) for k, v in ini.items()},
                firstMass=round(sum(v for k, v in first.most_common(1500)) / tot, 4),
                lastMass=round(sum(v for k, v in sur.most_common(30000)) / stot, 4))

# ---------------- keys ----------------
def keymap(c, p):
    m = collections.defaultdict(collections.Counter)
    for a, b in zip(c, p):
        m[a][b] += 1
    return {a: v.most_common(1)[0][0] for a, v in m.items()}


k408 = keymap(keys['z408_cipher'], keys['z408_plain_as_enciphered'])
k340 = keymap(keys['z340'], keys['z340_plain_transposed_order'])
FONT = ['A', 'E', 'N', 'z', '0', 'K', 'M', '[']
zkeys = dict(z408={z.SYMS[i]: k408.get(FONT[i], '?') for i in range(8)}, z340={z.SYMS[i]: k340.get(FONT[i], '?') for i in range(8)},
             h408=z.Z408_H, h340=z.Z340_H, hz={k: round(v, 2) for k, v in z.H_ZODIAC.items()})

# reference mean likelihoods
ref = dict(phrase=st['mean_L']['mix'], phrase_simple=st['mean_L']['simple'], phrase_hom=st['mean_L']['hom'],
           names={p['pattern']: p['meanL']['mix'] for p in pats},
           names_simple={p['pattern']: p['meanL']['simple'] for p in pats}, names_hom={p['pattern']: p['meanL']['hom'] for p in pats})
# overall name-space mean (pattern priors)
wsum = sum(p['prior'] for p in pats)
ref['name'] = sum(p['prior'] * p['meanL']['mix'] for p in pats) / wsum
ref['name_simple'] = sum(p['prior'] * p['meanL']['simple'] for p in pats) / wsum
ref['name_hom'] = sum(p['prior'] * p['meanL']['hom'] for p in pats) / wsum

D = dict(model=dict(eps=z.EPS, S=z.S_REP, cls=z.CLS, syms=z.SYMS, font=FONT), corpus=corpus,
         names=dict(patterns=pats, sources=sources, n_first=gen['n_first'], n_surnames=gen['n_surnames'], years=gen['years']),
         proposals=proposals, suspects=suspects, gen=genlists, keys=zkeys, ref=ref,
         z32='C9J|#Ok[AMf8?ORTGX6FDVj%HCELzPW9')
json.dump(D, open(os.path.join(ROOT, 'data', 'z13_results.json'), 'w'), indent=0)
tpl = open(os.path.join(HERE, 'report_template.html'), encoding='utf-8').read()
html = tpl.replace('/*__DATA__*/null', json.dumps(D, separators=(',', ':')).replace('</', '<\\/'))
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(html)
print('index.html', len(html), 'bytes;', 'corpus rows', len(corpus_rows), 'nameis', len(nameis_rows))
print('ref', {k: v for k, v in ref.items() if not isinstance(v, dict)})
print('slipkind', dict(slipkind), 'degenerate', dict(degenerate))
print('proposals', [(p['p'], p['tier'], p['ms'], p['mh']) for p in proposals]); print('suspects', [(s['best'], s['ms'], s['mh']) for s in suspects])
print('keys', zkeys['z408'], zkeys['z340'])

from check_js import check
extra = [r[0] for r in corpus_rows[:1500]] + [r[0] for p in pats for t in 'ABCD' for r in p['top'][t][:60]] + ['ALFRED E NEUMAN', 'MARVIN MERRILL']
assert check(D, extra), 'JS engine disagrees with z13lib.py'
