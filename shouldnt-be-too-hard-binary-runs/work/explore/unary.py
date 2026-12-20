L=['226263372263212212102231235211272262633922213262472231','221111222119223123521128226263302231221232482262213211','272262123211292262132221102231223122211722621111221219']
def dec(b,w,off,rev=False):
    out=''
    for i in range(off,len(b)-w+1,w):
        ch=b[i:i+w]
        if rev: ch=ch[::-1]
        v=int(ch,2)
        if w>=7: out+=chr(v) if 32<=v<127 else '.'
        else: out+=chr(64+v) if 1<=v<=26 else ('_' if v==0 else '.')
    return out
for mode in ('concat','perline'):
  for a,b_ in (('1','0'),('0','1')):
    for pos in ('suffix','prefix'):
      bs=[]
      srcs=[''.join(L)] if mode=='concat' else L
      for s in srcs:
        b=''
        for d in s:
          b+= (a*int(d)+b_) if pos=='suffix' else (b_+a*int(d))
        bs.append(b)
      for w in (5,7,8):
        for off in range(w):
          t=' | '.join(dec(b,w,off) for b in bs)
          sc=sum(c.isalpha() or c==' ' for c in t)/len(t)
          if (w>=7 and sc>0.6) or (w==5 and sc>0.9): print(mode,a,b_,pos,w,off,round(sc,2),t[:120])
      print(mode,a,b_,pos,[len(b) for b in bs])
