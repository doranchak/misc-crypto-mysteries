# Compare float64 log10 rounding with 40-digit Decimal for every 5-figure argument
import math
from decimal import Decimal, getcontext
getcontext().prec=40
bad=[];close=[]
for r in range(10000,100001):
    m=Decimal(r).log10(); f=(m-int(m))*Decimal(10**7)
    e_dec=int((f+Decimal('0.5'))//1)
    x=(math.log10(r)-math.floor(math.log10(r)))*1e7
    e_flt=int(math.floor(x+0.5))
    if e_dec!=e_flt: bad.append(r)
    d=abs(f-int(f)-Decimal('0.5'))
    close.append((d,r))
close.sort()
print('float vs decimal disagreements:',bad[:10],len(bad))
print('closest-to-half cases (distance in units of 1e-7):',[(float(d),r) for d,r in close[:5]])
