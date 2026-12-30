# Planted English control with the glyph text's line lengths, 22 symbols, and confusion noise.
import random, re, glob, sys
rate=float(sys.argv[1]); seed=int(sys.argv[2]); out=sys.argv[3]
lens=[]
for ln in open('trans_v1.txt'):
    p=ln.split()
    if len(p)<3: continue
    lens.append(sum(1 for q in p[2:] if q.rsplit('@',1)[0] not in ('.','o')))
txt=''
for f in sorted(glob.glob('/Users/doranchak/Backups/cipher-generator/corpora/gutenberg_*.txt'))[:30]:
    txt+=re.sub('[^a-z]','',open(f,errors='ignore').read().lower())
random.seed(seed)
s=random.randrange(len(txt)-1000)
plain=txt[s:s+sum(lens)]
letters='etaoinshrdlcumwfgypbvkjxqz'
# 22 symbols: merge j->i, x->k, q->k, z->s  (rare letters)
mp={c:i+1 for i,c in enumerate(letters[:22])}
mp.update({'j':mp['i'],'x':mp['k'],'q':mp['k'],'z':mp['s']})
# confusion groups over symbol ids (random grouping of 22 ids into pairs/triples like the glyph confusions)
ids=list(range(1,23)); random.shuffle(ids)
groups=[ids[0:2],ids[2:4],ids[4:7],ids[7:10],ids[10:12],ids[12:14]]
gof={i:g for g in groups for i in g}
seq=[mp[c] for c in plain]
nerr=0
for k in range(len(seq)):
    if seq[k] in gof and random.random()<rate:
        seq[k]=random.choice([x for x in gof[seq[k]] if x!=seq[k]]); nerr+=1
pos=0
with open(out,'w') as f:
    for n in lens:
        f.write(' '.join(map(str,seq[pos:pos+n]))+'\n'); pos+=n
open(out+'.plain','w').write(plain)
print('errors',nerr,'of',len(seq),'%.1f%%'%(100*nerr/len(seq)))
