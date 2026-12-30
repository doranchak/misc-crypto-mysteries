import sys; sys.path.insert(0,'.')
from data import *
from align3 import align3, show
cost,ops=align3(P1_NUM,P1_BIN)
def tok2p(t): return 4*int(t) if len(t)==1 else 4*int(t[0])+int(t[1])
def p2n(p):
    if p==39: return 39
    return (28*(4-p))%39
toks=[]
for pi,pj,k in ops:
    if k=='s1': toks.append(P1_NUM[pi])
    elif k=='s2': toks.append(P1_NUM[pi:pi+2])
    else: toks.append('|'+k)
def dec(t):
    if t.startswith('|'): return '#'
    return ALPHA[p2n(tok2p(t))]
fwd=''.join(dec(t) for t in toks)
print(fwd[::-1])
print(cost)
