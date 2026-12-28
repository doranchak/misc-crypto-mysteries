import math
QF='/Users/doranchak/projects/github/colossus/ngram_data/english/english_quadgrams.txt'
_q={}
tot=0
for line in open(QF):
    k,v=line.split(); _q[k]=int(v); tot+=int(v)
for k in _q: _q[k]=math.log10(_q[k]/tot)
FLOOR=math.log10(0.01/tot)
def score(s):
    return sum(_q.get(s[i:i+4],FLOOR) for i in range(len(s)-3))
def pc(s): return score(s)/max(1,len(s)-3)
