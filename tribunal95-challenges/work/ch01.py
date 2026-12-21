import sys, re
sys.path.insert(0, sys.argv[1])
from morse import decode, MORSE
t = open(sys.argv[2]).read()
block = [l for l in t.split('\n') if l.startswith('    ')]
ct = ' '.join(l.strip() for l in block)
print(len(ct))
l1 = decode(ct)
print('L1 len', len(l1), set(l1)); print(l1[:300])
# l1 is morse again, with spaces between words? 
l1b = ''.join(decode(ct).split(' '))
print(l1b[:300])
cur = ct
for lvl in range(1, 8):
    nxt = decode(cur)
    print('level', lvl, 'len', len(nxt), 'chars', sorted(set(nxt))[:20])
    cur = nxt
    if set(cur) - set('.-/ '):
        break
open(sys.argv[3], 'w').write(cur)
print(cur[:500])
