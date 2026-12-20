L=['226263372263212212102231235211272262633922213262472231','221111222119223123521128226263302231221232482262213211','272262123211292262132221102231223122211722621111221219']
def rle(s,start):
    b='';cur=start
    for d in s:
        b+=cur*int(d); cur='1' if cur=='0' else '0'
    return b
def score(t):
    return sum(c.isalpha() or c==' ' for c in t)/max(1,len(t))
res=[]
for mode in ('concat','perline'):
    for start in '01':
        if mode=='concat': bs=[rle(''.join(L),start)]
        else: bs=[rle(l,start) for l in L]
        for w in (5,6,7,8):
            for off in range(w):
                for rev in (0,1):
                    for inv in (0,1):
                        out=''
                        for b in bs:
                            bb=b[off:]
                            if inv: bb=bb.translate(str.maketrans('01','10'))
                            for i in range(0,len(bb)-w+1,w):
                                ch=bb[i:i+w]
                                if rev: ch=ch[::-1]
                                v=int(ch,2)
                                if w<=6: out+=chr(64+v) if 1<=v<=26 else ('_' if v==0 else '.')
                                else: out+=chr(v) if 32<=v<127 else '.'
                        res.append((score(out),mode,start,w,off,rev,inv,out))
res.sort(reverse=True)
for r in res[:12]: print(round(r[0],2),r[1:7])
