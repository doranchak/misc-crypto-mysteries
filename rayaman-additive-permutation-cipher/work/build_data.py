"""Build data.json for the report: ciphertext, key (additive) sequence, draw log, checks."""
import sys, json, datetime, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from randomgen import RandomGen, newND_sequence

HEX = ('937C997484388EB95AAA78927EB26482B18C9A2AA3A3843B87A08D6EAF9B6B4B54737BA0448CBF7060776C'
       '468D7C839F4FB484A38B7E6C5B529063A9AE2584BE736656C4AAA26E49928B58749D656F35')
c = list(bytes.fromhex(HEX)); n = len(c)

def draw_log(n, s):
    rg = RandomGen(s); seen = set(); log = []
    while len(seen) < n:
        gen = ['MT', 'LCG', 'MWC'][rg.pos]
        t = rg.randomInt(1, n)
        dup = t in seen; seen.add(t)
        log.append([gen, t, int(dup)])
    return log

k = newND_sequence(1, n, 1)
p = [a - b for a, b in zip(c, k)]
pt = bytes(p).decode('ascii')

# Hint 3 check and seed scan
h3c = list(bytes.fromhex('496E74782335')); h3p = [ord(ch) for ch in 'Hint 3']
need = [a - b for a, b in zip(h3c, h3p)]
seeds6 = [s for s in range(0, 1001) if newND_sequence(1, 6, s) == need]
seeds80 = []
for s in range(0, 1001):
    kk = newND_sequence(1, n, s)
    if all(32 <= a - b < 127 for a, b in zip(c, kk)): seeds80.append(s)

log = draw_log(n, 1)
data = dict(hex=HEX, c=c, k=k, p=p, pt=pt, n=n, log=log,
            draws=len(log), rejected=sum(x[2] for x in log),
            hint3_need=need, hint3_seeds_0_1000=seeds6, printable_seeds_0_1000=seeds80,
            posted=datetime.datetime.utcfromtimestamp(1443646254).strftime('%Y-%m-%d %H:%M UTC'),
            sum_c=sum(c), sum_p=sum(p))
json.dump(data, open(sys.argv[1], 'w'))
print(pt); print('draws', len(log), 'rejected', data['rejected'], 'h3 seeds', seeds6, 'printable seeds', seeds80, data['posted'])
