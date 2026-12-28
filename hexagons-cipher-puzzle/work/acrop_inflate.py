# aCropalypse-style recovery: the puzzle PNG carries 46,933 bytes of a previous, larger PNG after its IEND.
# Rebuild the leftover zlib fragment, find a deflate block start by brute-force bit offset,
# and inflate with an unknown (None-filled) 32 KB window.
import sys, struct, pickle
# usage: acrop_inflate.py PUZZLE.png OUT.pkl  (OUT gets the decompressed tail, unknown bytes = -1)
src=sys.argv[1]; out=sys.argv[2]
d=open(src,'rb').read()
iend=d.find(b'IEND')+8
t=d[iend:]
# split into IDAT payloads
frag=[]; pos=0
import re
marks=[m.start() for m in re.finditer(b'IDAT',t)]
first_len_pos=marks[0]-4
frag.append(t[0:first_len_pos-4])          # drop CRC of the truncated chunk
for m in marks:
    n=struct.unpack('>I',t[m-4:m])[0]
    frag.append(t[m+4:m+4+n])
stream=b''.join(frag)
print('fragment bytes',len(stream))

class BitReader:
    def __init__(s,data,bitpos): s.d=data; s.p=bitpos
    def bits(s,n):
        v=0
        for i in range(n):
            byte=s.p>>3
            if byte>=len(s.d): raise EOFError
            v|=((s.d[byte]>>(s.p&7))&1)<<i; s.p+=1
        return v
def build(lengths):
    # canonical huffman -> dict (len,code)->sym
    maxl=max(lengths) if lengths else 0
    bl=[0]*(maxl+1)
    for l in lengths:
        if l: bl[l]+=1
    code=0; nxt=[0]*(maxl+2)
    for b in range(1,maxl+1):
        code=(code+bl[b-1])<<1; nxt[b]=code
    tab={}
    for sym,l in enumerate(lengths):
        if l:
            tab[(l,nxt[l])]=sym; nxt[l]+=1
    # validate: over-subscribed?
    left=1
    for b in range(1,maxl+1):
        left=(left<<1)-bl[b]
        if left<0: raise ValueError('oversub')
    return tab,maxl
def decsym(br,tab):
    tab,maxl=tab
    code=0
    for l in range(1,maxl+1):
        code=(code<<1)|br.bits(1)
        s=tab.get((l,code))
        if s is not None: return s
    raise ValueError('badcode')
LB=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258]
LE=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0]
DB=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577]
DE=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13]
FIXL=build([8]*144+[9]*112+[7]*24+[8]*8); FIXD=build([5]*30)
def inflate(data,bitpos,maxout=60_000_000,need_final=True):
    br=BitReader(data,bitpos); outb=[]  # list of ints or None
    W=32768
    window=[None]*W  # unknown history
    o=bytearray(); unk=[]  # we store unknown as -1 in a list
    res=[]
    nblocks=0
    while True:
        final=br.bits(1); typ=br.bits(2)
        if typ==3: raise ValueError('btype3')
        if typ==0:
            br.p=(br.p+7)&~7
            ln=br.bits(16); nl=br.bits(16)
            if ln^0xffff!=nl: raise ValueError('stored len')
            for i in range(ln): res.append(br.bits(8))
        else:
            if typ==1: lt,dt=FIXL,FIXD
            else:
                hlit=br.bits(5)+257; hdist=br.bits(5)+1; hclen=br.bits(4)+4
                if hlit>286 or hdist>30: raise ValueError('hlit')
                order=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15]
                cl=[0]*19
                for i in range(hclen): cl[order[i]]=br.bits(3)
                ct=build(cl)
                lens=[]
                while len(lens)<hlit+hdist:
                    s=decsym(br,ct)
                    if s<16: lens.append(s)
                    elif s==16:
                        if not lens: raise ValueError('rep')
                        lens+= [lens[-1]]*(3+br.bits(2))
                    elif s==17: lens+=[0]*(3+br.bits(3))
                    else: lens+=[0]*(11+br.bits(7))
                if len(lens)>hlit+hdist: raise ValueError('lens overflow')
                if lens[256]==0: raise ValueError('no EOB')
                lt=build(lens[:hlit]); dt=build(lens[hlit:]) if any(lens[hlit:]) else None
            while True:
                s=decsym(br,lt)
                if s<256: res.append(s)
                elif s==256: break
                else:
                    s-=257
                    if s>=29: raise ValueError('len sym')
                    L=LB[s]+br.bits(LE[s])
                    if dt is None: raise ValueError('no dist')
                    ds=decsym(br,dt)
                    if ds>=30: raise ValueError('dist sym')
                    Dd=DB[ds]+br.bits(DE[ds])
                    if Dd>32768: raise ValueError('dist>32k')
                    start=len(res)-Dd
                    for k in range(L):
                        idx=start+k
                        res.append(res[idx] if idx>=0 else -1)
                if len(res)>maxout: raise ValueError('too long')
        nblocks+=1
        if final: break
    return res,br.p,nblocks
if __name__=='__main__':
    # search bit offsets in first part
    found=None
    for bp in range(0,8*4000):
        try:
            res,endp,nb=inflate(stream,bp,maxout=200_000_000)
        except (ValueError,EOFError,IndexError,KeyError) as e:
            continue
        rem=len(stream)*8-endp
        print('candidate bitpos',bp,'blocks',nb,'out',len(res),'remaining bits',rem, flush=True)
        if nb>=2 and rem<=8*4+7:
            found=(bp,res); break
    if found:
        bp,res=found
        pickle.dump(res,open(out,'wb'))
        print('saved',len(res),'unknown',sum(1 for x in res if x<0))
