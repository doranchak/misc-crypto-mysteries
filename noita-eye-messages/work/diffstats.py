import sys, collections, random
sys.path.insert(0, '.')
from noita import load, NAMES
M = load()
def ioc(xs):
    c = collections.Counter(xs); n = len(xs)
    return sum(v*(v-1) for v in c.values())/(n*(n-1))*83
# dedup: use E1 whole + others only after their shared prefix with an earlier message
def unique_tail(n):
    s = M[n]; start = 1
    for m in NAMES[:NAMES.index(n)]:
        t = M[m]; k = 1
        while k < min(len(s), len(t)) and s[k] == t[k]: k += 1
        start = max(start, k)
    return s, start
streams = {}
for name, f in [('C[t]', lambda a, b: b), ('C[t]-C[t-1]', lambda a, b: (b-a) % 83), ('C[t]+C[t-1]', lambda a, b: (b+a) % 83),
                ('C[t]-C[t-2]', None)]:
    xs = []
    for n in NAMES:
        s, st = unique_tail(n)
        for t in range(max(st, 2), len(s)):
            xs.append(f(s[t-1], s[t]) if f else (s[t]-s[t-2]) % 83)
    streams[name] = xs
    c = collections.Counter(xs)
    print('%-14s n=%4d  IoC*83=%.3f  most common %s' % (name, len(xs), ioc(xs), c.most_common(6)))
# null for IoC: random no-double sequences of same total length
random.seed(2); vals = []
N = len(streams['C[t]'])
for _ in range(2000):
    xs = [random.randrange(83) for _ in range(N)]
    vals.append(ioc(xs))
vals.sort(); print('null IoC*83 95%% range %.3f-%.3f' % (vals[50], vals[1950]))
