import collections, random, sys
L=[l.strip() for l in open(sys.argv[1])]
c=''.join(L); N=len(c)
def bigram_reps(s):
    cnt=collections.Counter(s[i:i+2] for i in range(len(s)-1))
    return sum(v-1 for v in cnt.values() if v>1)
def period_reps(s,p):
    cnt=collections.Counter(s[i]+s[i+p] for i in range(len(s)-p))
    return sum(v-1 for v in cnt.values() if v>1)
print('bigram repeats (p=1):', bigram_reps(c))
rs=[]
random.seed(1)
sh=list(c)
nulls={p:[] for p in range(1,41)}
for t in range(300):
    random.shuffle(sh); s=''.join(sh)
    for p in range(1,41): nulls[p].append(period_reps(s,p))
import statistics
for p in range(1,41):
    v=period_reps(c,p); m=statistics.mean(nulls[p]); sd=statistics.pstdev(nulls[p])
    print(p, v, round(m,1), round((v-m)/sd,2), '*' if (v-m)/sd>2.5 else '')
# trigrams
cnt3=collections.Counter(c[i:i+3] for i in range(N-2))
print('repeated trigrams', [(k,v) for k,v in cnt3.items() if v>1])
cnt2=collections.Counter(c[i:i+2] for i in range(N-1))
print('repeated bigrams', sorted([(k,v) for k,v in cnt2.items() if v>1], key=lambda x:-x[1]))
# doublets
print('doublets', [(i,c[i:i+2]) for i in range(N-1) if c[i]==c[i+1]])
