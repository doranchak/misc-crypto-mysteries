"""Z13 name generator: builds candidate names from several sources and tests each against Z13.

Sources
  callbook   Summer 1969 Radio Amateur Callbook, 6th call district (California etc.), ~39.9k licensees
  case       people connected to the Zodiac case (user's zodiac-names.txt) + suspects named in Wikipedia's
             "Zodiac Killer" article + a few thematic names (Mikado, The Most Dangerous Game, MAD)
  list2014   all-names-z13-list2-sorted.txt (69.6k common 13-letter first+last names)
  wikititle  every English Wikipedia article title (Nov 2023 dump) that has 13 letters
  generated  SSA first names (top-1000 per year, births 1900-1955) x Census 2010 surnames in 10 name
             patterns (FIRST LAST, FIRST I LAST, FIRST MIDDLE LAST, NICK LAST, LAST FIRST, TITLE LAST, ...)
             crossed exhaustively by the C program namefit.

usage: python namegen.py DL_DIR SCRATCH OUT_JSON      (DL_DIR holds ssa/baby-names.csv and census/Names_2010Census.csv)
"""
import sys, os, csv, json, math, re, subprocess, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import z13lib as z

DL, SCR, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
DOWN = os.path.expanduser('~/Downloads')
os.makedirs(SCR, exist_ok=True)

from names_common import SUSPECTS, NICK, TITLES, SUFFIXES, PARTICLES, ORGWORDS, L, parse_person, variants


def test_strings(items):
    """items: iterable of (display, meta) -> list of hit dicts (tier A-D only) and count of 13-letter strings."""
    hits, n13, seen = [], 0, set()
    for disp, meta in items:
        s = L(disp)
        if len(s) != 13 or (s, meta.get('id')) in seen:
            continue
        seen.add((s, meta.get('id')))
        n13 += 1
        c = z.classify(s)
        if c['tier']:
            sc = z.score(s)
            h = dict(name=disp, tier=c['tier'], es=c['err_simple'], eh=c['err_hom'], Ls=sc['L_simple'], Lh=sc['L_hom'], Lm=sc['L_mix'])
            h.update(meta)
            hits.append(h)
    return hits, n13


results = {}

# ---------- 1. 1969 callbook ----------
cb_items, cb_people, cb_orgs = [], 0, 0
with open(os.path.join(DOWN, 'Summer_1969_District_6_corrected.tsv'), encoding='utf-8', errors='replace') as f:
    for row in csv.DictReader(f, delimiter='\t'):
        nm = (row.get('name') or '').strip()
        if not nm:
            continue
        meta = dict(id=row['call'], call=row['call'], town=(row.get('town') or '').title(), state=(row.get('state') or '').title())
        if ORGWORDS.search(nm.upper()):
            cb_orgs += 1
            cb_items.append((nm.upper(), dict(meta, person=nm.upper(), org=1)))
            continue
        cb_people += 1
        for v in variants(nm):
            cb_items.append((v, dict(meta, person=nm.upper())))
hits, n13 = test_strings(cb_items)
results['callbook'] = dict(entries=cb_people + cb_orgs, people=cb_people, orgs=cb_orgs, strings13=n13, hits=hits)
print('callbook', cb_people, cb_orgs, n13, collections.Counter(h['tier'] for h in hits))

# ---------- 2. case names, suspects, thematic ----------
case = [l.strip() for l in open(os.path.join(DOWN, 'zodiac-names.txt'), encoding='utf-8') if l.strip()]
suspects = SUSPECTS
thematic = ['Alfred E Neuman', 'Alfred E. Neuman', 'Ko-Ko', 'Nanki-Poo', 'Yum-Yum', 'Pooh-Bah', 'Pish-Tush', 'Katisha',
            'The Lord High Executioner', 'Titwillow', 'General Zaroff', 'Count Zaroff', 'Sanger Rainsford', 'Ivan',
            'The Red Phantom', 'Red Phantom', 'Harry Callahan', 'Dirty Harry', 'Count Marco', 'Mr Bomb', 'The Zodiac',
            'Zodiac Killer', 'Spy vs Spy', 'Antonio Prohias', 'Mort Drucker', 'Don Martin', 'Al Jaffee', 'William Gaines',
            'Harvey Kurtzman']
case_items = []
for grp, names in (('case', case), ('suspect', suspects), ('thematic', thematic)):
    for nm in names:
        for v in variants(nm):
            case_items.append((v, dict(id=grp + ':' + nm, person=nm, group=grp)))
hits, n13 = test_strings(case_items)
results['case'] = dict(people=len(case) + len(suspects) + len(thematic), strings13=n13, hits=hits,
                       groups=dict(case=len(case), suspect=len(suspects), thematic=len(thematic)))
print('case', n13, collections.Counter(h['tier'] for h in hits))

