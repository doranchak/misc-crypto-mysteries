# Convert Aozora Bunko texts to Hepburn romaji (pykakasi) and build a 26^5 byte table.
import re, glob, sys, numpy as np, pykakasi
src=sys.argv[1]; out=sys.argv[2]
kk=pykakasi.kakasi()
toks=[]
for f in sorted(glob.glob(src+'/x_*/*.txt')):
    t=open(f,encoding='shift_jis',errors='ignore').read()
    parts=t.split('-------------------------------------------------------')
    if len(parts)>=3: t=parts[2]
    t=t.split('底本：')[0]
    t=re.sub(r'《[^》]*》','',t); t=re.sub(r'［＃[^］]*］','',t); t=t.replace('｜','')
    for it in kk.convert(t):
        h=it['hepburn'].lower()
        if it['orig']=='は' : h='wa'
        if it['orig']=='へ' : h='e'
        h=re.sub('[^a-z]','',h)
        if h: toks.append(h)
s=''.join(toks)
print('letters',len(s))
import collections
c=collections.Counter(s); n=len(s)
print(' '.join('%s%.1f'%(k,100*v/n) for k,v in c.most_common()))
print('IC %.4f'%(sum(v*(v-1) for v in c.values())/(n*(n-1))))
open(out+'.sample.txt','w').write(' '.join(toks[5000:5300]))
a=np.frombuffer(s.encode(),dtype=np.uint8).astype(np.int64)-97
idx=a[:-4]*26**4+a[1:-3]*26**3+a[2:-2]*26**2+a[3:-1]*26+a[4:]
cnt=np.bincount(idx,minlength=26**5).astype(np.float64)
lc=np.log(np.maximum(cnt,1)); m=lc.max()
np.where(cnt>0,np.round(10+189*lc/m),0).astype(np.uint8).tofile(out)
print('nonzero %.4f'%((cnt>0).mean()))
