"""Playfair encrypt/decrypt (5x5, J->I). Usage: playfair.py dec KEYWORD CIPHERTEXT"""
import sys
def square(kw):
    s=''
    for ch in (kw.upper().replace('J','I')+'ABCDEFGHIKLMNOPQRSTUVWXYZ'):
        if ch.isalpha() and ch not in s: s+=ch
    return s
def dec(sq,c):
    p=[];pos={ch:i for i,ch in enumerate(sq)}
    c=c.replace('J','I')
    for i in range(0,len(c),2):
        a,b=pos[c[i]],pos[c[i+1]];ra,ca,rb,cb=a//5,a%5,b//5,b%5
        if ra==rb: p+= [sq[ra*5+(ca-1)%5],sq[rb*5+(cb-1)%5]]
        elif ca==cb: p+=[sq[((ra-1)%5)*5+ca],sq[((rb-1)%5)*5+cb]]
        else: p+=[sq[ra*5+cb],sq[rb*5+ca]]
    return ''.join(p)
def enc(sq,p):
    out=[];pos={ch:i for i,ch in enumerate(sq)}
    for i in range(0,len(p),2):
        a,b=pos[p[i]],pos[p[i+1]];ra,ca,rb,cb=a//5,a%5,b//5,b%5
        if ra==rb: out+=[sq[ra*5+(ca+1)%5],sq[rb*5+(cb+1)%5]]
        elif ca==cb: out+=[sq[((ra+1)%5)*5+ca],sq[((rb+1)%5)*5+cb]]
        else: out+=[sq[ra*5+cb],sq[rb*5+ca]]
    return ''.join(out)
if __name__=='__main__':
    sq=square(sys.argv[2])
    print(sq)
    print(dec(sq,sys.argv[3]) if sys.argv[1]=='dec' else enc(sq,sys.argv[3]))
