"""Compare solver keys with the reading. Usage: python -I eval_solver.py codes.json solver.out [lm4.bin data.txt]
Prints: per-restart score, % of letters matching the reading; and the score of the reading's own key."""
import json, sys
import numpy as np
c = json.load(open(sys.argv[1])); codes = c['codes']; truth = c['truth']
tk = ''.join(truth[x] for x in codes)
def score(key, data, lm):
    n, K = map(int, open(data).readline().split()); s = list(map(int, open(data).read().split()[2:]))
    b = [26]
    for v in s:
        if v < 0:
            if b[-1] != 26: b.append(26)
        else: b.append(ord(key[v]) - 65)
    if b[-1] != 26: b.append(26)
    return float(sum(lm[((b[i]*27+b[i+1])*27+b[i+2])*27+b[i+3]] for i in range(len(b)-3)))
words = c['words']
cnt = {}
for w in words:
    for x in w: cnt[x] = cnt.get(x, 0) + 1
tot = sum(cnt.values())
for line in open(sys.argv[2]):
    p = line.split()
    if p[0] == 'R':
        key = p[3]
        acc = sum(cnt[x] for i, x in enumerate(codes) if key[i] == tk[i]) / tot
        print('restart %s score %s letters-correct %.0f%%' % (p[1], p[2], 100 * acc))
    if p[0] == 'BEST':
        key = p[2]
        acc = sum(cnt[x] for i, x in enumerate(codes) if key[i] == tk[i]) / tot
        print('BEST score %s letters-correct %.0f%%' % (p[1], 100 * acc))
        print('wrong symbols:', ', '.join('%s=%s(reading %s)' % (x, key[i], tk[i]) for i, x in enumerate(codes) if key[i] != tk[i]))
if len(sys.argv) > 4:
    lm = np.fromfile(sys.argv[3], dtype=np.float32)
    print('reading key', tk, 'score %.2f' % score(tk, sys.argv[4], lm))
