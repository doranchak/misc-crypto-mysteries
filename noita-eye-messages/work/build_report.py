"""Build ../index.html from report_template.html plus computed data.

Run from anywhere:  python3 -I work/build_report.py
Inputs (all in work/): raw_lines.json, claim_plaintexts.json, alignments.json,
claim_corpus_results.json, scorecard_results.json, d2_keys.json,
solution/explain.json (run solution/explain.py first).
"""
import sys, os, json, collections, itertools, random, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from noita import load, load_lines, NAMES, ascii32
import gaps as G
import mtf_test as MT

M = load()
LINES = load_lines()
J = lambda f: json.load(open(os.path.join(HERE, f)))

# ---------------------------------------------------------------- claim support
claim = J('claim_plaintexts.json')

def support(version):
    """Category per known letter: src (the quotation itself), same (identical trigram at the
    same index in the message the letter was copied from), diff (copied at the same index
    although the trigram differs), shift (copied at an isomorph shift)."""
    texts = {n: claim[version + n] for n in NAMES}
    sources = {'E4': texts['E4']}
    if version == 'B':
        sources['E1'] = '*' + '?' * 31 + texts['E1'][32:]
    out = {}
    for n in NAMES:
        t = texts[n]; cat = [''] * len(t); used = set()
        if n == 'E4':
            out[n] = ['src' if ch not in '?*' else '' for ch in t]; continue
        if n == 'E1' and version == 'B':
            for i in range(32, len(t)): cat[i] = 'src'
        i = 0
        while i < len(t):
            if t[i] in '?*' or cat[i]:
                i += 1; continue
            j = i
            while j < len(t) and t[j] not in '?*' and not cat[j]: j += 1
            run = t[i:j]; best = None
            cands = []
            for sname, stext in sources.items():
                if sname == n: continue
                k = stext.find(run)
                while k != -1:
                    cands.append((sname, i - k)); k = stext.find(run, k + 1)
            if cands:
                # prefer a shift this message already uses (keeps "lime"+"atwhich" together), else the smallest
                cands.sort(key=lambda c: (c not in used, abs(c[1])))
                best = cands[0]; used.add(best)
            for p in range(i, j):
                if best is None: cat[p] = '?'
                else:
                    sname, s = best
                    if s == 0:
                        cat[p] = 'same' if p < len(M[sname]) and M[n][p] == M[sname][p] else 'diff'
                    else:
                        cat[p] = 'shift'
                    cat[p] += ':' + sname + ':' + str(s)
            i = j
        out[n] = cat
    return out

claim_support = {'A': support('A'), 'B': support('B')}
claim_counts = {}
for v in 'AB':
    c = collections.Counter()
    for n in NAMES:
        for x in claim_support[v][n]:
            if x: c[x.split(':')[0]] += 1
    claim_counts[v] = dict(c)

# ---------------------------------------------------------------- statistics
raw, dedup, lst = G.pairs(M)
L = [len(M[n]) for n in NAMES]
gapstats = [dict(d=d, raw=raw[d], dedup=dedup[d], expected=round(sum(max(0, l - d) for l in L) / 83, 2))
            for d in range(1, 21)]
d4_list = [dict(msg=a, pos=b, text=c) for a, b, c in lst[4]]
d2_list = [dict(msg=a, pos=b, text=c) for a, b, c in lst[2]]

# chance of zero doubles in a no-structure model
exp_d1 = gapstats[0]['expected']
p_zero = math.exp(-exp_d1)

# recency ranks
real = []
for n in NAMES: real += MT.ranks(M[n])
rk = collections.Counter(real)
random.seed(1)
null_counts = collections.Counter(); T = 300
for _ in range(T):
    for n in NAMES:
        for r in MT.ranks(MT.rand_nodouble(len(M[n]))): null_counts[r] += 1
mtf = dict(n=len(real), max=max(real),
           eye=[rk.get(i, 0) for i in range(0, 70)],
           null=[round(null_counts.get(i, 0) / T, 2) for i in range(0, 70)])

values_used = sorted(set(v for n in NAMES for v in M[n]))
freq = collections.Counter(v for n in NAMES for v in M[n])

facts = [dict(name=n, len=len(M[n]), distinct=len(set(M[n])), first=M[n][0],
              rows=len(LINES[n]), eyes=sum(len(l) for l in LINES[n])) for n in NAMES]

# --------------------------------------------------------------- alignments
al = J('alignments.json')
for r in al['isomorph']:
    short = [p for p in r['pairs'] if p[1] - p[0] <= 20]
    r['span'] = [min(p[0] for p in short), max(p[1] for p in short)]

# --------------------------------------------------------------- round 3: the solution
SE = J('solution/explain.json')
sys.path.insert(0, os.path.join(HERE, 'solution'))
from verify_solution import ALPHA as SOL_ALPHA, SEED as SOL_SEED
sol = dict(
    seed=SOL_SEED, deck0=SE['deck0'], alpha=[SOL_ALPHA.get(p, '') for p in range(83)],
    plaintexts=SE['plaintexts'], slots=SE['slots'], forbidden=SE['forbidden_bigrams'],
    forbidden_per_1036=SE['forbidden_per_1036'], gap_eyes=SE['gap_eyes'], gap_sim=SE['gap_sim'],
    gap_random=SE['gap_random'], literal=SE['literal'], isomorph=SE['isomorph'],
    claim=SE['claim'], claim_base=SE['claim_base'],
    div={k: [[r['diff'], int(r['same_ct'])] for r in v] for k, v in SE['divergence'].items()},
)

data = dict(
    names=NAMES, lines=LINES, tri={n: M[n] for n in NAMES},
    claim=claim, claim_support=claim_support, claim_counts=claim_counts,
    gaps=gapstats, d4=d4_list, d2=d2_list, p_zero_doubles=p_zero,
    mtf=mtf, facts=facts, nvalues=len(values_used), vmin=values_used[0], vmax=values_used[-1],
    freq=[freq.get(v, 0) for v in range(83)],
    corpus=J('claim_corpus_results.json'),
    scorecard=J('scorecard_results.json'), d2keys=J('d2_keys.json'),
    alignments=al,
    sol=sol,
    r2=dict(
        chain_clean=J('chain_clean.json'), window_cycles=J('window_cycles.json'),
        window_pairs_planted=J('window_pairs_planted.json'), chain_dihedral=J('chain_dihedral.json'),
        chain_robust=J('chain_robust.json'),
        deck_swap=J('deck_swap.json'), deck_cut=J('deck_cut.json'),
        deck_resync=J('deck_resync.json'), deck_resync2=J('deck_resync2.json'), header=J('header.json')),
)

tpl = open(os.path.join(HERE, 'report_template.html'), encoding='utf-8').read()
html = tpl.replace('/*__DATA__*/null', json.dumps(data, separators=(',', ':')))
out = os.path.join(os.path.dirname(HERE), 'index.html')
open(out, 'w', encoding='utf-8').write(html)
print('wrote', out, len(html), 'bytes')
print('claim support counts', claim_counts)
