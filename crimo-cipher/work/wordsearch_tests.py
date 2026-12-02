"""Direct tests of 'the word-search book is the key' on the transcribed grids (wordsearch/grids.json)."""
import json, sys, gzip, random, string, collections, math
import numpy as np
from pathlib import Path
A=string.ascii_uppercase
digits=json.load(open('corrected.json'))['digits']; C=np.array([int(c) for c in digits],dtype=np.int64)
G4=np.frombuffer(gzip.open(Path.home()/'projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams/4-grams_english_jarlve_reddit_v1912.gz').read(),dtype=np.uint8).astype(np.float32)
assert len(G4)==26**4
def q4(idx):  # mean 4-gram byte score of a letter-index array (hyphen cells = 26 are dropped)
    idx=idx[idx<26]
    if len(idx)<8: return 0.0
    h=((idx[:-3]*26+idx[1:-2])*26+idx[2:-1])*26+idx[3:]; return float(G4[h].mean())
corpus=open('/Users/doranchak/projects/github/misc-crypto-mysteries/tibia-469-language/work/en_corpus.txt').read().upper()
LET=np.array([ord(c)-65 for c in corpus if c.isalpha()][:200000])
ENG=np.mean([q4(LET[i:i+1500]) for i in range(0,150000,15000)])
def load_grids(path='../wordsearch/grids.json'):
    return [np.array([[26 if ch=='-' else ord(ch)-65 for ch in row] for row in g['rows']]) for g in json.load(open(path))]
def two_digit_values(c, off):
    v=c[off:len(c)-((len(c)-off)%2)].reshape(-1,2); return v[:,0]*10+v[:,1]
def in_range_stats(c):
    out={}
    for off in (0,1):
        v=two_digit_values(c,off)
        out[off]={'<=20':float((v<=20).mean()),'<=23':float((v<=23).mean()),'<=35':float((v<=35).mean()),'01-26':float(((v>=1)&(v<=26)).mean())}
    return out
def polybius_scan(c, grids, M=1500):
    """every 10x10 window of every grid as a Polybius square; pair offset 0/1; (row,col) or (col,row); digit order 0-9 or 1-9,0"""
    best=[]; scores=[]
    for off in (0,1):
        seg=c[off:off+2*M]; v=seg[:len(seg)//2*2].reshape(-1,2)
        for order in ('0-9','1-0'):
            vv=v if order=='0-9' else (v-1)%10
            for tr in (False,True):
                r,cc=(vv[:,0],vv[:,1]) if not tr else (vv[:,1],vv[:,0])
                for gi,g in enumerate(grids):
                    H,W=g.shape
                    for y in range(H-9):
                        for x in range(W-9):
                            s=q4(g[y+r,x+cc]); scores.append(s)
                            best.append((s,gi+1,y,x,off,order,tr))
    best.sort(reverse=True)
    return best[:5], float(np.mean(scores)), len(scores)
def keystreams(grids):
    rowmaj=np.concatenate([g.reshape(-1) for g in grids]); colmaj=np.concatenate([g.T.reshape(-1) for g in grids])
    return {'row-major':rowmaj[rowmaj<26],'column-major':colmaj[colmaj<26]}
def additive_scan(c, grids, M=1200):
    """key digit = letter number mod 10 (A=1 or A=0); plaintext = c-k, k-c or c+k (mod 10);
    statistic = share of 2-digit plaintext pairs in 01..26 (A1Z26) at the better pair phase; English A1Z26 = 1.0"""
    res=[]
    cc=c[:M]
    for kname,ks in keystreams(grids).items():
        for base in (1,0):
            kd=(ks+base)%10
            for op in ('c-k','k-c','c+k'):
                vals=[]
                for start in range(0,len(kd)-M):
                    k=kd[start:start+M]
                    p=(cc-k)%10 if op=='c-k' else ((k-cc)%10 if op=='k-c' else (cc+k)%10)
                    v0=p[:M//2*2].reshape(-1,2); v1=p[1:1+(M-1)//2*2].reshape(-1,2)
                    f=max(((v0[:,0]*10+v0[:,1]>=1)&(v0[:,0]*10+v0[:,1]<=26)).mean(),((v1[:,0]*10+v1[:,1]>=1)&(v1[:,0]*10+v1[:,1]<=26)).mean())
                    vals.append(f)
                vals=np.array(vals); i=int(vals.argmax())
                res.append({'key':kname,'A=':base,'op':op,'best_share':float(vals[i]),'at_letter':i,'mean':float(vals.mean()),'n_alignments':len(vals)})
    return res
if __name__=='__main__':
    path=sys.argv[1] if len(sys.argv)>1 else '../wordsearch/grids.json'
    grids=load_grids(path)
    print('grids',len(grids),[g.shape for g in grids][:5],'english 4-gram ref',round(ENG,1))
    out={'english_ref':ENG,'in_range':in_range_stats(C)}
    print('in-range shares of 2-digit values:',out['in_range'])
    rng=random.Random(9); sh=C.copy(); rng.shuffle(sh)
    def markov3(seed):
        r=random.Random(seed); cnt=collections.defaultdict(collections.Counter)
        for i in range(3,len(digits)): cnt[digits[i-3:i]][digits[i]]+=1
        o=list(digits[:3])
        while len(o)<4000:
            d=cnt[''.join(o[-3:])]; ks=list(d); o.append(r.choices(ks,weights=[d[x] for x in ks])[0])
        return np.array([int(x) for x in o])
    b,m,n=polybius_scan(C,grids); bs,ms,_=polybius_scan(sh,grids)
    mk=[polybius_scan(markov3(s),grids)[0][0][0] for s in (1,2,3)]
    out['polybius']={'n_decodes':n,'best':[[x.item() if hasattr(x,'item') else x for x in t] for t in b],'mean':m,'shuffled_best':float(bs[0][0]),'shuffled_mean':ms,'markov3_best':[float(x) for x in mk]}
    print('polybius decodes',n,'best',b[:3],'mean',round(m,1),'| shuffled best',round(bs[0][0],1),'| markov3 best',[round(x,1) for x in mk])
    # planted control: English enciphered with puzzle 1's top-left 10x10 as Polybius
    g=grids[0][:10,:10]; cells=collections.defaultdict(list)
    for y in range(10):
        for x in range(10): (cells[int(g[y,x])].append((y,x)) if g[y,x]<26 else None)
    pt=[l for l in LET[5000:9000] if cells[int(l)]][:1500]
    ctl=np.array([d for l in pt for d in rng.choice(cells[int(l)])])
    bc,mc,_=polybius_scan(ctl,grids[:1])
    out['polybius_control_best']=bc[0][0]; print('control (puzzle 1 window) best',bc[0][:4])
    a=additive_scan(C,grids); out['additive']=a
    for r in a: print('additive',r)
    # planted control for additive: A1Z26 English + key from the grids at letter 3000 (A=1, c=p+k)
    ks=keystreams(grids)['row-major']; p=np.array([int(d) for l in LET[20000:21000] for d in '%02d'%(l+1)])
    k=((ks+1)%10)[3000:3000+len(p)]; ctl2=(p+k)%10
    ac=additive_scan(ctl2,grids,M=1200)
    out['additive_control']=max(ac,key=lambda r:r['best_share']); print('additive control best',out['additive_control'])
    json.dump(out,open('wordsearch_tests.json','w'),indent=1,default=float)
