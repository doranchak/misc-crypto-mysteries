# Bigram-repeat counts at each period (Z340-style transposition signal) for both versions + Z340
import os, sys, collections, random
H = os.path.dirname(os.path.abspath(__file__))
rd = lambda p: ''.join(open(p).read().split())
cts = {'v1(2021-2026)': rd(os.path.join(H, '../results/old_ascii_from_page_2023.txt')),
       'v2(2026)': rd(os.path.join(H, '../results/current_ascii_from_page.txt')),
       'Z340': rd(os.path.join(H, 'data/z340.txt'))}
def reps(c, p, segs=None):
    # count repeated bigrams (c[i], c[i+p]) ; repeats = sum(n-1) over bigram counts
    cnt = collections.Counter((c[i], c[i + p]) for i in range(len(c) - p))
    return sum(v - 1 for v in cnt.values() if v > 1)
for name, c in cts.items():
    rr = [(p, reps(c, p)) for p in range(1, 60)]
    # null: shuffles
    nulls = []
    for t in range(200):
        l = list(c); random.shuffle(l); nulls.append(reps(''.join(l), 1))
    mu = sum(nulls) / len(nulls); sd = (sum((x - mu) ** 2 for x in nulls) / len(nulls)) ** .5
    top = sorted(rr, key=lambda x: -x[1])[:8]
    print(name, 'p1=', rr[0][1], 'null mean %.1f sd %.1f' % (mu, sd), 'top:', top)
    # within first 306 / first 153 only
    for lab, sub in (('rows1-9', c[:153]), ('rows10-18', c[153:306]), ('rows1-18', c[:306])):
        rr = [(p, reps(sub, p)) for p in range(1, 40)]
        print('   ', lab, sorted(rr, key=lambda x: -x[1])[:6])
