#!/usr/bin/env python3
"""Statistics on the decoded Weldon notes: is the letter stream machine-random
or hand-typed keyboard mashing?  Writes work/stats.json."""
import json, random, math, re, os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

def load():
    notes, cur = {}, None
    for ln in open(os.path.join(ROOT, 'transcription.txt')):
        ln = ln.strip()
        if not ln or ln.startswith('#'):
            continue
        m = re.match(r'\[(note\d)\]', ln)
        if m:
            cur = m.group(1); notes[cur] = []
            continue
        notes[cur].append(ln)
    return notes

NOTES = load()
TEXT = {k: ''.join(v) for k, v in NOTES.items()}

# QWERTY geometry (row, column with stagger)
ROWS = ['qwertyuiop', 'asdfghjkl', 'zxcvbnm']
STAG = [0.0, 0.25, 0.75]
POS = {c: (r, i + STAG[r]) for r, row in enumerate(ROWS) for i, c in enumerate(row)}
LEFT = set('qwertasdfgzxcvb')

def kdist(a, b):
    (r1, c1), (r2, c2) = POS[a.lower()], POS[b.lower()]
    return math.hypot(r1 - r2, c1 - c2)

def adjacent(a, b):
    a, b = a.lower(), b.lower()
    return a != b and kdist(a, b) <= 1.3

def stats(s):
    pairs = list(zip(s, s[1:]))
    n = len(pairs)
    return {
        'kb_adjacent': sum(adjacent(a, b) for a, b in pairs),
        'same_row': sum(POS[a.lower()][0] == POS[b.lower()][0] for a, b in pairs),
        'mean_kdist': sum(kdist(a, b) for a, b in pairs) / n,
        'case_changes': sum(a.isupper() != b.isupper() for a, b in pairs),
        'same_hand': sum((a.lower() in LEFT) == (b.lower() in LEFT) for a, b in pairs),
        'alpha_step': sum(abs(ord(a.lower()) - ord(b.lower())) == 1 for a, b in pairs),
        'kb_adj_not_alpha': sum(adjacent(a, b) and abs(ord(a.lower()) - ord(b.lower())) != 1 for a, b in pairs),
        'alpha_not_kb': sum(abs(ord(a.lower()) - ord(b.lower())) == 1 and not adjacent(a, b) for a, b in pairs),
        'same_case_alpha': sum(a.isupper() == b.isupper() and abs(ord(a.lower()) - ord(b.lower())) == 1 for a, b in pairs),
        'doubles': sum(a == b for a, b in pairs),
        'folded_doubles': sum(a.lower() == b.lower() for a, b in pairs),
        'first_repeat': next(i for i in range(len(s)) if s[i] in s[:i]) + 1,
    }

def perm_test(s, trials=20000, seed=1):
    """Shuffle the note's own letters (keeps letter and case counts)."""
    rnd = random.Random(seed)
    obs = stats(s)
    keys = [k for k in obs if k != 'first_repeat']
    ge = {k: 0 for k in keys}; le = {k: 0 for k in keys}; tot = {k: 0.0 for k in keys}
    L = list(s)
    for _ in range(trials):
        rnd.shuffle(L)
        st = stats(''.join(L))
        for k in keys:
            tot[k] += st[k]
            ge[k] += st[k] >= obs[k]
            le[k] += st[k] <= obs[k]
    out = {}
    for k in keys:
        out[k] = {'obs': obs[k], 'exp': tot[k] / trials,
                  'p_high': (ge[k] + 1) / (trials + 1), 'p_low': (le[k] + 1) / (trials + 1)}
    out['first_repeat'] = {'obs': obs['first_repeat']}
    return out

def p_first_unique(k, m=52):
    """P(first k draws all distinct) for iid uniform over m symbols."""
    p = 1.0
    for i in range(k):
        p *= (m - i) / m
    return p

def runs(s, pred):
    out, cur = [], 0
    for c in s:
        if pred(c):
            cur += 1
        elif cur:
            out.append(cur); cur = 0
    if cur:
        out.append(cur)
    return out

def chi2_uniform(counts, cats):
    n = sum(counts.get(c, 0) for c in cats); e = n / len(cats)
    return sum((counts.get(c, 0) - e) ** 2 / e for c in cats), len(cats) - 1

