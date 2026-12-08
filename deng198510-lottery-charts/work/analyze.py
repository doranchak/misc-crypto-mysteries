"""Verify the transcription against official draw histories, test the shown
50-draw windows for non-randomness, and backtest common "pattern" rules over the
full history of each lottery.

Run from the report folder:  /opt/homebrew/bin/python3.11 -I work/analyze.py
Reads work/transcription.json and work/data/*.csv, writes work/results.json.
"""
import csv
import json
import math
import random
from collections import Counter

from scipy import stats

T = json.load(open('work/transcription.json'))


def load_balls(path):
    rows = []
    for r in csv.DictReader(open(path, newline='')):
        rows.append({'period': r['period'], 'date': r['date'],
                     'main': [int(x) for x in r['main'].split()],
                     'extra': [int(x) for x in r['extra'].split()]})
    return rows


def load_p5(path):
    return [{'period': r['period'], 'date': r['date'], 'digits': [int(c) for c in r['winningNumber']]}
            for r in csv.DictReader(open(path, newline=''))]


H = {'pl5': load_p5('work/data/pl5_history.csv'),
     'ssq': load_balls('work/data/ssq_history.csv'),
     'dlt': load_balls('work/data/dlt_history.csv')}

R = {}

# ---------------------------------------------------------------- 1. verification
ver = {}
p5_rows = [r['digits'] for r in T['pl5']]
idx = {r['period']: i for i, r in enumerate(H['pl5'])}
i0 = idx['2021214']
p5_off = H['pl5'][i0:i0 + 50]
ver['pl5'] = {'start': i0, 'matches': sum(a == b['digits'] for a, b in zip(p5_rows, p5_off))}
for tag in ('ssq', 'dlt'):
    chart = [r['nums'] for r in T[tag]]
    hist = H[tag]
    best = max(range(len(hist) - 50), key=lambda o: sum(sorted(hist[o + i]['main']) == chart[i] for i in range(50)))
    ver[tag] = {'start': best, 'matches': sum(sorted(hist[best + i]['main']) == chart[i] for i in range(50))}
for tag, v in ver.items():
    s = v['start']
    v['first'] = {k: H[tag][s][k] for k in ('period', 'date')}
    v['last'] = {k: H[tag][s + 49][k] for k in ('period', 'date')}
    v['next'] = H[tag][s + 50]
    # chart-own consistency checks
R['verification'] = ver

sums_ok = sum(sum(d) == s for d, s in zip(p5_rows, T['pl5_sum_column_read']))
red_ok = sum(red == [d.count(x) > 1 for x in d] for d, red in
             ((r['digits'], r['red']) for r in T['pl5']))
red_digits_ok = sum(rr == (r['digits'].count(x) > 1) for r in T['pl5'] for x, rr in zip(r['digits'], r['red']))
counts = [[sum(1 for d in p5_rows if d[p] == k) for k in range(10)] for p in range(5)]
R['pl5_checks'] = {'sum_column_matches': sums_ok, 'red_rule_rows': red_ok, 'red_rule_digits': red_digits_ok,
                   'count_row_matches': sum(a == b for p in range(5) for a, b in zip(counts[p], T['pl5_count_row_read'][p])),
                   'counts': counts}

# the transcription with official data side by side, for the report tables
tab = {'pl5': [], 'ssq': [], 'dlt': []}
for i, r in enumerate(T['pl5']):
    o = H['pl5'][ver['pl5']['start'] + i]
    tab['pl5'].append({'row': r['row'], 'period': o['period'], 'date': o['date'], 'chart': r['digits'],
                       'red': r['red'], 'official': o['digits'], 'sum': T['pl5_sum_column_read'][i]})
for tag in ('ssq', 'dlt'):
    for i, r in enumerate(T[tag]):
        o = H[tag][ver[tag]['start'] + i]
        tab[tag].append({'row': i + 1, 'period': o['period'], 'date': o['date'], 'chart': r['nums'],
                         'official': o['main'], 'extra': o['extra']})
R['table'] = tab


# ---------------------------------------------------------------- 2. the shown windows
def chi_uniform(cnt, k):
    n = sum(cnt)
    e = n / k
    chi = sum((c - e) ** 2 / e for c in cnt)
    return chi, stats.chi2.sf(chi, k - 1)


def hyper_mean_var(N, K, n):
    m = n * K / N
    v = n * K / N * (N - K) / N * (N - n) / (N - 1)
    return m, v