# ---------- 3. 2014 list ----------
l2 = [l.strip() for l in open(os.path.join(DOWN, 'all-names-z13-list2-sorted.txt'), encoding='utf-8') if l.strip()]
items = []
for rank, nm in enumerate(l2, 1):
    items.append((nm.upper(), dict(id='l2:%d' % rank, rank=rank, form='first last')))
    w = nm.upper().split()
    if len(w) == 2:
        items.append((w[1] + ' ' + w[0], dict(id='l2r:%d' % rank, rank=rank, form='last first')))
hits, n13 = test_strings(items)
results['list2014'] = dict(names=len(l2), strings13=n13, hits=hits)
print('list2014', n13, collections.Counter(h['tier'] for h in hits))

# ---------- 4. SSA x Census generator ----------
fn = collections.defaultdict(lambda: [0.0, 0.0])
years = set()
with open(os.path.join(DL, 'ssa', 'baby-names.csv')) as f:
    for row in csv.DictReader(f):
        y = int(row['year'])
        if 1900 <= y <= 1955:
            years.add(y)
            fn[row['name'].upper()][0 if row['sex'] == 'boy' else 1] += float(row['percent'])
ny = len(years)
first = {}
for nm, (m, w) in fn.items():
    nm = L(nm)
    if nm:
        first[nm] = first.get(nm, 0) + 0.85 * m / ny + 0.15 * w / ny
tot = sum(first.values())
first = {k: v / tot for k, v in first.items()}
sur = {}
with open(os.path.join(DL, 'census', 'Names_2010Census.csv')) as f:
    for row in csv.DictReader(f):
        nm = L(row['name'])
        if nm and row['name'] != 'ALL OTHER NAMES':
            sur[nm] = sur.get(nm, 0) + int(row['count'])
tot = sum(sur.values())
sur = {k: v / tot for k, v in sur.items()}
# middle initial distribution ~ first letters of (male-weighted) first names
ini = collections.Counter()
for k, v in first.items():
    ini[k[0]] += v
nick = collections.Counter()
for k, v in NICK.items():
    for n in v:
        nick[n] += first.get(k, 0) / len(v)
firsts_sorted = sorted(first, key=lambda k: -first[k])
mids = firsts_sorted[:150]
midp = {k: first[k] / sum(first[m] for m in mids) for k in mids}
TL_TITLES = ['MR', 'MRS', 'MISS', 'DR', 'REV', 'SGT', 'CAPT', 'LT', 'PROF', 'MISTER', 'DOCTOR', 'PROFESSOR', 'CAPTAIN',
             'SERGEANT', 'REVEREND', 'FATHER', 'BROTHER', 'UNCLE', 'COUNT', 'GENERAL', 'COLONEL', 'MAJOR', 'OFFICER',
             'DETECTIVE', 'AGENT', 'JUDGE', 'SIR', 'LORD', 'LADY', 'KING', 'PRINCE', 'SISTER', 'AUNT', 'BARON', 'DUKE']
PATTERNS = {   # pattern -> (prior, prefixes {letters: (p, label)}, suffixes)
    'FIRST LAST': 0.35, 'FIRST I LAST': 0.20, 'FIRST MIDDLE LAST': 0.15, 'NICK LAST': 0.08, 'FIRST LAST JR/SR/II/III': 0.05,
    'LAST FIRST': 0.05, 'TITLE LAST': 0.04, 'TITLE FIRST LAST': 0.03, 'I MIDDLE LAST': 0.03, 'NICK I LAST': 0.02}


def write_list(fn_, d):
    with open(fn_, 'w') as f:
        for letters_, (p, lab) in d.items():
            if 1 <= len(letters_) <= 12 and p > 0:
                f.write(f'{letters_}\t{math.log10(p):.5f}\t{lab}\n')


FL = {k: (v, k) for k, v in first.items()}
SUR = {k: (v, k) for k, v in sur.items() if len(k) <= 12}
lists = {}
lists['FIRST LAST'] = (FL, SUR)
lists['FIRST I LAST'] = ({k + c: (v * ini[c], f'{k} {c}') for k, v in first.items() if len(k) <= 10 for c in ini}, SUR)
top1000 = firsts_sorted[:1000]
lists['FIRST MIDDLE LAST'] = ({a + b: (first[a] * midp[b], f'{a} {b}') for a in top1000 for b in mids if a != b and len(a) + len(b) <= 11}, SUR)
lists['NICK LAST'] = ({k: (v, k) for k, v in nick.items()}, SUR)
sfx = {'JR': 0.6, 'SR': 0.25, 'II': 0.1, 'III': 0.05}
lists['FIRST LAST JR/SR/II/III'] = (FL, {k + s: (v * q, f'{k} {s}') for k, v in sur.items() for s, q in sfx.items() if len(k + s) <= 12})
lists['LAST FIRST'] = ({k: (v, k) for k, v in sur.items() if len(k) <= 11}, FL)
tw = {t: 1.0 / len(TL_TITLES) for t in TL_TITLES}
lists['TITLE LAST'] = ({t: (p, t) for t, p in tw.items()}, SUR)
lists['TITLE FIRST LAST'] = ({t + k: (tw[t] * v, f'{t} {k}') for t in ['MR', 'MRS', 'MISS', 'DR', 'REV', 'SGT', 'CAPT', 'LT', 'PROF'] for k, v in first.items() if len(t + k) <= 11}, SUR)
lists['I MIDDLE LAST'] = ({c + b: (ini[c] * midp[b], f'{c} {b}') for c in ini for b in mids}, SUR)
lists['NICK I LAST'] = ({k + c: (v * ini[c], f'{k} {c}') for k, v in nick.items() for c in ini}, SUR)

