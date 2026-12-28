"""Per-page features + repeated n-grams vs a shuffle null.
Usage: python3.11 -I work/page_features.py -> results/page_features.json
"""
import json, collections, random
random.seed(11)
S = json.load(open('results/segments.json'))
V = set('AEIOU')
def f(segs):
    t = ''.join(''.join(ch for ch in s if ch.isalpha()) for s in segs)
    n = len(t); c = collections.Counter(t)
    ioc = sum(v*(v-1) for v in c.values())/(n*(n-1))
    big = [(a, b) for s in segs for w in [''.join(ch for ch in s if ch.isalpha())] for a, b in zip(w, w[1:])]
    dbl = sum(a == b for a, b in big)
    vv = sum(a in V and b in V for a, b in big); vx = sum(a in V for a, b in big)
    cv = sum(a not in V and b in V for a, b in big); cx = sum(a not in V for a, b in big)
    return dict(n=n, ioc=round(ioc, 4), doubles=dbl, dbl_pct=round(100*dbl/len(big), 2), vowels_pct=round(100*sum(c[x] for x in V)/n, 1),
                pvv=round(vv/vx, 2), pvc=round(cv/cx, 2), jqxz_pct=round(100*sum(c[x] for x in 'JQXZ')/n, 1))
out = {'pages': {}}
for p in sorted(S):
    if len(S[p]['letters']) >= 50:
        out['pages'][p] = f(S[p]['cipher_segments']); print(p, out['pages'][p])
allsegs = [s for p in sorted(S) for s in S[p]['cipher_segments'] if any(ch.isalpha() for ch in s)]
out['all'] = f(allsegs); print('all', out['all'])
# repeated n-grams (within the letter stream of each page, counted over all pages)
def reps(texts, n):
    c = collections.Counter(t[i:i+n] for t in texts for i in range(len(t)-n+1))
    return {k: v for k, v in c.items() if v > 1}
texts = [S[p]['letters'] for p in sorted(S) if S[p]['letters']]
for n in (4, 5):
    obs = reps(texts, n)
    null = []
    for _ in range(200):
        sh = [''.join(random.sample(t, len(t))) for t in texts]
        null.append(len(reps(sh, n)))
    null.sort()
    out[f'repeated_{n}grams'] = {'observed': len(obs), 'examples': sorted(obs, key=lambda k: -obs[k])[:12],
                                  'shuffle_null_mean': sum(null)/len(null), 'null_95pct': null[190]}
    print(n, 'observed repeated n-grams', len(obs), 'null mean %.1f, 95%% %d' % (sum(null)/len(null), null[190]), sorted(obs)[:20])
json.dump(out, open('results/page_features.json', 'w'), indent=1)
