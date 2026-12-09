#!/opt/homebrew/bin/python3.11
"""Is the within-word scrambling random? Compare position statistics with uniform random shuffles (Monte Carlo)."""
import sys, random, json
sys.path.insert(0,'.')
from solution import KEY, PLAIN
lines=[l.split() for l in open('transcription.txt').read().split('\n') if l.strip()]
pairs=[(''.join(KEY[c] for c in w),p) for ln,pl in zip(lines,PLAIN) for w,p in zip(ln,pl) if len(p)>1]
def feats(prs):
    f=dict(identity=0,first=0,last=0,reversed=0,adjacent_pairs=0,total_pairs=0)
    for d,p in prs:
        f['identity']+=d==p; f['first']+=d[0]==p[0]; f['last']+=d[-1]==p[-1]; f['reversed']+=d==p[::-1]
        bg=set(p[i:i+2] for i in range(len(p)-1))
        f['adjacent_pairs']+=sum(d[i:i+2] in bg for i in range(len(d)-1)); f['total_pairs']+=len(d)-1
    return f
obs=feats(pairs)
random.seed(1); R=20000; acc={k:[] for k in obs}
for _ in range(R):
    sim=[]
    for d,p in pairs:
        l=list(p); random.shuffle(l); sim.append((''.join(l),p))
    for k,v in feats(sim).items(): acc[k].append(v)
res={}
for k in obs:
    a=acc[k]; m=sum(a)/R; ge=sum(x>=obs[k] for x in a)/R; le=sum(x<=obs[k] for x in a)/R
    res[k]=dict(observed=obs[k],random_mean=round(m,2),p_ge=ge,p_le=le)
    print(f"{k:15s} obs={obs[k]:3d} random mean={m:6.2f}  P(>=obs)={ge:.4f} P(<=obs)={le:.4f}")
json.dump(res,open('../results/scramble_stats.json','w'),indent=1)
