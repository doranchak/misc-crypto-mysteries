# minimal pure-python AES (decrypt + encrypt) for 128/192/256-bit keys
import hashlib
S=[0]*256; Si=[0]*256
def _init():
    p=q=1
    while True:
        p=p^((p<<1)&0xFF)^(0x1B if p&0x80 else 0)
        q^=q<<1; q^=q<<2; q^=q<<4; q&=0xFF
        if q&0x80: q^=0x09
        x=q^((q<<1|q>>7)&0xFF)^((q<<2|q>>6)&0xFF)^((q<<3|q>>5)&0xFF)^((q<<4|q>>4)&0xFF)
        S[p]=x^0x63
        if p==1: break
    S[0]=0x63
    for i in range(256): Si[S[i]]=i
_init()
def xt(a): return ((a<<1)^0x1B)&0xFF if a&0x80 else a<<1
def mul(a,b):
    r=0
    while b:
        if b&1: r^=a
        a=xt(a); b>>=1
    return r
M9=[mul(i,9) for i in range(256)];M11=[mul(i,11) for i in range(256)];M13=[mul(i,13) for i in range(256)];M14=[mul(i,14) for i in range(256)]
M2=[mul(i,2) for i in range(256)];M3=[mul(i,3) for i in range(256)]
def expand(key):
    nk=len(key)//4; nr=nk+6; w=[list(key[4*i:4*i+4]) for i in range(nk)]; rc=1
    for i in range(nk,4*(nr+1)):
        t=w[i-1][:]
        if i%nk==0:
            t=t[1:]+t[:1]; t=[S[b] for b in t]; t[0]^=rc; rc=xt(rc)
        elif nk>6 and i%nk==4: t=[S[b] for b in t]
        w.append([a^b for a,b in zip(w[i-nk],t)])
    return [sum(w[4*r:4*r+4],[]) for r in range(nr+1)]
def dec_block(rk,b):
    nr=len(rk)-1; s=[x^y for x,y in zip(b,rk[nr])]
    for r in range(nr-1,-1,-1):
        # inv shift rows
        s=[s[(i-4*(i%4))%16] if False else s[((i//4 - i%4)%4)*4+i%4] for i in range(16)]
        s=[Si[x] for x in s]
        s=[x^y for x,y in zip(s,rk[r])]
        if r>0:
            t=[]
            for c in range(4):
                a=s[4*c:4*c+4]
                t+= [M14[a[0]]^M11[a[1]]^M13[a[2]]^M9[a[3]], M9[a[0]]^M14[a[1]]^M11[a[2]]^M13[a[3]],
                     M13[a[0]]^M9[a[1]]^M14[a[2]]^M11[a[3]], M11[a[0]]^M13[a[1]]^M9[a[2]]^M14[a[3]]]
            s=t
    return bytes(s)
def enc_block(rk,b):
    nr=len(rk)-1; s=[x^y for x,y in zip(b,rk[0])]
    for r in range(1,nr+1):
        s=[S[x] for x in s]
        s=[s[((i//4 + i%4)%4)*4+i%4] for i in range(16)]
        if r<nr:
            t=[]
            for c in range(4):
                a=s[4*c:4*c+4]
                t+=[M2[a[0]]^M3[a[1]]^a[2]^a[3], a[0]^M2[a[1]]^M3[a[2]]^a[3], a[0]^a[1]^M2[a[2]]^M3[a[3]], M3[a[0]]^a[1]^a[2]^M2[a[3]]]
            s=t
        s=[x^y for x,y in zip(s,rk[r])]
    return bytes(s)
def evp(passw,salt,klen=32,ivlen=16,md='md5'):
    d=b'';prev=b''
    while len(d)<klen+ivlen:
        prev=hashlib.new(md,prev+passw+salt).digest(); d+=prev
    return d[:klen],d[klen:klen+ivlen]
def cbc_dec(key,iv,ct):
    rk=expand(key); out=b''; prev=iv
    for i in range(0,len(ct),16):
        blk=ct[i:i+16]; p=dec_block(rk,blk); out+=bytes(a^b for a,b in zip(p,prev)); prev=blk
    return out
def cbc_enc(key,iv,pt):
    rk=expand(key); out=b''; prev=iv
    for i in range(0,len(pt),16):
        blk=bytes(a^b for a,b in zip(pt[i:i+16],prev)); c=enc_block(rk,blk); out+=c; prev=c
    return out
