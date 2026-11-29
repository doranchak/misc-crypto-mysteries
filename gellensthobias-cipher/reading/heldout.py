"""Held-out test: key from L13 'because I have the' only; decode every other word made solely of those classes."""
import random,collections
import os,sys
# English word list: hermitdave FrequencyWords 2018 en_50k.txt (https://github.com/hermitdave/FrequencyWords)
WL=sys.argv[1] if len(sys.argv)>1 else 'en_50k.txt'
HERE=os.path.dirname(os.path.abspath(__file__))
freq={}
for l in open(WL):
    w,c=l.split()
    if w.isalpha() and w.isascii(): freq.setdefault(w,int(c))
top=set(w for w,c in sorted(freq.items(),key=lambda t:-t[1])[:20000])
lines={}
for l in open(os.path.join(HERE,'transcription_v4.txt')):
    if l.startswith('#'): continue
    a,b=l.strip().split(': ',1); lines[a]=b.replace('|',' ').replace(',',' ').replace('(','').split()
key={'P':'b','M':'e','x':'c','L':'a','n':'a','m':'u','W':'s','i':'i','X':'h','v':'v','k':'t'}
test=[(ln,w) for ln,ws in lines.items() for w in ws if ln!='L13' and all(g in key for g in w)]
def hits(words,key):
    return [(w,''.join(key[g] for g in w),''.join(key[g] for g in w) in top) for w in words]
res=hits([w for _,w in test],key)
print('held-out words:',len(res)); 
for (ln,w),r in zip(test,res): print(' ',ln,w,'->',r[1],'OK' if r[2] else '--')
real=sum(r[2] for r in res)
# null 1: random keys over same classes (letters drawn from English unigram)
uni='etaoinshrdlcumwfgypbvkjxqz'
rng=random.Random(1); cnt=0;N=20000; dist=collections.Counter()
import string
for _ in range(N):
    k={c:rng.choice(string.ascii_lowercase) for c in key}
    h=sum(''.join(k[g] for g in w) in top for _,w in test); dist[h]+=1
    if h>=real: cnt+=1
print('real hits',real,'/',len(test),' random-key p =',cnt/N, ' null mean',sum(h*c for h,c in dist.items())/N)
# null 2: shuffle glyphs of all non-L13 words (keep lengths), then same key
allg=[g for ln,ws in lines.items() if ln!='L13' for w in ws for g in w]
lens=[len(w) for ln,ws in lines.items() if ln!='L13' for w in ws]
cnt2=0;tot=0;N2=5000;hs=[]
for _ in range(N2):
    rng.shuffle(allg); i=0; ws=[]
    for L_ in lens: ws.append(''.join(allg[i:i+L_])); i+=L_
    t=[w for w in ws if all(g in key for g in w)]
    h=sum(''.join(key[g] for g in w) in top for w in t); hs.append((h,len(t)))
    if h>=real: cnt2+=1
print('shuffle null: p(h>=real)=',cnt2/N2,' mean hits',sum(h for h,_ in hs)/N2,' mean testable',sum(t for _,t in hs)/N2)
