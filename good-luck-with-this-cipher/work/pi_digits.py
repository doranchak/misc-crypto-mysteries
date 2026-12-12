"""Compute N decimal digits of pi (Chudnovsky, binary splitting in libmpdec Decimal)
and write the digits after the decimal point to a file.  usage: pi_digits.py N outfile"""
import sys, decimal, time
from decimal import Decimal as D
N=int(sys.argv[1]); out=sys.argv[2]
c=decimal.getcontext(); c.prec=decimal.MAX_PREC; c.Emax=decimal.MAX_EMAX; c.Emin=decimal.MIN_EMIN
C3_24=D(640320)**3/24
def bs(a,b):
    if b-a==1:
        if a==0: Pab=Qab=D(1)
        else:
            Pab=D((6*a-5)*(2*a-1)*(6*a-1)); Qab=D(a*a*a)*C3_24
        Tab=Pab*(13591409+545140134*a)
        if a&1: Tab=-Tab
        return Pab,Qab,Tab
    m=(a+b)//2
    Pam,Qam,Tam=bs(a,m); Pmb,Qmb,Tmb=bs(m,b)
    return Pam*Pmb, Qam*Qmb, Qmb*Tam+Pam*Tmb
t=time.time()
terms=int(N/14.181647462725477)+2
P,Q,T=bs(0,terms)
c.prec=N+20
sq=D(10005).sqrt()
pi=(Q*426880*sq)/T
s=str(pi)
digs=s[2:2+N]
open(out,'w').write(digs)
print('done',N,'digits in',round(time.time()-t,1),'s; head',digs[:20])