win = {}
# 排列5
allp5 = Counter(d for r in p5_rows for d in r)
chi, p = chi_uniform([allp5[k] for k in range(10)], 10)
pos = []
for q in range(5):
    c, pp = chi_uniform(counts[q], 10)
    pos.append({'chi2': c, 'p': pp})
rep = sum(p5_rows[t][q] == p5_rows[t - 1][q] for t in range(1, 50) for q in range(5))
sums = [sum(r) for r in p5_rows]
mean_s = sum(sums) / 50
sd_s = math.sqrt(sum((s - mean_s) ** 2 for s in sums) / 49)
jumps = [abs(p5_rows[t][q] - p5_rows[t - 1][q]) for t in range(1, 50) for q in range(5)]
# lag-1 correlation of sums
ms = mean_s
lag1 = sum((sums[t] - ms) * (sums[t - 1] - ms) for t in range(1, 50)) / sum((s - ms) ** 2 for s in sums)
# runs test on sums above/below 22.5
signs = [s > 22.5 for s in sums]
n1, n2 = sum(signs), 50 - sum(signs)
runs = 1 + sum(signs[t] != signs[t - 1] for t in range(1, 50))
er = 1 + 2 * n1 * n2 / 50
vr = 2 * n1 * n2 * (2 * n1 * n2 - 50) / (50 ** 2 * 49)
win['pl5'] = {
    'digit_counts': [allp5[k] for k in range(10)], 'chi2_all': chi, 'p_all': p, 'positions': pos,
    'same_digit_repeats': rep, 'same_digit_repeats_expected': 49 * 5 * 0.1,
    'sum_mean': mean_s, 'sum_sd': sd_s, 'sum_mean_theory': 22.5, 'sum_sd_theory': math.sqrt(5 * 8.25),
    'mean_jump': sum(jumps) / len(jumps), 'mean_jump_theory': 3.3,
    'sum_lag1': lag1, 'runs': runs, 'runs_expected': er, 'runs_z': (runs - er) / math.sqrt(vr),
    'draws_with_repeated_digit': sum(any(x.count(v) > 1 for v in x) for x in [r for r in p5_rows]),
    'draws_with_repeated_digit_expected': 50 * (1 - 10 * 9 * 8 * 7 * 6 / 10 ** 5),
}
for tag, N, K in (('ssq', 33, 6), ('dlt', 35, 5)):
    rows = [r['nums'] for r in T[tag]]
    cnt = Counter(x for r in rows for x in r)
    c, p = chi_uniform([cnt[k] for k in range(1, N + 1)], N)
    ov = [len(set(rows[t]) & set(rows[t - 1])) for t in range(1, 50)]
    m, v = hyper_mean_var(N, K, K)
    nb = [len({x for x in rows[t]} & {y + d for y in rows[t - 1] for d in (-1, 1)}) for t in range(1, 50)]
    # expected neighbours: each of K numbers lands in the neighbour set (size ~2K minus overlaps); simulate
    rng = random.Random(1)
    sim = []
    for _ in range(20000):
        a = rng.sample(range(1, N + 1), K)
        b = rng.sample(range(1, N + 1), K)
        sim.append(len(set(b) & {y + d for y in a for d in (-1, 1)}))
    sums_t = [sum(r) for r in rows]
    win[tag] = {
        'counts': [cnt[k] for k in range(1, N + 1)], 'chi2': c, 'p': p,
        'never_drawn': [k for k in range(1, N + 1) if cnt[k] == 0],
        'repeat_from_previous': sum(ov), 'repeat_expected': 49 * m,
        'repeat_z': (sum(ov) - 49 * m) / math.sqrt(49 * v),
        'neighbours_of_previous': sum(nb), 'neighbours_expected': 49 * sum(sim) / len(sim),
        'sum_mean': sum(sums_t) / 50, 'sum_mean_theory': K * (N + 1) / 2,
        'odd_share': sum(x % 2 for r in rows for x in r) / (50 * K), 'odd_share_theory': ((N + 1) // 2) / N,
    }
R['windows'] = win


# ---------------------------------------------------------------- 3. pattern rules
WIN = 50


def p5_rules(hist, t):
    """Predictions for draw t from the WIN draws before it; one digit per position."""
    w = [h['digits'] for h in hist[t - WIN:t]]
    last, prev = w[-1], w[-2]
    out = {}
    out['repeat'] = last[:]
    out['hot'] = []
    out['cold'] = []
    for q in range(5):
        c = Counter(r[q] for r in w)
        out['hot'].append(max(range(10), key=lambda d: (c[d], -d)))
        gap = {d: next((k for k in range(1, WIN + 1) if w[-k][q] == d), WIN + 1) for d in range(10)}
        out['cold'].append(max(range(10), key=lambda d: (gap[d], -d)))
    out['neighbour'] = [(d + 1) % 10 for d in last]
    out['trend'] = [(2 * a - b) % 10 for a, b in zip(last, prev)]
    out['sum_tail'] = [sum(last) % 10] * 5
    return out


def ball_rules(hist, t, N, K, key='main', rng=None):
    w = [h[key] for h in hist[t - WIN:t]]
    c = Counter(x for r in w for x in r)
    gap = {d: next((k for k in range(1, WIN + 1) if d in w[-k]), WIN + 1) for d in range(1, N + 1)}
    last = sorted(w[-1])
    nbr = sorted({y + d for y in last for d in (-1, 1) if 1 <= y + d <= N} - set(last))
    return {
        'hot': sorted(sorted(range(1, N + 1), key=lambda d: (-c[d], min(gap[d], WIN), d))[:K]),
        'cold': sorted(sorted(range(1, N + 1), key=lambda d: (-gap[d], d))[:K]),
        'repeat': last,
        'neighbour': nbr[:K] if len(nbr) >= K else nbr + [x for x in range(1, N + 1) if x not in nbr and x not in last][:K - len(nbr)],
        'random': sorted(rng.sample(range(1, N + 1), K)),
    }


def backtest_p5(hist, since='0'):
    names = ['repeat', 'hot', 'cold', 'neighbour', 'trend', 'sum_tail']
    hits = {n: 0 for n in names}
    exact = {n: 0 for n in names}
    n = 0
    for t in range(WIN, len(hist)):
        if hist[t]['period'] < since:
            continue
        pr = p5_rules(hist, t)
        d = hist[t]['digits']
        n += 1
        for k in names:
            h = sum(a == b for a, b in zip(pr[k], d))
            hits[k] += h
            exact[k] += h == 5
    out = {}
    for k in names:
        rate = hits[k] / (5 * n)
        se = math.sqrt(0.1 * 0.9 / (5 * n))
        out[k] = {'hit_rate': rate, 'z': (rate - 0.1) / se, 'exact5': exact[k]}
    first = next(h['period'] for h in hist[WIN:] if h['period'] >= since)
    return {'draws': n, 'chance': 0.1, 'exact5_expected': n * 1e-5, 'rules': out,
            'first': first, 'last': hist[-1]['period']}


def backtest_balls(hist, N, K, key, seed, since='0', until='9'):
    rng = random.Random(seed)
    names = ['hot', 'cold', 'repeat', 'neighbour', 'random']
    tot = {k: 0 for k in names}
    dist = {k: Counter() for k in names}
    n = 0
    for t in range(WIN, len(hist)):
        if hist[t]['period'] < since or hist[t]['period'] >= until:
            continue
        pr = ball_rules(hist, t, N, K, key, rng)
        d = set(hist[t][key])
        n += 1
        for k in names:
            o = len(set(pr[k]) & d)
            tot[k] += o
            dist[k][o] += 1
    m, v = hyper_mean_var(N, K, K)
    out = {}
    for k in names:
        mean = tot[k] / n
        out[k] = {'mean_overlap': mean, 'z': (mean - m) / math.sqrt(v / n),
                  'dist': [dist[k][j] for j in range(K + 1)]}
    expected = [n * math.comb(K, j) * math.comb(N - K, K - j) / math.comb(N, K) for j in range(K + 1)]
    first = next(h['period'] for h in hist[WIN:] if h['period'] >= since)
    return {'draws': n, 'chance_mean': m, 'expected_dist': expected, 'rules': out,
            'first': first, 'last': hist[-1]['period']}


R['backtest'] = {
    'pl5': backtest_p5(H['pl5']),
    'ssq_red': backtest_balls(H['ssq'], 33, 6, 'main', 11),
    'ssq_blue': backtest_balls(H['ssq'], 16, 1, 'extra', 12),
    'dlt_front': backtest_balls(H['dlt'], 35, 5, 'main', 13),
    'dlt_back': backtest_balls(H['dlt'], 12, 2, 'extra', 14),
}
# the same rules scored only on draws from 2014 on (the era the 2021 charts belong to)
R['backtest_2014'] = {
    'pl5': backtest_p5(H['pl5'], '2014001'),
    'ssq_red': backtest_balls(H['ssq'], 33, 6, 'main', 11, '2014001'),
    'ssq_blue': backtest_balls(H['ssq'], 16, 1, 'extra', 12, '2014001'),
    'dlt_front': backtest_balls(H['dlt'], 35, 5, 'main', 13, '2014001'),
    'dlt_back': backtest_balls(H['dlt'], 12, 2, 'extra', 14, '2014001'),
}

R['dlt_front_2007_2013'] = backtest_balls(H['dlt'], 35, 5, 'main', 13, '0', '2014001')

# 大乐透 front zone, year by year: the 2007-2013 high-number excess
years = {}
for h in H['dlt']:
    years.setdefault(h['date'][:4], []).append(h['main'])
dy = []
for y in sorted(years):
    c = Counter(x for m in years[y] for x in m)
    chi, p = chi_uniform([c[k] for k in range(1, 36)], 35)
    n = len(years[y]) * 5
    dy.append({'year': y, 'draws': len(years[y]), 'chi2': chi, 'p': p,
               'share_29_35': sum(c[k] for k in range(29, 36)) / n, 'mean': sum(x for m in years[y] for x in m) / n})
R['dlt_years'] = dy
for lo, hi in (('2007', '2013'), ('2014', '2026')):
    c = Counter(x for h in H['dlt'] if lo <= h['date'][:4] <= hi for x in h['main'])
    chi, p = chi_uniform([c[k] for k in range(1, 36)], 35)
    R.setdefault('dlt_eras', []).append({'from': lo, 'to': hi, 'chi2': chi, 'p': p, 'counts': [c[k] for k in range(1, 36)]})
R['ssq_blue_eras'] = []
for lo, hi in (('2003', '2013'), ('2014', '2026')):
    c = Counter(x for h in H['ssq'] if lo <= h['date'][:4] <= hi for x in h['extra'])
    chi, p = chi_uniform([c[k] for k in range(1, 17)], 16)
    R['ssq_blue_eras'].append({'from': lo, 'to': hi, 'chi2': chi, 'p': p})
for tag, N, K in (('ssq', 33, 6),):
    c = Counter(x for h in H[tag] for x in h['main'])
    chi, p = chi_uniform([c[k] for k in range(1, N + 1)], N)
    R['ssq_all'] = {'chi2': chi, 'p': p}
c = Counter(d for h in H['pl5'] for d in h['digits'])
chi, p = chi_uniform([c[k] for k in range(10)], 10)
R['pl5_all'] = {'chi2': chi, 'p': p}

# ---------------------------------------------------------------- 4. the draws that came next
nxt = {}
t = ver['pl5']['start'] + 50
pr = p5_rules(H['pl5'], t)
nxt['pl5'] = {'draw': H['pl5'][t], 'predictions': {k: {'pred': v, 'hits': sum(a == b for a, b in zip(v, H['pl5'][t]['digits']))}
                                                     for k, v in pr.items()}}
for tag, N, K in (('ssq', 33, 6), ('dlt', 35, 5)):
    t = ver[tag]['start'] + 50
    pr = ball_rules(H[tag], t, N, K, 'main', random.Random(7))
    pr.pop('random')
    nxt[tag] = {'draw': H[tag][t], 'predictions': {k: {'pred': v, 'hits': len(set(v) & set(H[tag][t]['main']))}
                                                     for k, v in pr.items()}}
R['next'] = nxt

json.dump(R, open('work/results.json', 'w'), indent=1, default=float)

# console summary
for tag, v in ver.items():
    print(tag, 'matches', v['matches'], v['first'], v['last'], 'next', v['next']['period'], v['next']['date'])
print('pl5 checks', {k: v for k, v in R['pl5_checks'].items() if k != 'counts'})
for tag, w in win.items():
    print(tag, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in w.items() if k not in ('counts', 'digit_counts', 'positions')})
print('dlt front 2007-2013', R['dlt_front_2007_2013']['draws'], {k: round(v['mean_overlap'], 4) for k, v in R['dlt_front_2007_2013']['rules'].items()}, {k: round(v['z'], 2) for k, v in R['dlt_front_2007_2013']['rules'].items()})
print('dlt eras', [(e['from'], e['to'], round(e['chi2'], 1), e['p']) for e in R['dlt_eras']], 'ssq all', R['ssq_all'], 'pl5 all', R['pl5_all'])
for tag, b in list(R['backtest'].items()) + [(k + '@2014', v) for k, v in R['backtest_2014'].items()]:
    print(tag, b['draws'], {k: {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in r.items() if kk != 'dist'} for k, r in b['rules'].items()})
for tag, x in nxt.items():
    print(tag, x['draw'], {k: (v['pred'], v['hits']) for k, v in x['predictions'].items()})
