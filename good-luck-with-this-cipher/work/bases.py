import itertools
toks="390990394+9 85663602+7 140412840+7 1785960+7 4403280+5 67145597+7 2151623+5 1815085337+9 218575664+7 167+3 692059604+9 67145597+7 2151623+5 18519828+7".split()
T=[(int(a),int(b)) for a,b in (t.split('+') for t in toks)]
words=set()
import os; WL=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../(unresolved)/agony-column-lovers-ciphers/work/count_1w.txt')  # Norvig count_1w
for i,l in enumerate(open(WL)):
    if i>60000: break
    w=l.split()[0].upper()
    words.add(w)
def digits(x,b):
    d=[]
    while x: d.append(x%b); x//=b
    return d[::-1]
def bijd(x,b):
    d=[]
    while x>0:
        x-=1; d.append(x%b+1); x//=b
    return d[::-1]
res=[]
for b in range(2,100):
  for kind in ('std','bij'):
    for off in range(0,3):
      for mode in ('x','x+n','x-n','x*n'):
        for shiftmode in ('none','+n','-n','+i','-i'):
          hits=0; outs=[]
          for (x,n) in T:
            v={'x':x,'x+n':x+n,'x-n':x-n,'x*n':x*n}[mode]
            d=digits(v,b) if kind=='std' else bijd(v,b)
            s=''
            for j,dd in enumerate(d):
              k=dd-off
              if shiftmode=='+n': k+=n
              if shiftmode=='-n': k-=n
              if shiftmode=='+i': k+=j
              if shiftmode=='-i': k-=j
              if b<=26 or shiftmode!='none': k%=26
              s+=chr(65+k) if 0<=k<26 else '?'
            outs.append(s)
            if s in words: hits+=1
          res.append((hits,b,kind,off,mode,shiftmode,outs))
res.sort(key=lambda r:-r[0])
for r in res[:15]: print(r[:6], ' '.join(r[6]) if r[0]>=3 else '')