gen = {}
all_abc = {}
procs = []
NAMEFIT = os.path.join(SCR, 'namefit')
subprocess.run(['cc', '-O3', '-o', NAMEFIT, os.path.join(HERE, 'namefit.c'), '-lm'], check=True)
for pat, (pre, suf) in lists.items():
    tag = re.sub('[^A-Z]', '_', pat)
    pf, sf, of = (os.path.join(SCR, f'{tag}_{x}') for x in ('pre.tsv', 'suf.tsv', 'out.tsv'))
    write_list(pf, pre)
    write_list(sf, suf)
    procs.append((pat, of, subprocess.Popen([NAMEFIT, pat, pf, sf], stdout=open(of, 'w'))))
for pat, of, pr in procs:
    pr.wait()
    hits, T = [], None
    for line in open(of):
        f = line.rstrip('\n').split('\t')
        if f[0] == 'T':
            T = dict(tested=int(f[2]), A=int(f[3]), PH=int(f[4]), S1=int(f[5]), H1=int(f[6]), logmass=float(f[7]))
            continue
        name = f'{f[2]} {f[3]}'
        s = L(name)
        c = z.classify(s)
        sc = z.score(s)
        lp = float(f[4]) + math.log10(PATTERNS[pat])
        hits.append(dict(name=name, tier=c['tier'], es=c['err_simple'], eh=c['err_hom'], Ls=sc['L_simple'], Lh=sc['L_hom'],
                         Lm=sc['L_mix'], logprior=lp))
    # prior mass per tier (normalised by the mass of all tested 13-letter strings of this pattern)
    mass = collections.Counter()
    sumL = collections.Counter()
    for h in hits:
        w = 10 ** (h['logprior'] - math.log10(PATTERNS[pat]))
        mass[h['tier']] += w
        sumL['mix'] += w * h['Lm']
        sumL['simple'] += w * h['Ls']
        sumL['hom'] += w * h['Lh']
    T['mean_L'] = {k: v / 10 ** T['logmass'] for k, v in sumL.items()}
    all_abc[pat] = [h for h in hits if h['tier'] in 'ABC']
    T['mass_frac'] = {t: mass[t] / 10 ** T['logmass'] for t in 'ABCD'}
    T['tiers'] = dict(collections.Counter(h['tier'] for h in hits))
    T['prior'] = PATTERNS[pat]
    hits.sort(key=lambda h: -(h['logprior'] + math.log10(max(h['Lm'], 1e-300))))
    gen[pat] = dict(stats=T, n_hits=len(hits), hits=hits[:1000],
                    top_by_tier={t: sorted([h for h in hits if h['tier'] == t], key=lambda h: -h['logprior'])[:(100000 if t in 'AB' else 400)] for t in 'ABCD'})
    print(pat, T['tested'], T['tiers'], {k: '%.2e' % v for k, v in T['mass_frac'].items()})
with open(os.path.join(os.path.dirname(HERE), 'data', 'generated_name_fits_ABC.tsv'), 'w') as f:
    f.write('tier\tpattern\tname\tlog10_prior\tL_simple\tL_hom\tL_mix\tslips_simple\tslips_hom\n')
    for pat, hs in sorted(all_abc.items()):
        for h in sorted(hs, key=lambda h: (h['tier'], -h['logprior'])):
            f.write(f"{h['tier']}\t{pat}\t{h['name']}\t{h['logprior']:.2f}\t{h['Ls']:.3g}\t{h['Lh']:.3g}\t{h['Lm']:.3g}\t{','.join(str(i + 1) for i in h['es'])}\t{','.join(str(i + 1) for i in h['eh'])}\n")
results['generated'] = dict(patterns=gen, n_first=len(first), n_surnames=len(sur), years=[min(years), max(years)])

# ---------- 5. Wikipedia titles ----------
wt = os.path.join(SCR, 'wikititles13.tsv')
if os.path.exists(wt):
    items = []
    for line in open(wt, encoding='utf-8'):
        t = line.rstrip('\n')
        items.append((t, dict(id=t)))
    hits, n13 = test_strings(items)
    results['wikititle'] = dict(strings13=n13, hits=hits)
    print('wikititle', n13, collections.Counter(h['tier'] for h in hits))

json.dump(results, open(OUT, 'w'))
