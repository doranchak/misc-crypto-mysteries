"""Word-aware German character 4-gram LM (space + a-z + äöüß), fixed-lambda interpolation 0.4/0.3/0.2/0.1."""
import json, re, os, sys, numpy as np
ALPH=' abcdefghijklmnopqrstuvwxyzäöüß'
IDX={c:i for i,c in enumerate(ALPH)}
BOOKS=['pg6079.txt','pg5323.txt','pg2407.txt']   # Faust (pg2229) deliberately left out
def norm(s): return re.sub(r'[^a-zäöüß]+',' ',s.lower())
def corpus(D):
    txt=[]
    for line in open(os.path.join(D,'raw.jsonl'),encoding='utf-8'):
        line=line.strip()
        if not line: continue
        try: d=json.loads(line)
        except ValueError: continue
        for p in d['query']['pages'].values():
            # drop the de.wikipedia "Faust" article's quotations risk: keep it, it has no verse text of the passage
            txt.append(p.get('extract',''))
    for f in BOOKS:
        t=open(os.path.join(D,f),encoding='utf-8',errors='ignore').read()
        a=t.find('*** START'); b=t.find('*** END'); txt.append(t[a:b])
    return re.sub(' +',' ',norm(' '.join(txt)))
def build(D):
    out=os.path.join(D,'lm4_nofaust.npy')
    if os.path.exists(out): return np.load(out)
    s=corpus(D)
    assert 'vom eise befreit' not in s, 'plaintext found in corpus'
    print('corpus chars',len(s),file=sys.stderr)
    a=np.array([IDX[c] for c in s],dtype=np.int64); K=len(ALPH)
    c1=np.bincount(a,minlength=K).astype(float)+0.5
    c2=np.bincount(a[:-1]*K+a[1:],minlength=K**2).astype(float).reshape(K,K)
    c3=np.bincount((a[:-2]*K+a[1:-1])*K+a[2:],minlength=K**3).astype(float).reshape(K,K,K)
    c4=np.bincount(((a[:-3]*K+a[1:-2])*K+a[2:-1])*K+a[3:],minlength=K**4).astype(float).reshape(K,K,K,K)
    def cond(c):
        tot=c.sum(axis=-1,keepdims=True); return np.where(tot>0,c/np.maximum(tot,1),0)
    P=0.4*cond(c4)+0.3*cond(c3)[None]+0.2*cond(c2)[None,None]+0.1*(c1/c1.sum())[None,None,None]
    L=np.log(P).astype(np.float32); np.save(out,L); return L
