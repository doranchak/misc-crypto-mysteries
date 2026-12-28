import math,os
_Q=None
def load():
    global _Q
    if _Q is None:
        p=os.path.expanduser('~/projects/github/colossus/ngram_data/english/english_quadgrams.txt')
        d={};tot=0
        for l in open(p):
            k,v=l.split()[:2]; v=int(v); d[k.upper()]=v; tot+=v
        _Q=({k:math.log10(v/tot) for k,v in d.items()}, math.log10(0.01/tot))
    return _Q
def qscore(t):
    q,floor=load(); t=''.join(c for c in t.upper() if c.isalpha())
    if len(t)<4: return -99
    return sum(q.get(t[i:i+4],floor) for i in range(len(t)-3))/(len(t)-3)
