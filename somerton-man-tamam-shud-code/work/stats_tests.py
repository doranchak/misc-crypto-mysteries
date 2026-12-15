"""Letter statistics of the Somerton Man code with calibrated controls.

  A. unigram letter models: log-likelihood of the code's 44 letters under each model (English running text,
     English word initials, poetry initials, verse-line initials, Rubaiyat initials eds 1-5, KJV initials,
     horse-name initials, other languages' initials, uniform) + Monte-Carlo percentile of the code under each.
  B. classifier confusion matrix on held-out 44-letter control samples (real initialisms, running text,
     poetry, horse-name lists, Vigenere and mono-substitution ciphertexts, uniform random).
  C. 'no substitution layer' test: does the code match English-initial frequencies letter-for-letter better
     than after a random relabelling of the alphabet?
  D. word-order test (after Rehling 2014): initial-letter n-gram score of the lines in their written order vs
     within-line shuffles, calibrated on real sentence initialisms and on i.i.d. letters.
  E. Pete Bowes' column of four A's: exact within-line-shuffle probabilities (incl. look-elsewhere).
  F. M vs W: language prior for the two disputed initials.
Usage: python3 stats_tests.py   (reads ../results/models.json, controls.json; writes ../results/stats.json, figures to ../img/)
"""
import os, sys, json, random, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import A, VARIANTS, STRUCK, code, counts

H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', 'results'); IMG = os.path.join(H, '..', 'img')
M = json.load(open(os.path.join(R, 'models.json')))
C = json.load(open(os.path.join(R, 'controls.json')))
scan_S = json.load(open(os.path.join(R, 'scan_summary.json')))['totals'] if os.path.exists(os.path.join(R, 'scan_summary.json')) else None
rng = np.random.default_rng(1948); random.seed(1948)
out = {}

def probs(cnt, alpha=0.5):
    c = np.array(cnt, float) + alpha
    return c / c.sum()

MODELS = {
    'English running text (letters)': M['prose_text'],
    'English word initials (prose)': M['prose_init'],
    'Poetry word initials': M['poetry_init'],
    'Verse-line initials (first word of each line)': M['poetry_lineinit'],
    'Rubaiyat ed.1 initials': M['rubaiyat1_init'],
    'Rubaiyat ed.5 initials': M['rubaiyat5_init'],
    'KJV Bible initials': M['kjv_init'],
    'Horse names: first letter': M['horse_first'],
    'Horse names: all word initials': M['horse_allwords'],
    'Uniform random': [1] * 26,
}
if scan_S:
    MODELS['English word initials (all Gutenberg)'] = scan_S['init']
    MODELS['English running text (all Gutenberg)'] = scan_S['letters']
for k in M:
    if k.endswith('_init') and k.split('_')[0] in ('de', 'fr', 'es', 'it', 'nl', 'pt', 'sv'):
        MODELS[{'de': 'German', 'fr': 'French', 'es': 'Spanish', 'it': 'Italian', 'nl': 'Dutch', 'pt': 'Portuguese', 'sv': 'Swedish'}[k[:2]] + ' word initials'] = M[k]
LP = {k: np.log(probs(v)) for k, v in MODELS.items()}
out['model_freqs'] = {k: [round(float(x), 5) for x in probs(v, 0)] for k, v in MODELS.items()}

# ------------------------------------------------------------------ A
def ll(s, lp): return float(sum(lp[A.index(c)] for c in s))
resA = {}
for v in ['police', 'wikipedia', 'abbott09', 'noXdO', 'V_R']:
    s = code(v); row = {}
    for k, lp in LP.items():
        p = np.exp(lp)
        sims = rng.choice(26, size=(20000, len(s)), p=p)
        simll = lp[sims].sum(axis=1)
        row[k] = dict(ll=ll(s, lp), percentile=float((simll < ll(s, lp)).mean() * 100))
    best = max(row, key=lambda k: row[k]['ll'])
    for k in row:
        row[k]['log10_bf_vs_best'] = (row[k]['ll'] - row[best]['ll']) / math.log(10)
    resA[v] = row
out['A_unigram'] = resA
print('A. code (police) log-likelihoods:')
for k, r in sorted(resA['police'].items(), key=lambda x: -x[1]['ll']):
    print('   %-48s LL %7.1f  log10BF %6.1f  pct %5.1f' % (k, r['ll'], r['log10_bf_vs_best'], r['percentile']))
print('   with struck line included:', {k: round(ll(code('police', True), lp), 1) for k, lp in LP.items() if 'prose' in k or 'running' in k})

# ------------------------------------------------------------------ B
def vig(s, p):
    key = rng.integers(0, 26, p)
    return ''.join(A[(A.index(c) + key[i % p]) % 26] for i, c in enumerate(s))
