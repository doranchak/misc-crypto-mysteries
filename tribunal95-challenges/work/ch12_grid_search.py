"""Challenge 12: the 324 characters before "CLUE" in the spammimic output = 18 x 18.
Two route hypotheses, every orientation, scored by English quadgrams after Atbash:
  H1  plaintext written in rows, the output reads it along a spiral   (lay output on a spiral, read rows)
  H2  plaintext written along a spiral, the output reads it in rows   (lay output in rows, read a spiral)
Writes results/ch12_grid_search.json (best scores per hypothesis and the winning reading)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from common import qscore
from ch12_lib import atbash, spam_out, spiral

s = spam_out()
body = s[:s.index('CLUE')]
N = 18
assert len(body) == N * N

def simple_orders(n):
    rows = [(r, c) for r in range(n) for c in range(n)]
    return {
        'rows': rows,
        'rows_rtl': [(r, n - 1 - c) for r, c in rows],
        'rows_boustro': [(r, c if r % 2 == 0 else n - 1 - c) for r, c in rows],
        'rows_boustro_rtl': [(r, n - 1 - c if r % 2 == 0 else c) for r, c in rows],
        'cols': [(c, r) for r, c in rows],
        'cols_btt': [(n - 1 - c, r) for r, c in rows],
        'cols_boustro': [(c if r % 2 == 0 else n - 1 - c, r) for r, c in rows],
        'cols_boustro_btt': [(n - 1 - c if r % 2 == 0 else c, r) for r, c in rows],
    }

def spirals(n):
    for corner in range(4):
        for cw in (True, False):
            p = spiral(n, corner, cw)
            yield f'corner{corner}_{"cw" if cw else "ccw"}_in', p
            yield f'corner{corner}_{"cw" if cw else "ccw"}_out', p[::-1]

res = {'H1': [], 'H2': []}
for text_rev in (False, True):
    t = body[::-1] if text_rev else body
    for sp_name, sp in spirals(N):
        for o_name, order in simple_orders(N).items():
            # H1: output laid along the spiral, read in a simple order
            g = dict(zip(sp, t))
            out1 = ''.join(g[rc] for rc in order)
            res['H1'].append((qscore(atbash(out1)), f'{"reversed text, " if text_rev else ""}lay on {sp_name}, read {o_name}', out1))
            # H2: output laid in a simple order, read along the spiral
            g = dict(zip(order, t))
            out2 = ''.join(g[rc] for rc in sp)
            res['H2'].append((qscore(atbash(out2)), f'{"reversed text, " if text_rev else ""}lay in {o_name}, read {sp_name}', out2))
summary = {'baseline_atbash_score': qscore(atbash(body)), 'english_sample_score': qscore(
    'THEQUICKBROWNFOXJUMPSOVERTHELAZYDOGANDTHENRANAWAYINTOTHEFORESTWHEREITWASDARK')}
for h in res:
    res[h].sort(key=lambda x: -x[0])
    summary[h] = {'n_tested': len(res[h]), 'top': [(round(sc, 3), name) for sc, name, _ in res[h][:8]]}
best = res['H2'][0]
summary['winner'] = {'score': round(best[0], 3), 'route': best[1], 'raw': best[2], 'atbash': atbash(best[2])}
json.dump(summary, open(os.path.join(ROOT, 'results', 'ch12_grid_search.json'), 'w'), indent=1)
print('baseline', round(summary['baseline_atbash_score'], 3), 'english', round(summary['english_sample_score'], 3))
for h in ('H1', 'H2'):
    print(h, summary[h]['top'][:3])
print(summary['winner']['atbash'][:80], '...')
