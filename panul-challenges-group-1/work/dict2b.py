import json,sys
sys.path.insert(0,'.')
from pf9 import *
d=json.load(open('../results/ct_level2.json'))
h,c=d['2B']
hdr=json.loads(h)
words=[l.split()[0] for l in open('count_1w_top50k.txt')]
common=set("etaoinshr dlu")
best=[]
for w in words:
    for kw in {w,w.upper(),w.capitalize()}:
        sq=square(kw)
        p=dec(sq,c[:200])
        sc=sum(ch in common for ch in p)/len(p)
        best.append((sc,kw))
best.sort(reverse=True)
for sc,kw in best[:15]: print(round(sc,3),kw)
