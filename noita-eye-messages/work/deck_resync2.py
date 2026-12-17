"""Tension check for small-m decks: unrelated plaintexts from the same starting deck
should NOT coincide position-by-position (eyes: 14 per 1000 after index 50, chance 12).
Families:
  swaps(m):   shuffle_p = base B then m random letter-specific swaps
  topswap(m): shuffle_p = base B then swap(top, k_p) then m-1 random swaps  (the letter always
              decides which card comes to the top)
Measured: re-agreement in 18 positions after a 4-letter substitution (eyes 11), shifted
agreement after a 1-letter insertion (eyes ~0), coincidence of unrelated texts per 1000
at positions 30-110 (eyes 14), doubled outputs per 1000 (eyes 0)."""
import sys, os, re, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deck_resync import T, N, run
HERE = os.path.dirname(os.path.abspath(__file__))

def key(rng, fam, m):
    base = list(range(N)); rng.shuffle(base); sh = []
    ks = rng.sample(range(1, N), 26)
    for x in range(26):
        while True:
            p = base[:]
            if fam == 'topswap':
                p[0], p[ks[x]] = p[ks[x]], p[0]
                ks[x] = rng.randrange(1, N)          # redraw if this attempt is rejected
                extra = m - 1
            else: extra = m
            for _ in range(extra):
                i, j = rng.randrange(N), rng.randrange(N); p[i], p[j] = p[j], p[i]
            if p[0] != 0: break
        sh.append(p)
    return list(range(N)), sh

def measure(fam, m, trials=200, seed=5):
    rng = random.Random(seed); sub = ins = unrel = dbl = 0; tot_u = tot_d = 0
    for _ in range(trials):
        d0, sh = key(rng, fam, m)
        s = rng.randrange(len(T) - 300); a = T[s:s + 120]
        b = a[:]
        for k in range(20, 24): b[k] = rng.choice([y for y in range(26) if y != a[k]])
        ca, cb = run(d0, sh, a), run(d0, sh, b)
        sub += sum(ca[k] == cb[k] for k in range(24, 42))
        c = a[:20] + [rng.randrange(26)] + a[20:119]; cc = run(d0, sh, c)
        ins += sum(ca[k] == cc[k + 1] for k in range(21, 39))
        s2 = rng.randrange(len(T) - 300); u = run(d0, sh, T[s2:s2 + 120])
        unrel += sum(ca[k] == u[k] for k in range(30, 110)); tot_u += 80
        dbl += sum(ca[k] == ca[k - 1] for k in range(1, 120)); tot_d += 119
    return dict(sub=sub / trials, ins=ins / trials, unrelated_per_1000=1000 * unrel / tot_u, doubles_per_1000=1000 * dbl / tot_d)

if __name__ == '__main__':
    res = {}
    print('family    m | resync of 18 (eyes 11) | shifted after insertion | unrelated coincidence /1000 (eyes 14) | doubles /1000 (eyes 0)')
    for fam in ('swaps', 'topswap'):
        for m in (1, 2, 3, 4, 6):
            r = measure(fam, m); res['%s_%d' % (fam, m)] = r
            print('%-8s %2d | %5.1f | %4.1f | %6.1f | %5.1f' % (fam, m, r['sub'], r['ins'], r['unrelated_per_1000'], r['doubles_per_1000']))
    json.dump(res, open(os.path.join(HERE, 'deck_resync2.json'), 'w'), indent=1)
