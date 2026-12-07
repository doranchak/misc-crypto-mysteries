"""'Known key with a few slips' test. Start from the Z340 (or Z408) key, free the glyphs
it does not cover, then greedily free one more glyph at a time (the one whose freedom
helps most). The curve 'score vs number of freed glyphs' for the real key is compared
with the same curve for random keys (the Z340 key's letters shuffled among glyphs):
if Z32 were the real key plus a few slips, the real-key curve should climb to English
much sooner than the random-key curves."""
import json, os, random, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zdata
from zdata import *

zdata.DICT = os.path.join(CACHE, 'dict2.txt')
zdata.W = 20.0
KMAX = 10


def best(allowed, seed):
    r = sa(Z32, (), allowed, iters=40000, restarts=6, t0=25, t1=0.3, topk=1, seed=seed)
    return r[0]


def curve(args):
    name, key = args
    free = set(g for g in Z32 if g not in key)
    glyphs = [g for g in dict.fromkeys(Z32) if g in key]
    al = {g: key[g] for g in glyphs if g not in free}
    cur = best(al, 1)
    out = [{'k': 0, 'freed': [], 'total': cur['total'], 'seg': cur['seg']}]
    chosen = []
    for k in range(1, KMAX + 1):
        bestc, bests = None, None
        for g in glyphs:
            if g in chosen:
                continue
            a2 = {x: y for x, y in al.items() if x != g and x not in chosen}
            c = best(a2, k)
            if bestc is None or c['total'] > bestc['total']:
                bestc, bests = c, g
        chosen.append(bests)
        out.append({'k': k, 'freed': list(chosen), 'total': bestc['total'], 'seg': bestc['seg']})
    return name, out


def main():
    R = random.Random(5)
    jobs = [('Z340', K340), ('Z408', K408)]
    for i in range(14):
        syms = sorted(K340); labs = [K340[s] for s in syms]; R.shuffle(labs)
        jobs.append((f'random{i}', dict(zip(syms, labs))))
    with Pool(16) as p:
        res = dict(p.map(curve, jobs))
    json.dump(res, open(os.path.join(HERE, 'results', 'errors.json'), 'w'), indent=1)
    for n, c in res.items():
        print(n, [round(x['total'], 1) for x in c])
        if not n.startswith('random'):
            for x in c:
                print('   ', x['k'], ''.join(x['freed']), x['seg'])


if __name__ == '__main__':
    main()
