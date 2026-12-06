import gzip, numpy as np, os
A='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
HERE=os.path.dirname(os.path.abspath(__file__))
def letters():
    t=open(os.path.join(HERE,'..','ciphertext.txt')).read()
    return ''.join(c for c in t if c.isalpha())
_NG={}
def ngram(n=5):
    if n in _NG: return _NG[n]
    cache=os.path.join(HERE,f'.ng{n}.npy')
    if os.path.exists(cache): a=np.load(cache)
    else:
        p=os.path.expanduser(f'~/projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams/{n}-grams_english_jarlve_reddit_v1912.gz')
        a=np.frombuffer(gzip.open(p).read(),dtype=np.uint8).copy(); np.save(cache,a)
    _NG[n]=a; return a
def score(s,n=5):
    g=ngram(n); s=[A.index(c) for c in s]
    if len(s)<n: return 0
    tot=0
    for i in range(len(s)-n+1):
        idx=0
        for c in s[i:i+n]: idx=idx*26+c
        tot+=int(g[idx])
    return tot/(len(s)-n+1)
def sub(c,p): return ''.join(A[(A.index(x)-A.index(y))%26] for x,y in zip(c,p))
