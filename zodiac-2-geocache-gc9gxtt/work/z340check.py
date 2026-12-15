# Verify the Z340 period-19 transposition and derive the Z340 key (symbol -> letter)
import collections, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
rd = lambda f: ''.join(open(os.path.join(D, f)).read().split())
ct, ut, upt = rd('z340.txt'), rd('z340-untransposed.txt'), rd('z340-untransposed-pt.txt')

def untranspose(c, period=19):
    out = []
    for seg in (c[:153], c[153:306]):
        n = len(seg)
        out += [seg[(period * i) % n] for i in range(n)]
    out += list(c[306:])
    return ''.join(out)

u = untranspose(ct)
diff = [i for i in range(340) if u[i] != ut[i]]
print('diffs vs reference untransposed:', len(diff), diff[:40])
key = collections.defaultdict(collections.Counter)
for s, p in zip(ut, upt):
    key[s][p] += 1
print(len(key), 'symbols')
for s in sorted(key):
    print(repr(s), dict(key[s]))
