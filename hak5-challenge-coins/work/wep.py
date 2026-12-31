import sys,hashlib
def wep64(p):
    s=[0,0,0,0]
    for i,c in enumerate(p.encode()): s[i%4]^=c
    x=s[0]|s[1]<<8|s[2]<<16|s[3]<<24
    out=[]
    for i in range(20):
        x=(x*0x343FD+0x269EC3)&0xFFFFFFFF
        out.append((x>>16)&0xFF)
    return [bytes(out[i*5:i*5+5]).hex().upper() for i in range(4)]
def wep128(p):
    b=(p.encode()*64)[:64] if p else b''
    return hashlib.md5(b).hexdigest().upper()[:26]
if __name__=='__main__':
    for p in sys.argv[1:]:
        print(repr(p),wep64(p),wep128(p))
