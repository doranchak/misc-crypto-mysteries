from collections import Counter
import re, math, sys
def load(path='work/transcript_draft.txt'):
    out=[]
    for l in open(path):
        if not l.startswith('p'): continue
        k,v=l.split(':',1)
        out.append((k.strip(),[x for x in v.split() if x!='(indent)']))
    return out
DROP={'FL','3,2','.',',','-','?','|','/'}
COARSE={'2~':'2','a~':'a','n~':'n','w)':'w','W)':'W','~C':'C','-C':'C','W~':'W','N~':'N','h~':'h',"h'":'h',"C'":'C',"ud'":'ud',"w'":'w','b.':'b','m/':'m','-N':'N','d-':'d','r-':'r','-|':'T','<-':'<','M(h)':'M','Om':'O','(I)':'I','$':'S','5':'S','LOOP':'O','o':'O','e':'O','q':'Q','g':'Q','G':'Q','Y':'v','^':'v','r':'v','u':'w','c':'C','J':')','B':'D','b':')','7':'T','V':'v','U':'W','F':'E','X':'E','Z':'E','3':'E','&':'8','R':'R','y':'h','t':'T','L':'L','i':'i','M':'m'}
SPLIT={'wd':['w','d'],'ad':['a','d'],'a2':['a','2'],'2w':['2','w'],'w2':['w','2'],'md':['m','d'],'v/':['v'],'w/':['w'],'au':['a','w'],'ay':['a','h'],'my':['m','h'],'un':['w','n'],'ed':['O','d'],'cm':['C','m'],'cn':['C','n'],'2m':['2','m'],'2a':['2','a'],'an':['a','n'],'Qn':['Q','n'],'n2':['n','2'],'2d':['2','d'],'vS':['v','S'],'wo':['w','O'],'und':['w','n','d'],'2wdn':['2','w','d','n'],'|ms':['m','S'],'w^':['w','v'],'^i':['v','i'],'^w~':['v','w'],'ud':['w','d'],'LJ':['L',')']}
def tokens(mode='coarse',keep_punct=False):
    res=[]
    for k,t in load():
        row=[]
        for x in t:
            if x in DROP and not keep_punct: continue
            if mode=='raw': row.append(x); continue
            parts=SPLIT.get(x,[x]) if mode=='split' else [x]
            for p in parts:
                row.append(COARSE.get(p,p))
        res.append((k,row))
    return res
if __name__=='__main__':
    for mode in ['raw','coarse','split']:
        rows=tokens(mode); seq=[x for k,r in rows for x in r]
        c=Counter(seq); N=len(seq)
        ic=sum(v*(v-1) for v in c.values())/(N*(N-1))
        H=-sum(v/N*math.log2(v/N) for v in c.values())
        print(f'{mode}: N={N} types={len(c)} IC={ic:.4f} H={H:.2f} bits  hapax={sum(1 for v in c.values() if v==1)}')
        print('  ',' '.join(f'{a}:{b}' for a,b in c.most_common(45)))
