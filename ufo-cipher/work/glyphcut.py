#!/opt/homebrew/bin/python3.11
"""Split each word box into n glyph boxes (n from transcription) at low-ink columns (DP over cut positions)."""
import json, numpy as np
from PIL import Image
im=np.array(Image.open('../page.jpg').convert('L')).astype(float)
dark=np.clip((170-im)/170,0,None)
B=json.load(open('wordboxes.json'))
lines=[l.split() for l in open('transcription.txt').read().split('\n') if l.strip()]
# relative glyph widths (wide glyphs get more room); defaults 1.0
WID={'W':1.7,'<':1.5,'T':1.3,'m':1.3,'7':1.2,'K':1.3,'l':0.45,'/':0.8,')':1.1,'8':1.1,'G':1.0,'6':0.9,'n':1.0,'r':0.9,'h':0.8,'^':0.8,'9':0.9,'3':0.9,'P':1.0,'R':1.0,'E':1.0,'H':0.8,'t':1.0,'1':1.0,'S':1.0}
out=[]
for k,(ln,boxes) in enumerate(zip(lines,B)):
    lo=[]
    for w,(x0,y0,x1,y1) in zip(ln,boxes):
        n=len(w)
        if n==1: lo.append([[x0,y0,x1,y1]]); continue
        prof=dark[y0:y1+1,x0:x1+1].sum(0)
        W=x1-x0+1; rel=np.array([WID.get(c,1.0) for c in w]); exp=np.cumsum(rel)/rel.sum()*W
        # DP: choose cuts c_1<...<c_{n-1}; cost = ink at cut + lambda*(deviation from expected position)^2
        lam=0.6*prof.mean()/max(1,(W/n)**2)*4
        INF=1e18; best={}
        prev={0:(0.0,[])}
        for j in range(1,n):
            cur={}
            e=exp[j-1]
            for c in range(1,W-1):
                cost_c=prof[c]+lam*(c-e)**2
                b=None
                for p,(v,path) in prev.items():
                    if c-p<3: continue
                    if b is None or v<b[0]: b=(v,path)
                if b: cur[c]=(b[0]+cost_c,b[1]+[c])
            # prune to keep it fast
            prev=dict(sorted(cur.items(),key=lambda kv:kv[1][0])[:60])
        v,cuts=min(prev.values(),key=lambda t:t[0])
        cuts=[0]+cuts+[W-1]
        gl=[]
        for a,b in zip(cuts[:-1],cuts[1:]):
            sub=dark[y0:y1+1,x0+a:x0+b+1]; rows=np.where(sub.sum(1)>0.3)[0]
            ya,yb=(y0+rows[0],y0+rows[-1]) if len(rows) else (y0,y1)
            gl.append([int(x0+a),int(ya),int(x0+b),int(yb)])
        lo.append(gl)
    out.append(lo)
json.dump(out,open('glyphboxes.json','w')); print('ok')
