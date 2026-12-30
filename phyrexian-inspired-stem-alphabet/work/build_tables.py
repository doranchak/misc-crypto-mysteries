# Build 26^5 byte tables (orthographic and coarse-phonetic English) from Gutenberg texts + CMUdict.
import re, glob, sys, numpy as np
pg=sys.argv[1]; cmu=sys.argv[2]; outdir=sys.argv[3]
V={'AA':'o','AE':'a','AH':'u','AO':'o','AW':'ow','AY':'i','EH':'e','ER':'er','EY':'a','IH':'i','IY':'e',
   'OW':'o','OY':'oi','UH':'u','UW':'u'}
C={'B':'b','CH':'ch','D':'d','DH':'th','F':'f','G':'g','HH':'h','JH':'j','K':'k','L':'l','M':'m','N':'n',
   'NG':'ng','P':'p','R':'r','S':'s','SH':'sh','T':'t','TH':'th','V':'v','W':'w','Y':'y','Z':'z','ZH':'zh'}
pron={}
for ln in open(cmu,encoding='utf-8',errors='ignore'):
    p=ln.split()
    if not p or '(' in p[0]: continue
    w=p[0]
    s=''
    for ph in p[1:]:
        if ph=='#': break
        b=re.sub(r'\d','',ph); s+=V.get(b) or C.get(b,'')
    pron[w]=s
orth=[];phon=[];unk=0;tot=0
for f in sorted(glob.glob(pg+'/*.txt')):
    t=open(f,encoding='utf-8',errors='ignore').read()
    a=t.find('*** START'); b=t.find('*** END')
    if a>0 and b>a: t=t[a:b]
    for w in re.findall(r"[a-z']+",t.lower()):
        w2=w.strip("'")
        if not w2: continue
        tot+=1
        orth.append(re.sub("[^a-z]","",w2))
        if w2 in pron: phon.append(pron[w2])
        else: unk+=1; phon.append(re.sub("[^a-z]","",w2))
print('words',tot,'unknown',unk)
def table(s,name):
    a=np.frombuffer(s.encode(),dtype=np.uint8).astype(np.int64)-97
    idx=a[:-4]*26**4+a[1:-3]*26**3+a[2:-2]*26**2+a[3:-1]*26+a[4:]
    c=np.bincount(idx,minlength=26**5).astype(np.float64)
    lc=np.log(np.maximum(c,1)); m=lc.max()
    b=np.where(c>0, np.round(10+189*lc/m), 0).astype(np.uint8)
    b.tofile(outdir+'/'+name)
    print(name,len(s),'nonzero %.3f'%((c>0).mean()))
    return s
so=''.join(orth); sp=''.join(phon)
table(so,'orth5.bin'); table(sp,'phon5.bin')
open(outdir+'/phon_sample.txt','w').write(' '.join(phon[20000:20400]))
