import sys
sys.path.insert(0, sys.argv[1])
from morse import decode
t = open(sys.argv[2]).read()
B = ' '.join(l.strip() for l in t.split('\n') if l.startswith('    ') and l.strip())
M = B.replace(';', '.').replace(';', '-')
cur = M
for lvl in range(1, 6):
    cur = decode(cur)
    print(lvl, cur)
    if set(cur) - set('.-/ '): break
