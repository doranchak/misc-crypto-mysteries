# Does the irregular row choice follow any simple per-letter rule (autokey-like / parity)?
import json, sys
recs=json.load(open(sys.argv[1]))['records']
n=len(recs)
row=[1 if r['r']==1 else 0 for r in recs]
step=[1 if r['step']>0 else 0 for r in recs]
P=[ord(r['p'])-97 for r in recs]; Cc=[ord(r['c'])-97 for r in recs]
feats={
 'p in A-M':[int(x<13) for x in P],
 'p index odd':[x%2 for x in P],
 'c in A-M':[int(x<13) for x in Cc],
 'c index odd':[x%2 for x in Cc],
 'p vowel':[int(chr(97+x) in 'aeiou') for x in P],
 'prev p in A-M':[0]+[int(x<13) for x in P[:-1]],
 'prev c in A-M':[0]+[int(x<13) for x in Cc[:-1]],
 'prev p odd':[0]+[x%2 for x in P[:-1]],
 'prev c odd':[0]+[x%2 for x in Cc[:-1]],
 'pos in word odd':[r['pos']%2 for r in recs],
 'overall pos odd':[i%2 for i in range(n)],
 'word index odd':[r['word']%2 for r in recs],
}
for tname,t in [('porta row',row),('step dir',step)]:
    print(tname)
    for f,v in feats.items():
        a=sum(1 for x,y in zip(t,v) if x==y)
        print(f'   {f:16s} agree {max(a,n-a)}/{n}')
