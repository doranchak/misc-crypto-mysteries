import math, os
QF='/Users/doranchak/projects/github/colossus/ngram_data/english/english_quadgrams.txt'
def load():
    d={};tot=0
    for line in open(QF):
        k,v=line.split(); v=int(v); d[k]=v; tot+=v
    lg={k:math.log10(v/tot) for k,v in d.items()}
    floor=math.log10(0.01/tot)
    return lg,floor
LG,FLOOR=load()
def score(s):
    return sum(LG.get(s[i:i+4],FLOOR) for i in range(len(s)-3))/(len(s)-3)
CT=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ct.txt')).read().replace(' ','').strip()
