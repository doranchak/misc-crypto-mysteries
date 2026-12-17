"""9x9 Playfair over the 81-character PANUL alphabet."""
import sys,json
AL="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,;:'\"?!-()#$%@&[]"
N=9
def square(kw,base=AL):
    s=''
    for ch in kw+base:
        if ch not in s: s+=ch
    return s
def dec(sq,c,N=9):
    pos={ch:i for i,ch in enumerate(sq)};p=[]
    for i in range(0,len(c)-1,2):
        a,b=pos[c[i]],pos[c[i+1]];ra,ca,rb,cb=a//N,a%N,b//N,b%N
        if ra==rb: p+=[sq[ra*N+(ca-1)%N],sq[rb*N+(cb-1)%N]]
        elif ca==cb: p+=[sq[((ra-1)%N)*N+ca],sq[((rb-1)%N)*N+cb]]
        else: p+=[sq[ra*N+cb],sq[rb*N+ca]]
    return ''.join(p)
def enc(sq,p,N=9):
    pos={ch:i for i,ch in enumerate(sq)};out=[]
    for i in range(0,len(p)-1,2):
        a,b=pos[p[i]],pos[p[i+1]];ra,ca,rb,cb=a//N,a%N,b//N,b%N
        if ra==rb: out+=[sq[ra*N+(ca+1)%N],sq[rb*N+(cb+1)%N]]
        elif ca==cb: out+=[sq[((ra+1)%N)*N+ca],sq[((rb+1)%N)*N+cb]]
        else: out+=[sq[ra*N+cb],sq[rb*N+ca]]
    return ''.join(out)
if __name__=='__main__':
    d=json.load(open(sys.argv[1]))
    for kw in sys.argv[3:]:
        print(repr(kw), dec(square(kw),d[sys.argv[2]][1])[:120])
