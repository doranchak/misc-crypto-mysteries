#!/opt/homebrew/bin/python3.11
"""Kasiski-style repeats and the 'is every symbol confined to one key position?' test, with and without
restarting the key at each double bar (sentence end). Uses the final transcription (tr.py)."""
import sys, json; sys.path.insert(0,'.')
from collections import defaultdict
from tr import toks, glyphs
absi=[];rel=[];r=0
for t in toks:
    if t=='||': r=0; continue
    if t=='|': continue
    rel.append(r); r+=1
res={}
for mode,pos in (('continuous',list(range(len(glyphs)))),('restart_each_sentence',rel)):
    P=defaultdict(list)
    for i,g in enumerate(glyphs): P[g].append(pos[i])
    row=[]
    for p in range(1,13):
        bad=sorted(g for g,l in P.items() if len(set(x%p for x in l))>1)
        row.append((p,len(bad),bad))
    res[mode]=row
# repeats
rep=[]
for n in (2,3):
    d=defaultdict(list)
    for i in range(len(glyphs)-n+1): d[tuple(glyphs[i:i+n])].append(i)
    for k,v in d.items():
        if len(v)>1: rep.append(dict(ngram=k,abs=v,rel=[rel[i] for i in v],abs_gaps=[v[j+1]-v[j] for j in range(len(v)-1)]))
res['repeats']=rep
json.dump(res,open('../results/period_test.json','w'),indent=1)
for mode in ('continuous','restart_each_sentence'):
    print(mode, ' '.join(f"P{p}:{b}" for p,b,_ in res[mode]))
print('P=4 restart inconsistent symbols:', res['restart_each_sentence'][3][2])
for r_ in rep: print(r_['ngram'], 'abs', r_['abs'], 'rel', r_['rel'])
