#!/usr/bin/env python3
"""Blind recovery of the lost upper/lower case in the potato's Base64 text.

usage: python3.11 -I case_restore.py <corpus dir with *.txt (Project Gutenberg)>

Every written character is expanded to the Base64 characters it could stand for
(case variants + look-alikes), each group of 4 is decoded to 3 bytes, and a beam
search with a character 5-gram model (natural text + the same text in capitals)
picks the best path.  No crib is used.  Nulls: shuffles of the same 40 characters.
"""
import sys, glob, math, itertools, base64, random, json, os
from collections import Counter
CT = "QUXMIFIPVVIGU1BVRCBBUKUGQKVMTO5HIFRPIFVT"
LOOK = {'I':'IilL1','O':'Oo0','1':'1lIi','5':'5Ss','S':'Ss5','0':'0oO','B':'Bb8','Z':'Zz2','G':'Gg6'}
def opts(c, look=True):
    s = LOOK.get(c, c+c.lower()) if look else (c+c.lower() if c.isalpha() else c)
    return ''.join(dict.fromkeys(s))
PRINT = set(range(32,127))
def groups(ct, look=True):
    out=[]
    for i in range(0,len(ct),4):
        d={}
        for q in itertools.product(*[opts(c,look) for c in ct[i:i+4]]):
            q=''.join(q); b=base64.b64decode(q)
            if all(x in PRINT for x in b):
                cost=sum(1 for a,c in zip(q,ct[i:i+4]) if a.upper()!=c)
                t=b.decode()
                if t not in d or cost<d[t][0]: d[t]=(cost,q)
        out.append(d)
    return out
N=5
def train(d):
    cs=[Counter() for _ in range(N+1)]
    for f in sorted(glob.glob(os.path.join(d,'*.txt'))):
        t=' '.join(open(f,encoding='utf-8',errors='ignore').read().split())
        t=''.join(c for c in t if 32<=ord(c)<127)
        for s in (t,t.upper()):
            for n in range(1,N+1):
                cs[n].update(s[i:i+n] for i in range(len(s)-n+1))
    return cs
def model(cs):
    tot=sum(cs[1].values()); memo={}
    def p(ctx,c):
        k=(ctx,c)
        if k in memo: return memo[k]
        if not ctx: r=(cs[1][c]+0.5)/(tot+48)
        else:
            a=cs[len(ctx)][ctx]; r=(cs[len(ctx)+1][ctx+c]+4*p(ctx[1:],c))/(a+4)
        memo[k]=r; return r
    return p
def solve(ct,p,look=True,beam=3000,lookcost=3.0):
    st=[(0.0,' ','')]
    for d in groups(ct,look):
        nx=[]
        for s,t,q in st:
            for g,(cost,qq) in d.items():
                sc=s-lookcost*cost; tt=t
                for c in g: sc+=math.log(p(tt[-(N-1):],c)); tt+=c
                nx.append((sc,tt,q+qq))
        if not nx: return []
        nx.sort(reverse=True); st=nx[:beam]
    return [(s,t[1:],q) for s,t,q in st]
if __name__=='__main__':
    p=model(train(sys.argv[1])); out={}
    for look in (False,True):
        g=groups(CT,look)
        up=[[t for t in d if all(c.isupper() or c==' ' for c in t)] for d in g]
        pr=math.prod(len(d) for d in g); u=math.prod(len(x) for x in up)
        r=solve(CT,p,look)
        print(('look-alikes' if look else 'case only'),'printable per group',[len(d) for d in g],'total %.3g'%pr,'| caps/space per group',[len(x) for x in up],'total',u)
        for s,t,q in r[:3]: print('  %.2f'%s, repr(t), q)
        out['look' if look else 'case']={'printable_per_group':[len(d) for d in g],'printable_total':pr,
          'caps_per_group':[len(x) for x in up],'caps_lists':up,'caps_total':u,'top':r[:10]}
    rng=random.Random(1); null=[]; dead=0
    for _ in range(300):
        x=list(CT); rng.shuffle(x); r=solve(''.join(x),p,True,beam=400)
        if r: null.append(r[0][0])
        else: dead+=1
    null.sort(reverse=True); m=sum(null)/len(null); sd=(sum((v-m)**2 for v in null)/len(null))**.5
    print('null (300 shuffles): best %.1f mean %.1f sd %.1f, no printable reading in %d'%(null[0],m,sd,dead))
    out['null']={'n':300,'best':null[0],'mean':m,'sd':sd,'dead':dead}
    json.dump(out,open(sys.argv[2],'w'),indent=1)
