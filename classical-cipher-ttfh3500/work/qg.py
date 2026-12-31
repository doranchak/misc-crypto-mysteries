import math,numpy as np
A='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def load():
    q=np.full(26**4,0.0)
    tot=0;d={}
    for line in open('/Users/doranchak/projects/github/colossus/ngram_data/english/english_quadgrams.txt'):
        k,v=line.split(); d[k]=int(v); tot+=int(v)
    floor=math.log10(0.01/tot)
    q[:]=floor
    for k,v in d.items():
        i=((A.index(k[0])*26+A.index(k[1]))*26+A.index(k[2]))*26+A.index(k[3])
        q[i]=math.log10(v/tot)
    return q
Q=load()
def score(arr):
    a=np.asarray(arr)
    idx=((a[:-3]*26+a[1:-2])*26+a[2:-1])*26+a[3:]
    return Q[idx].sum()
