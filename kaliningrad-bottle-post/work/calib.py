import re, random, math, collections, statistics as st, sys, unicodedata
sys.path.insert(0,'.')
import ct
D='/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/4732d892-88d3-4422-8b2b-63ee653b2a9e/scratchpad/de/'
def german_words():
    t=open(D+'kafka.txt',encoding='utf-8').read()
    t=t[t.find('*** START'):t.find('*** END')]
    t=t.lower().replace('ß','ss')
    t=unicodedata.normalize('NFD',t)
    t=''.join(c for c in t if not unicodedata.combining(c))
    return re.findall(r'[a-z]+',t)
def mi(words):
    pairs=collections.Counter(); a=collections.Counter(); b=collections.Counter()
    for w in words:
        for i in range(len(w)-1):
            pairs[w[i:i+2]]+=1; a[w[i]]+=1; b[w[i+1]]+=1
    N=sum(pairs.values())
    return sum(c/N*math.log2(c*N/(a[p[0]]*b[p[1]])) for p,c in pairs.items())
def z(ws,rnd,T=100):
    real=mi(ws); nm=[mi([''.join(rnd.sample(w,len(w))) for w in ws]) for t in range(T)]
    return (real-st.mean(nm))/st.stdev(nm)
if __name__=='__main__':
    gw=german_words(); rnd=random.Random(5)
    def sample(n=979):
        i=rnd.randrange(len(gw)-400); out=[]; L=0
        while L<n: out.append(gw[i]); L+=len(gw[i]); i+=1
        return out
    res=collections.defaultdict(list)
    for k in range(20):
        ws=sample()
        res['plain German'].append(z(ws,rnd))
        sub=dict(zip('abcdefghijklmnopqrstuvwxyz',rnd.sample('abcdefghijklmnopqrstuvwxyz',26)))
        res['mono-sub German'].append(z([''.join(sub[c] for c in w) for w in ws],rnd))
        res['each word reversed'].append(z([w[::-1] for w in ws],rnd))
        s=''.join(ws); cols=7; key=rnd.sample(range(cols),cols)
        tr=''.join(s[c::cols] for c in key); out=[];kk=0
        for w in ws: out.append(tr[kk:kk+len(w)]); kk+=len(w)
        res['columnar-7, fake spaces'].append(z(out,rnd))
        s2=''.join(ws); tr=s2[::2]+s2[1::2]; out=[];kk=0
        for w in ws: out.append(tr[kk:kk+len(w)]); kk+=len(w)
        res['rail-2, fake spaces'].append(z(out,rnd))
    for k,v in res.items(): print('%-28s z = %5.1f ± %.1f'%(k,st.mean(v),st.stdev(v)))
    print('cipher (folded)               z = %5.1f'%z(ct.word_letters(),rnd,300))