def chi2_sf(x, df):
    from scipy.stats import chi2
    return float(chi2.sf(x, df))

def ic(s):
    c = Counter(s); n = len(s)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))

def main():
    res = {'notes': {}, 'all': {}}
    letters52 = [chr(i) for i in range(65, 91)] + [chr(i) for i in range(97, 123)]
    alltxt = ''.join(TEXT.values())
    for k, s in TEXT.items():
        c = Counter(s)
        up = sum(ch.isupper() for ch in s)
        res['notes'][k] = {
            'length': len(s), 'lines': [len(x) for x in NOTES[k]],
            'distinct': len(c), 'missing': [x for x in letters52 if x not in c],
            'upper': up, 'lower': len(s) - up,
            'max_count': c.most_common(3),
            'upper_runs': runs(s, str.isupper), 'lower_runs': runs(s, str.islower),
            'perm': perm_test(s),
            'p_first17_unique_iid': p_first_unique(17),
            'ic52': ic(s), 'ic26': ic(s.lower()),
        }
        print(k, len(s), 'distinct', len(c), 'first repeat at', res['notes'][k]['perm']['first_repeat']['obs'])
    c = Counter(alltxt); cf = Counter(alltxt.lower())
    chi52, df52 = chi2_uniform(c, letters52)
    chi26, df26 = chi2_uniform(cf, [chr(i) for i in range(97, 123)])
    rowcount = Counter(POS[ch.lower()][0] for ch in alltxt)
    res['all'] = {
        'length': len(alltxt), 'counts52': dict(sorted(c.items())), 'counts26': dict(sorted(cf.items())),
        'chi2_52': [chi52, df52, chi2_sf(chi52, df52)], 'chi2_26': [chi26, df26, chi2_sf(chi26, df26)],
        'rows': {ROWS[r]: rowcount[r] for r in range(3)},
        'rows_expected': {ROWS[r]: len(alltxt) * len(ROWS[r]) / 26 for r in range(3)},
        'p_three_notes_first17_unique': p_first_unique(17) ** 3,
        'ic52': ic(alltxt), 'ic26': ic(alltxt.lower()),
        'perm': perm_test(alltxt, trials=20000),
    }
    # bigrams that recur (case-folded) across the whole corpus
    bg = Counter(a.lower() + b.lower() for s in TEXT.values() for a, b in zip(s, s[1:]))
    res['all']['top_bigrams'] = [(b, n, adjacent(b[0], b[1])) for b, n in bg.most_common(15)]
    # trigrams shared by two or more notes (exact case)
    tri = {}
    for k, s in TEXT.items():
        for i in range(len(s) - 2):
            tri.setdefault(s[i:i + 3], set()).add(k)
    res['all']['shared_trigrams'] = sorted([t, sorted(v)] for t, v in tri.items() if len(v) > 1)
    json.dump(res, open(os.path.join(HERE, 'stats.json'), 'w'), indent=1)
    A = res['all']
    print('total', A['length'], 'chi2_52 %.1f df %d p %.2g' % tuple(A['chi2_52']), 'chi2_26 %.1f df %d p %.2g' % tuple(A['chi2_26']))
    print('rows', A['rows'], 'expected', {k: round(v, 1) for k, v in A['rows_expected'].items()})
    print('IC52 %.4f (uniform %.4f)  IC26 %.4f (uniform %.4f, English ~0.066)' % (A['ic52'], 1 / 52, A['ic26'], 1 / 26))
    print('P(first 17 unique) per note %.4f, all three %.2e' % (p_first_unique(17), A['p_three_notes_first17_unique']))
    for name, R in [('ALL', A['perm'])] + [(k, v['perm']) for k, v in res['notes'].items()]:
        print('--', name)
        for key, v in R.items():
            if key == 'first_repeat':
                continue
            print('   %-15s obs %7.2f  exp %7.2f  p_high %.4f  p_low %.4f' % (key, v['obs'], v['exp'], v['p_high'], v['p_low']))
    for k, v in res['notes'].items():
        print(k, 'upper runs', v['upper_runs'])
        print(k, 'lower runs', v['lower_runs'])
        print(k, 'missing', ''.join(v['missing']))
    print('top bigrams', A['top_bigrams'])
    print('shared trigrams', A['shared_trigrams'])

if __name__ == '__main__':
    main()
