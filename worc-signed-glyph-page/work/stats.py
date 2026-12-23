import sys
from collections import Counter
def load(fn='work/transcription.txt'):
    return [l.split() for l in open(fn) if not l.startswith('#') and l.strip()]
if __name__=='__main__':
    L=load(sys.argv[1] if len(sys.argv)>1 else 'work/transcription.txt')
    s=[t for l in L for t in l]
    N=len(s); c=Counter(s)
    ic=sum(v*(v-1) for v in c.values())/(N*(N-1))
    print('N',N,'types',len(c),'IC',round(ic,4),'IC*26',round(ic*26,2))
    # bigram stats
    b=Counter(zip(s,s[1:]))
    print('doubles', [(k,v) for k,v in b.items() if k[0]==k[1]])
    print('top bigrams', b.most_common(15))
    # repeated ngrams
    for n in range(3,9):
        g=Counter(tuple(s[i:i+n]) for i in range(N-n+1))
        r=[(' '.join(k),v) for k,v in g.items() if v>1]
        if r: print(n, r)
