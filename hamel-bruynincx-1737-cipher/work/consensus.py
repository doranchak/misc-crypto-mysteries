"""Read an azsolve .out, show consensus per cipher number across the top-K restarts, write best key, render."""
import sys, os
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tx import parse
from show import render


def read_out(path):
    res = []
    cur = None
    for line in open(path):
        if line.startswith('RANK'):
            p = line.split()
            cur = {'score': float(p[3])}
        elif line.startswith('KEY'):
            k = {}
            for it in line.split()[1:]:
                n, v = it.split('=')
                if int(n) < 1000:
                    k[int(n)] = v
            cur['key'] = k
            res.append(cur)
    return res


if __name__ == '__main__':
    res = read_out(sys.argv[1])
    K = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    top = res[:K]
    votes = defaultdict(Counter)
    for r in top:
        for n, v in r['key'].items():
            votes[n][v] += 1
    cons = {}
    weak = []
    for n in sorted(votes):
        v, c = votes[n].most_common(1)[0]
        cons[n] = v if c >= 0.6 * len(top) else v.upper() if c >= 0.4 * len(top) else '?'
        if c < len(top):
            weak.append(f'{n}:' + ','.join(f'{a}{b}' for a, b in votes[n].most_common(3)))
    L = parse()
    print('BEST score', top[0]['score'])
    print(render(L, top[0]['key']))
    print('\nCONSENSUS (upper = 40-60% agreement, ? = <40%) over top', len(top))
    print(render(L, cons))
    print('\nunstable:', ' '.join(weak))