def mono(s):
    perm = rng.permutation(26)
    return ''.join(A[perm[A.index(c)]] for c in s)
classes = {
    'real English initialisms (prose)': C['prose_init44'][:1500],
    'real verse initialisms (poetry)': C['poetry_init44'][:1500],
    'English running text (transposition)': C['prose_text44'][:1500],
    'horse-name list (first letters)': C['horse_list44'][:1500],
    'Vigenere ciphertext (period 5)': [vig(s, 5) for s in C['prose_text44'][1500:3000]],
    'mono-substitution of English text': [mono(s) for s in C['prose_text44'][1500:3000]],
    'mono-substitution of English initials': [mono(s) for s in C['prose_init44'][1500:3000]],
    'uniform random letters': [''.join(random.choice(A) for _ in range(44)) for _ in range(1500)],
}
cands = ['English word initials (prose)', 'Poetry word initials', 'English running text (letters)',
         'Horse names: first letter', 'Uniform random']
conf = {}
for cl, samples in classes.items():
    tally = {k: 0 for k in cands}
    for s in samples:
        b = max(cands, key=lambda k: ll(s, LP[k])); tally[b] += 1
    conf[cl] = {k: round(100 * v / len(samples), 1) for k, v in tally.items()}
code_choice = max(cands, key=lambda k: ll(code('police'), LP[k]))
out['B_confusion'] = dict(candidates=cands, rows=conf, code_choice=code_choice)
print('B. classifier (rows = true class, % assigned):')
for cl, r in conf.items(): print('   %-42s %s' % (cl, r))
print('   code ->', code_choice)

# IC
def ic(s):
    c = np.array(counts(s)); n = c.sum(); return float((c * (c - 1)).sum() / (n * (n - 1)))
icd = {cl: [ic(s) for s in samples] for cl, samples in classes.items()}
out['IC'] = dict(code=ic(code('police')), classes={cl: dict(mean=float(np.mean(v)), p05=float(np.percentile(v, 5)), p95=float(np.percentile(v, 95)),
                 frac_ge_code=float((np.array(v) >= ic(code('police'))).mean())) for cl, v in icd.items()})
print('   IC code %.4f' % ic(code('police')), {cl: round(np.mean(v), 4) for cl, v in icd.items()})

# ------------------------------------------------------------------ C
pI = probs(M['prose_init'], 0)
cc = np.array(counts(code('police')), float)
obs = float(np.corrcoef(cc, pI)[0, 1])
perm_r = [float(np.corrcoef(cc, pI[rng.permutation(26)])[0, 1]) for _ in range(20000)]
out['C_identity'] = dict(r_code_vs_English_initials=obs, perm_mean=float(np.mean(perm_r)), p_value=float((np.array(perm_r) >= obs).mean()))
# also: same test for mono-sub of initialisms vs real initialisms (power)
r_real = [float(np.corrcoef(np.array(counts(s), float), pI)[0, 1]) for s in C['prose_init44'][:1000]]
r_mono = [float(np.corrcoef(np.array(counts(s), float), pI)[0, 1]) for s in classes['mono-substitution of English initials'][:1000]]
out['C_identity'].update(real_initialisms_mean_r=float(np.mean(r_real)), mono_initialisms_mean_r=float(np.mean(r_mono)),
                         real_frac_below_code=float((np.array(r_real) < obs).mean()), mono_frac_ge_code=float((np.array(r_mono) >= obs).mean()))
print('C. corr(code counts, English initial freq) = %.3f; random relabelling p = %.5f; real initialisms mean r %.3f; mono-sub initialisms mean r %.3f' %
      (obs, out['C_identity']['p_value'], np.mean(r_real), np.mean(r_mono)))

# ------------------------------------------------------------------ D
def ngram_model(ng, uni_counts, n):
    """returns function scoring a string with an interpolated n-gram model of initials (n<=4)."""
    tabs = {k: {kk: float(vv) for kk, vv in ng[str(k)].items()} for k in range(2, n + 1)}
    uni = probs(uni_counts)
    ctx = {}
    for k in range(2, n + 1):
        cnt = {}
        for g, v in tabs[k].items(): cnt[g[:-1]] = cnt.get(g[:-1], 0) + v
        ctx[k] = cnt
    lam = {2: 0.6, 3: 0.25, 4: 0.15}
    def lp(s):
        t = 0.0
        for i, ch in enumerate(s):
            p = (1 - sum(lam[k] for k in range(2, n + 1))) * uni[A.index(ch)]
            for k in range(2, n + 1):
                if i - k + 1 >= 0:
                    g = s[i - k + 1:i + 1]; c0 = ctx[k].get(g[:-1], 0)
                    p += lam[k] * ((tabs[k].get(g, 0) + 0.1) / (c0 + 2.6) if c0 else uni[A.index(ch)])
                else:
                    p += lam[k] * uni[A.index(ch)]
            t += math.log(p)
        return t
    return lp

