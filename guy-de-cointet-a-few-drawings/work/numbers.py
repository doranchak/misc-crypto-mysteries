"""Statistics of the number pages (01, 04, 05, 09, 11, 13, 15, 16, 20).
Usage: python3.11 -I work/numbers.py -> results/numbers.json
"""
import json, collections, random, itertools
random.seed(3)
S = json.load(open('results/segments.json'))
res = {}
alld = ''
for p in sorted(S):
    nums = S[p]['numbers']
    if not nums: continue
    d = ''.join(nums); alld += d
    lens = collections.Counter(len(n) for n in nums)
    adj = sum(a == b for n in nums for a, b in zip(n, n[1:])); pairs = sum(len(n)-1 for n in nums)
    # aligned digit pairs within the stream
    dp = [d[i:i+2] for i in range(0, len(d)-1, 2)]
    c = collections.Counter(dp); m = len(dp)
    ioc2 = sum(v*(v-1) for v in c.values())/(m*(m-1))
    vals = [int(n) for n in nums]
    res[p] = {'groups': len(nums), 'digits': len(d), 'group_lengths': dict(sorted(lens.items())),
              'adjacent_equal_digits': adj, 'adjacent_pairs': pairs, 'adj_rate': round(adj/pairs, 3) if pairs else None,
              'pair_ioc': round(ioc2, 4), 'min': min(vals), 'max': max(vals),
              'distinct_groups': len(set(nums))}
    print(p, res[p])
# two-digit pages: duplicate count vs uniform 10..99 expectation
for p in ['09', '13', '20']:
    nums = [n for n in S[p]['numbers'] if len(n) == 2]
    k = len(nums); dup = k - len(set(nums))
    sims = []
    for _ in range(4000):
        x = [random.randint(10, 99) for _ in range(k)]; sims.append(k - len(set(x)))
    sims.sort()
    res[p]['two_digit'] = {'n': k, 'repeats': dup, 'uniform_10_99_mean': round(sum(sims)/len(sims), 1),
                           'uniform_5_95pct': (sims[200], sims[3800])}
    print(p, 'two-digit numbers', k, 'repeats', dup, 'uniform expectation', res[p]['two_digit']['uniform_10_99_mean'], res[p]['two_digit']['uniform_5_95pct'])
allpairs = sum(r['adjacent_pairs'] for r in res.values()); alladj = sum(r['adjacent_equal_digits'] for r in res.values())
res['total'] = {'digits': len(alld), 'adjacent_equal': alladj, 'adjacent_pairs': allpairs, 'rate': round(alladj/allpairs, 4)}
print('all: adjacent equal digits %d of %d pairs = %.3f (random 0.100)' % (alladj, allpairs, alladj/allpairs))
# page 16 column structure
rows = [l.split() for l in open('results/transcript_op.json') and json.load(open('results/transcript_op.json'))['16'].split('\n')]
json.dump(res, open('results/numbers.json', 'w'), indent=1)
