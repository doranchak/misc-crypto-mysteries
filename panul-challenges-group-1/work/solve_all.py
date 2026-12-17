"""Reproduce all four Group 1 decryptions from results/ct_*.txt, check that re-encryption gives the
ciphertext back, check the 2A/2B header = filler positions, and write results/plaintexts.txt + results/solutions.json.
Run from work/:  python3 -I solve_all.py"""
import json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import playfair as p5
import pf9 as p9
R='../results/'
out={}
lines=[]
for name,kw in [('1A','PROBLEM'),('1B','WHITEHALL')]:
    c=open(R+'ct_%s.txt'%name).read().strip()
    sq=p5.square(kw); p=p5.dec(sq,c)
    assert p5.enc(sq,p)==c
    fill=[i for i in range(1,len(p)-1) if p[i]=='X' and p[i-1]==p[i+1]]
    if len(p)%2==0 and p[-1]=='X': fill.append(len(p)-1)
    if name=='1B': fill.append(len(p)-1)   # final X = pad to even length
    out[name]=dict(keyword=kw,square=sq,raw=p,fillers=sorted(set(fill)))
    lines+=['Puzzle %s  Playfair 5x5 (I=J), keyword %s'%(name,kw),'square: '+sq,'raw:     '+p,'fillers (0-based X positions): %s'%sorted(set(fill)),'']
d=json.load(open(R+'ct_level2.json'))
for name,kw in [('2A','PANUL'),('2B','Wheatstone')]:
    h,c=d[name]; hdr=json.loads(h)
    sq=p9.square(kw); p=p9.dec(sq,c)
    assert p9.enc(sq,p)==c
    assert all(p[i]=='x' and p[i-1]==p[i+1] for i in hdr), name
    clean=''.join(ch for i,ch in enumerate(p) if i not in hdr)
    out[name]=dict(keyword=kw,square=sq,raw=p,header=hdr,plain=clean)
    lines+=['Puzzle %s  Playfair 9x9 over the 81 PANUL characters, keyword %s'%(name,kw),'square: '+sq,'header %s = positions of the filler x in the raw decryption'%hdr,'raw:   '+p,'clean: '+clean,'']
json.dump(out,open(R+'solutions.json','w'),indent=1)
open(R+'plaintexts.txt','w').write('\n'.join(lines))
print('ok: all four re-encrypt to the posted ciphertext; headers match filler positions')
