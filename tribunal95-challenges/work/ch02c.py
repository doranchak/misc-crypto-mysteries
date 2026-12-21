import sys
sys.path.insert(0, sys.argv[1])
from morse import MORSE
t = open(sys.argv[2]).read()
blocks = [l.strip() for l in t.split('\n') if l.startswith('    ') and l.strip()]
M = ' '.join(blocks[1:])
def dec_keep(s):
    # decode Morse tokens, keep tokens that aren't pure ./- as-is
    words = s.split(' / ')
    res = []
    for w in words:
        out = ''
        for tok in w.split():
            if set(tok) <= set('.-'):
                out += MORSE.get(tok, '#')
            else:
                out += tok
        res.append(out)
    return ' '.join(res)
cur = M
for lvl in range(6):
    cur = dec_keep(cur)
    print('LEVEL', lvl+1, len(cur)); print(cur[:600])
