import collections, random, sys
def minseg(cnt):
    M=len(cnt); INF=10**9; dp=[0]+[INF]*M
    for j in range(1,M+1):
        for i in range(j):
            seg=cnt[i:j]
            # valid: non-increasing and max-min<=1
            if max(seg)-min(seg)<=1 and all(a>=b for a,b in zip(seg,seg[1:])):
                dp[j]=min(dp[j],dp[i]+1)
    return dp[M]
for fn,M in [('test_cipher_2012-09-10.num',48),('cipher.num',57)]:
    c=[int(x) for x in open(fn).read().split()]
    cnt=collections.Counter(c); v=[cnt[i] for i in range(M)]
    # also allow cyclic rotation of indices (constant shift)
    best=min(minseg(v[r:]+v[:r]) for r in range(M))
    rnd=[]
    for t in range(200):
        w=v[:]; random.shuffle(w); rnd.append(minseg(w))
    print(fn, 'minseg', minseg(v), 'best over rotations', best, 'random perms mean', sum(rnd)/len(rnd), 'min', min(rnd))
