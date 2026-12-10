import collections, math
exec(open('check.py').read().split('import collections')[0].replace("print(","(lambda *a,**k:None)("))
ks=[a^b for a,b in zip(pb,ct)]
def MI(a,b):
    n=len(a); ca=collections.Counter(a); cb=collections.Counter(b); cab=collections.Counter(zip(a,b))
    return sum(v/n*math.log2(v*n/(ca[x]*cb[y])) for (x,y),v in cab.items())
w=open('../sources/arany_lacinak.wiki',encoding='utf-8').read()
body=w[w.index('<poem>')+6:w.index('</poem')].strip('\n')
cands={
 'toldi1':open('/Users/doranchak/projects/github/misc-crypto-mysteries/my-own-encrypted-text-hungarian/plaintext.txt','rb').read(),
 'lacinak_full':body.replace('\n','\r\n').encode('utf-8'),
 'self':pb,
}
for name,kt in cands.items():
    res=[]
    for off in range(-len(ks)+200,len(kt)-200):
        pairs=[(kt[i+off],ks[i]) for i in range(len(ks)) if 0<=i+off<len(kt)]
        a,b=zip(*pairs); res.append((MI(a,b)-0.0,off,len(pairs)))
    # normalise roughly by sample size: report top raw and those with n>=600
    big=[r for r in res if r[2]>=600]; big.sort(reverse=True)
    print(name,'top(n>=600)',[(round(a,3),o,n) for a,o,n in big[:5]])
