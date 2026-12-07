"""T5: were the last 18 symbols copied from earlier rows?  Statistics for row 24 / the last 18 vs
(a) genuine rows of the cipher and (b) simulated genuine encipherment of English with the Z408 key."""
import sys, os, json, random, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z408lib import *
R = ROWS
random.seed(340)
def corr_matches(row, r8=R[7], r16=R[15]):
    return [c for c in range(17) if row[c] == r8[c] or row[c] == r16[c]]
def maxrun_samecol(row, earlier):
    best = 0
    for e in earlier:
        run = 0
        for c in range(17):
            run = run + 1 if row[c] == e[c] else 0
            best = max(best, run)
    return best
def max_samecol(row, earlier):
    return max(sum(a == b for a, b in zip(row, e)) for e in earlier)
def frag_cov(seg, rest, minlen):
    cov = set()
    for L in range(minlen, len(seg) + 1):
        hit = False
        for i in range(len(seg) - L + 1):
            if seg[i:i+L] in rest:
                hit = True; cov.update(range(i, i + L))
        if not hit: break
    return len(cov)
obs = {
    'corr_matches': len(corr_matches(R[23])),
    'corr_cols': [c + 1 for c in corr_matches(R[23])],
    'maxrun_samecol': maxrun_samecol(R[23], R[:23]),
    'max_samecol': max_samecol(R[23], R[:23]),
    'cov2': frag_cov(LAST, BODY_C, 2), 'cov3': frag_cov(LAST, BODY_C, 3)}
# genuine rows of part 3 vs their counterparts
genuine_rows = {r + 1: len([c for c in range(17) if R[r][c] in (R[r-8][c], R[r-16][c])]) for r in range(16, 23)}
# simulation: English 17-letter rows enciphered with the Z408 key, homophones picked at random (part-3 style)
letters = re.sub('[^A-Z]', '', open(os.path.join(HERE, '..', '..', 'zodiac-z32-cipher', 'data', 'zodiac-letters-combined.txt')).read().upper())
# remove every stretch of the letters that repeats a 12-letter piece of the Z408 plaintext (the quoted solution)
grams = {BODY_P[i:i+12] for i in range(len(BODY_P) - 11)} | {LASTP[:12], LASTP[6:]}
keep = [True] * len(letters)
for i in range(len(letters) - 11):
    if letters[i:i+12] in grams:
        for k in range(i, i + 12): keep[k] = False
letters = ''.join(c if k else '#' for c, k in zip(letters, keep))
print('masked', letters.count('#'), 'of', len(letters), 'letters (quoted Z408 solution)')
NS = int(os.environ.get('NS', 200000))
hom = {L: v for L, v in HOMS.items()}
mx = collections.Counter(); need = collections.Counter(); runs = collections.Counter(); cov3s = collections.Counter(); cov2s = collections.Counter()
for t in range(NS):
    j = random.randrange(len(letters) - 18)
    pt = letters[j:j+18]
    if any(c not in hom for c in pt): continue   # masked text or letters with no Z408 symbol (J, Q, Z)
    ct = ''.join(random.choice(hom[c]) for c in pt)
    row = ct[1:]
    need[len(corr_matches(row))] += 1
    runs[maxrun_samecol(row, R[:23])] += 1
    mx[max_samecol(row, R[:23])] += 1
    if t < 20000:
        cov3s[frag_cov(ct, BODY_C, 3)] += 1; cov2s[frag_cov(ct, BODY_C, 2)] += 1
tot = sum(need.values()); tot2 = sum(cov3s.values())
res = {'obs': obs, 'genuine_part3_rows_corr_matches': genuine_rows,
       'sim_n': tot, 'sim_corr_matches': dict(sorted(need.items())), 'p_corr': sum(v for k, v in need.items() if k >= obs['corr_matches']) / tot,
       'sim_max_samecol': dict(sorted(mx.items())), 'p_max_samecol': sum(v for k, v in mx.items() if k >= obs['max_samecol']) / tot,
       'genuine_rows_max_samecol_with_earlier': {r + 1: max_samecol(R[r], R[:r]) for r in range(1, 23)},
       'sim_maxrun': dict(sorted(runs.items())), 'p_run': sum(v for k, v in runs.items() if k >= obs['maxrun_samecol']) / tot,
       'sim_cov_n': tot2, 'sim_cov3': dict(sorted(cov3s.items())), 'p_cov3': sum(v for k, v in cov3s.items() if k >= obs['cov3']) / tot2,
       'sim_cov2': dict(sorted(cov2s.items())), 'p_cov2': sum(v for k, v in cov2s.items() if k >= obs['cov2']) / tot2}
print(json.dumps({k: v for k, v in res.items() if k.startswith('p_') or k in ('obs', 'genuine_rows_max_samecol_with_earlier', 'sim_max_samecol')}))
json.dump(res, open(os.path.join(HERE, 'results', 'copytest.json'), 'w'))
