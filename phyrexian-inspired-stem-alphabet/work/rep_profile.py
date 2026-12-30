# Compare repeated n-gram counts of the glyph text with English samples of equal length.
import collections, random, re, sys, glob
def lines_from_trans(fn):
    L=[]
    for ln in open(fn):
        p=ln.split()
        if len(p)<3: continue
        t=[q.rsplit('@',1)[0] for q in p[2:]]
        L.append([g for g in t if g not in ('.','o')])
    return L
def prof(lines,nmax=9):
    out=[]
    for n in range(3,nmax+1):
        c=collections.Counter()
        for t in lines:
            for i in range(len(t)-n+1): c[tuple(t[i:i+n])]+=1
        out.append(sum(v-1 for v in c.values() if v>1))
    return out
G=lines_from_trans('trans_v1.txt')
lens=[len(t) for t in G]
print('glyph ', prof(G))
txt=''
for f in glob.glob('/Users/doranchak/Backups/cipher-generator/corpora/gutenberg_*.txt')[:30]:
    txt+=re.sub('[^a-z]','',open(f,errors='ignore').read().lower())
random.seed(1)
acc=[]
for k in range(200):
    s=random.randrange(len(txt)-800); pos=s; ls=[]
    for n in lens: ls.append(list(txt[pos:pos+n])); pos+=n
    acc.append(prof(ls))
import statistics as st
print('eng mean',[round(st.mean(a[i] for a in acc),1) for i in range(7)])
print('eng 95% ',[sorted(a[i] for a in acc)[190] for i in range(7)])
print('eng max ',[max(a[i] for a in acc) for i in range(7)])
