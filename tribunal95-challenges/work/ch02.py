import sys
sys.path.insert(0, sys.argv[1])
from morse import decode
t = open(sys.argv[2]).read()
blocks = [l.strip() for l in t.split('\n') if l.startswith('    ') and l.strip()]
print(len(blocks), [len(b) for b in blocks])
A = blocks[0]; M = ' '.join(blocks[1:])
print('A', len(A), sorted(set(A)))
cur = M
for lvl in range(1, 8):
    nxt = decode(cur)
    print('level', lvl, len(nxt), ''.join(sorted(set(nxt))))
    cur = nxt
    if set(cur) - set('.-/ '): break
print(cur)
