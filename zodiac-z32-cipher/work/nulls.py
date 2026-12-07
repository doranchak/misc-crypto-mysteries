"""Shuffled-order nulls: run each hypothesis on the Z32 glyphs in random order (same
glyphs, same per-glyph constraints, order destroyed). If the real Z32 under a hypothesis
scores no better than its shuffles, that hypothesis has found nothing."""
import json, os, random, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hyp
from hyp import *

NSH = int(os.environ.get('NSH', '10'))
WHICH = ['H0', 'H3', 'H6', 'H7', 'H9', 'H10', 'H11', 'H13', 'H14', 'H15', 'H16', 'H18', 'H1', 'H2']


def one(args):
    hid, i = args
    h = {x['id']: x for x in hypotheses()}[hid]
    R = random.Random(1000 + i)
    g = list(Z32)
    R.shuffle(g)
    s = ''.join(g)
    if h['mode'] == 'pattern':
        from pattern import solve_words
        r = solve_words(latin_words(s))
    elif h['mode'] == 'nulls':
        r = solve(h, s, seed=i, override={'seq': [c for c in s if c in LATIN]})
    elif h['mode'] in ('latin', 'lookalike'):
        r = solve(h, s, seed=i)
    else:
        r = solve(h, s, seed=i)
    return hid, (r[0]['total'] if r else None), (r[0]['seg'] if r else '')


def main():
    jobs = [(h, i) for h in WHICH for i in range(NSH)]
    with Pool(16) as p:
        res = p.map(one, jobs)
    out = {}
    real = json.load(open(os.path.join(HERE, 'results', 'hyp.json')))
    for h in WHICH:
        vals = [r[1] for r in res if r[0] == h and r[1] is not None]
        z = real[h]['z32_top'][0]['total'] if real[h]['z32_top'] else None
        out[h] = {'null': vals, 'examples': [r[2] for r in res if r[0] == h][:4], 'z32': z,
                  'rank': sum(1 for v in vals if v >= z) if z is not None else None}
        print(h, 'z32', z, 'null', sorted(round(v, 1) for v in vals), 'n>=z32', out[h]['rank'], flush=True)
    json.dump(out, open(os.path.join(HERE, 'results', 'nulls.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
