"""Statistics for the report (prints numbers only; writes results/analysis.json)."""
import sys, os, json, math, random, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cipher, coverage
from common import ROWS, CT, EN, score
HERE = os.path.dirname(os.path.abspath(__file__))
K = {'1': 9, '2': 12, '3': 12}
PAD = {'1': 'nauru', '2': 'elsalvadorvanuatu', '3': 'elsalvadorvanuatu'}
NAME = {'1': 'book', '2': 'lyrics', '3': 'quote'}
def ic(s):
    from collections import Counter
    c = Counter(s); n = len(s)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))
def chi_shift(s):
    from collections import Counter
    c = Counter(s); n = len(s); out = []
    for k in range(26):
        chi = 0
        for i, L in enumerate('abcdefghijklmnopqrstuvwxyz'):
            e = EN[L] / 100 * n; o = c.get(chr((i + k) % 26 + 97), 0)
            chi += (o - e) ** 2 / e
        out.append((chi, k))
    return sorted(out)
def route_only(rows, k):
    """undo boustrophedon + column route but NOT the zip"""
    R, C = len(rows), len(rows[0])
    grid = [r if i % 2 == 0 else r[::-1] for i, r in enumerate(rows)]
    out = [grid[r][c] for c in range(C - 1, -1, -1) for r in range(R - 1, -1, -1)]
    return cipher.caesar(''.join(out), -k)
res = {}
random.seed(1)
for key in '123':
    rows = ROWS[key]; R, C = len(rows), len(rows[0]); k = K[key]; ct = CT[key]
    raw = cipher.decrypt_rows(rows, k)
    plain = cipher.undouble(raw[:-len(PAD[key])])
    shifted = cipher.caesar(ct, -k)
    from collections import Counter
    cf = Counter(shifted); n = len(shifted)
    hiuy = {L: round(100 * cf.get(L, 0) / n, 2) for L in 'hiuy'}
    pf = Counter(plain); m = len(plain)
    # random baseline: shuffle of the true raw stream
    rnd = []
    for _ in range(20):
        l = list(raw); random.shuffle(l); rnd.append(score(''.join(l)))
    adj = sum(1 for a, b in zip(plain, plain[1:]) if a == b)
    r = {
        'R': R, 'C': C, 'k': k, 'n': n, 'pad': PAD[key], 'plain_letters': m,
        'doubled_letters_added': sum(plain.count(c) for c in 'hiuy'),
        'ic_ct': round(ic(ct), 4), 'ic_plain': round(ic(plain), 4),
        'chi_top3': [(round(c, 1), s) for c, s in chi_shift(ct)[:3]],
        'pct_hiuy_after_shift': hiuy,
        'pct_hiuy_in_plain': {L: round(100 * pf.get(L, 0) / m, 2) for L in 'hiuy'},
        'ct_letters_absent': ''.join(L for L in 'abcdefghijklmnopqrstuvwxyz' if L not in ct),
        'score_shift_rows': round(score(shifted), 1),
        'score_route_no_unzip': round(score(route_only(rows, k)), 1),
        'score_full_raw': round(score(raw), 1),
        'score_full_undoubled': round(score(cipher.undouble(raw)), 1),
        'score_random_mean': round(sum(rnd) / len(rnd), 1),
        'coverage_undoubled': round(coverage.coverage(plain)[0], 3),
        'adjacent_equal_in_plain': adj,
    }
    res[key] = r
    print(key, json.dumps(r))
json.dump(res, open(os.path.join(HERE, '..', 'results', 'analysis.json'), 'w'), indent=1)
