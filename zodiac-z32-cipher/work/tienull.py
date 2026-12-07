"""Second null for the loose merge hypotheses (H11, H13, H18): keep Z32's order, but tie
randomly chosen glyph sets of the same sizes instead of the look-alike families."""
import json, os, random, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hyp import *

N = 12
TYPES = list(dict.fromkeys(Z32))


def one(args):
    hid, i = args
    h = {x['id']: x for x in hypotheses()}[hid]
    R = random.Random(500 + i)
    sizes = [len([g for g in grp if g in Z32]) for grp in h['merge']]
    pool = TYPES[:]
    R.shuffle(pool)
    merge, k = [], 0
    for s in sizes:
        merge.append(pool[k:k + s]); k += s
    allowed = None
    if h['allowed']:   # same number of glyphs with a fixed letter, on random glyphs
        allowed = {g: l for g, l in zip(R.sample(TYPES, len(h['allowed'])), h['allowed'].values())}
    r = sa(Z32, merge, allowed, seed=i, **SA)
    return hid, r[0]['total'], r[0]['seg']


if __name__ == '__main__':
    jobs = [(h, i) for h in ('H11', 'H13', 'H18', 'H10') for i in range(N)]
    with Pool(16) as p:
        res = p.map(one, jobs)
    real = json.load(open(os.path.join(HERE, 'results', 'hyp.json')))
    out = {}
    for h in ('H11', 'H13', 'H18', 'H10'):
        v = [r[1] for r in res if r[0] == h]
        z = real[h]['z32_top'][0]['total']
        out[h] = {'null': v, 'z32': z, 'rank': sum(x >= z for x in v)}
        print(h, 'z32', round(z, 1), 'random ties', sorted(round(x, 1) for x in v), '>= z32:', out[h]['rank'])
    json.dump(out, open(os.path.join(HERE, 'results', 'tienull.json'), 'w'), indent=1)