def order_pct(lines, lp, k=2000):
    real = sum(lp(x) for x in lines)
    sh = [sum(lp(''.join(random.sample(x, len(x)))) for x in lines) for _ in range(k)]
    return float((np.array(sh) < real).mean() * 100)

resD = {}
for mname, ngk, unik in [('prose', 'prose_ngrams', 'prose_init'), ('poetry', 'poetry_ngrams', 'poetry_init')]:
    for n in (2, 3, 4):
        lp = ngram_model(M[ngk], M[unik], n)
        row = {v: order_pct(VARIANTS[v], lp, 3000) for v in ['police', 'wikipedia']}
        ctl_real = [order_pct(x, lp, 300) for x in (C['prose_lines'] if mname == 'prose' else C['poetry_lines'])[:150]]
        uni = probs(M[unik], 0)
        ctl_iid = [order_pct([''.join(rng.choice(list(A), size=L, p=uni)) for L in (9, 11, 11, 13)], lp, 300) for _ in range(150)]
        row['control_real_initialisms'] = dict(median=float(np.median(ctl_real)), frac_ge95=float((np.array(ctl_real) >= 95).mean()), frac_ge99=float((np.array(ctl_real) >= 99).mean()))
        row['control_iid_letters'] = dict(median=float(np.median(ctl_iid)), frac_ge95=float((np.array(ctl_iid) >= 95).mean()), frac_ge99=float((np.array(ctl_iid) >= 99).mean()))
        resD[f'{mname}_n{n}'] = row
        print('D. order test %s n=%d: code police %.1f wiki %.1f | real initialisms median %.1f (>=95: %.2f) | iid median %.1f (>=95: %.2f)' %
              (mname, n, row['police'], row['wikipedia'], row['control_real_initialisms']['median'], row['control_real_initialisms']['frac_ge95'],
               row['control_iid_letters']['median'], row['control_iid_letters']['frac_ge95']))
out['D_order'] = resD

# ------------------------------------------------------------------ E
L = VARIANTS['police']
def col_hits(lines, offsets=(0, 0, 0, 0)):
    """letters that appear in the same column in all four lines (lines shifted by offsets)"""
    hits = []
    for col in range(-5, 20):
        chars = []
        for x, o in zip(lines, offsets):
            j = col - o
            chars.append(x[j] if 0 <= j < len(x) else None)
        if None not in chars and len(set(chars)) == 1: hits.append((col, chars[0]))
    return hits
N = 200000
cntA7 = cntAny = cntA = 0
for _ in range(N):
    sh = [''.join(random.sample(x, len(x))) for x in L]
    h = col_hits(sh)
    if h: cntAny += 1
    if any(c == 'A' for _, c in h): cntA += 1
    if (6, 'A') in h: cntA7 += 1
out['E_columnA'] = dict(observed=col_hits(L), p_A_in_col7=cntA7 / N, p_any_A_column=cntA / N, p_any_letter_column=cntAny / N,
                        pelling_1_in_131=1 / 131)
print('E. column of As observed', col_hits(L), 'p(A col7)=%.4f p(any A col)=%.4f p(any letter col)=%.4f' % (cntA7 / N, cntA / N, cntAny / N))

# ------------------------------------------------------------------ F
pl = probs(M['poetry_lineinit'], 0); pw = probs(M['prose_init'], 0)
out['F_MW'] = dict(verse_line_initial_M=float(pl[A.index('M')]), verse_line_initial_W=float(pl[A.index('W')]),
                   word_initial_M=float(pw[A.index('M')]), word_initial_W=float(pw[A.index('W')]),
                   verse_line_initial_N=float(pl[A.index('N')]), word_initial_N=float(pw[A.index('N')]))
print('F.', out['F_MW'])

json.dump(out, open(os.path.join(R, 'stats.json'), 'w'), indent=1)

# ------------------------------------------------------------------ figure: letter frequencies
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
cc = np.array(counts(code('police')), float); cc /= cc.sum()
fig, ax = plt.subplots(figsize=(11, 4.2), dpi=110)
x = np.arange(26); w = 0.27
ax.bar(x - w, cc, w, label='Somerton code (44 letters, police reading)', color='#c0392b')
ax.bar(x, probs(M['prose_init'], 0), w, label='English word initials (Gutenberg prose)', color='#2e86c1')
ax.bar(x + w, probs(M['prose_text'], 0), w, label='English running text', color='#aab7b8')
ax.set_xticks(x); ax.set_xticklabels(list(A)); ax.set_ylabel('relative frequency'); ax.legend(frameon=False, fontsize=9)
ax.spines[['top', 'right']].set_visible(False); fig.tight_layout(); fig.savefig(os.path.join(IMG, 'letter_frequencies.png'))
print('figure written')
