import sys, math, array, random
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/four-part-kryptos-inspired-challenge')
src=open('p4solve2.py').read().split("def viterbi(phase):")[0]
exec(src)
toks=open('p4_tokens_hc.txt').read().split()
N=len(toks); print(N)
def dec(tokens): return [u2n((tokval(t)-ALPHA.index(KEY[(N-1-i)%6]))%40) for i,t in enumerate(tokens)]
def total(tokens): return score(untrans(dec(tokens)))
def resplits(a,b):
    s=a+b; res=[]
    for k in (1,2):
        x,y=s[:k],s[k:]
        if 1<=len(y)<=2 and valid(x) and valid(y) and (x,y)!=(a,b): res.append((x,y))
    return res
cur=total(toks); print('start',int(cur))
random.seed(11)
for rnd in range(40):
    improved=False; idxs=list(range(N-1)); random.shuffle(idxs)
    for i in idxs:
        for x,y in resplits(toks[i],toks[i+1]):
            old=(toks[i],toks[i+1]); toks[i],toks[i+1]=x,y
            s=total(toks)
            if s>cur: cur=s; improved=True; break
            toks[i],toks[i+1]=old
    print('round',rnd,int(cur),flush=True)
    if not improved: break
print(''.join(ALPHA[x] for x in untrans(dec(toks))))
open('p4_tokens_hc3.txt','w').write(' '.join(toks))
