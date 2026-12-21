import sys
sys.path.insert(0, sys.argv[1])
from morse import decode, MORSE
t = open(sys.argv[2]).read()
blocks = [l.strip() for l in t.split('\n') if l.startswith('    ') and l.strip()]
M = ' '.join(blocks[1:])
words = [w.strip() for w in M.split('/')]
print(len(words))
deep = {'.-.-.-','-....-','-..-.'}
out=[]
for w in words[:80]:
    toks = w.split()
    tag = ''.join('D' if x in deep else 'S' for x in toks)
    out.append((w if len(w)<20 else w[:20]+'..', ''.join(MORSE.get(x,'#') for x in toks), tag))
for o in out: print(o)
