"""Run many mono-substitution restarts on the dark sum stream (and controls) in parallel."""
import sys; sys.path.insert(0, 'work')
from multiprocessing import Pool
def job(seed):
    from k25lib import K4D, AZ
    from ngram import solve_mono
    x = [AZ.index(c) for c in K4D]
    d = [(x[i] + x[i-1]) % 26 for i in range(1, len(x))]
    sc, key = solve_mono(d, restarts=4, iters=8000, seed=seed)
    return sc, key
if __name__ == '__main__':
    with Pool(8) as p:
        res = p.map(job, range(16))
    res.sort(key=lambda t: -t[0])
    from k25lib import K4D, AZ
    x = [AZ.index(c) for c in K4D]
    d = [(x[i] + x[i-1]) % 26 for i in range(1, len(x))]
    with open('results/k4_dark_sum_mono_multi.txt', 'w') as f:
        for sc, key in res:
            f.write('%.3f %s %s\n' % (sc, ''.join(AZ[k] for k in key), ''.join(AZ[key[v]] for v in d)))
    print([round(r[0], 3) for r in res])
