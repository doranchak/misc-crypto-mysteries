L=['226263372263212212102231235211272262633922213262472231','221111222119223123521128226263302231221232482262213211','272262123211292262132221102231223122211722621111221219']
def dec(b,w,off):
    out=''
    for i in range(off,len(b)-w+1,w):
        v=int(b[i:i+w],2)
        out+=chr(v) if 32<=v<127 else '.'
    return out
for drop in ('89','','0189'):
  for mode in ('concat','perline'):
    srcs=[''.join(L)] if mode=='concat' else L
    for bits in (2,3,4):
      bs=[''.join(format(int(d)%(2**bits),'0%db'%bits) for d in s if d not in drop) for s in srcs]
      for w in (7,8):
        for off in range(w):
          t='|'.join(dec(b,w,off) for b in bs)
          sc=sum(c.isalpha() or c==' ' for c in t)/len(t)
          print(drop,mode,bits,w,off,round(sc,2))
