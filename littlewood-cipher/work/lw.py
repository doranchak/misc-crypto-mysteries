import math
def E(r):
    """7-figure common-log mantissa of integer r (10000<=r<=99999), correctly rounded."""
    from decimal import Decimal, getcontext
    getcontext().prec=40
    m=Decimal(r).log10()
    frac=m-int(m)
    return int((frac*Decimal(10**7)+Decimal('0.5'))//1)
def shifts(N,L,mod=26):
    return [(E(N+i)%100)%mod for i in range(L)]
def dec(ct,N,mod=26):
    ct=''.join(c for c in ct.upper() if c.isalpha())
    s=shifts(N,len(ct),mod)
    return ''.join(chr((ord(c)-65-k)%26+65) for c,k in zip(ct,s))
def enc(pt,N,mod=26):
    pt=''.join(c for c in pt.upper() if c.isalpha())
    s=shifts(N,len(pt),mod)
    return ''.join(chr((ord(c)-65+k)%26+65) for c,k in zip(pt,s))
