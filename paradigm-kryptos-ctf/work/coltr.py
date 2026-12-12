import sys;sys.path.insert(0,'.')
from common import *
def col_dec(c,ord_):
    w=len(ord_);n=len(c);h,r=divmod(n,w)
    out=[None]*n;pos=0
    for col in ord_:
        L=h+(1 if col<r else 0)
        for j in range(L): out[j*w+col]=c[pos];pos+=1
    return ''.join(out)
def col_enc(p,ord_):
    w=len(ord_)
    return ''.join(p[col::w] for col in ord_)
def key_order(kw):
    # standard: columns read in alphabetical order of key letters (ties left-to-right)
    return sorted(range(len(kw)),key=lambda i:(kw[i],i))
