# Apply the seek-gate "key" operations (mirror/Atbash, Caesar 3, rail fence 3, reversal) to the reply phrase
# and to the concatenated answers; print everything (short strings, no search).
import itertools
A='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def atbash(s): return ''.join(A[25-A.index(c)] if c in A else c for c in s)
def caesar(s,k): return ''.join(A[(A.index(c)+k)%26] if c in A else c for c in s)
def rail_enc(s,n):
    rails=[[] for _ in range(n)]; r,d=0,1
    for c in s:
        rails[r].append(c)
        if r==0: d=1
        elif r==n-1: d=-1
        r+=d
    return ''.join(''.join(x) for x in rails)
def rail_dec(s,n):
    pat=[];r,d=0,1
    for i in range(len(s)):
        pat.append(r)
        if r==0: d=1
        elif r==n-1: d=-1
        r+=d
    order=sorted(range(len(s)),key=lambda i:(pat[i],i))
    out=['']*len(s)
    for c,i in zip(s,order): out[i]=c
    return ''.join(out)
for label,s in (('reply','SNAKEFORLOTUSBUTTERFLY'),('reply words','SNAKE FOR LOTUS BUTTERFLY'),
                ('answers','MIRRORE381MORSETHREEE381')):
    print('==',label,s)
    print(' atbash      ',atbash(s))
    for k in (3,-3,1,-1,13): print(' caesar%+d   '%k,caesar(s,k))
    print(' reversed    ',s[::-1])
    for n in (2,3,4,5):
        t=s.replace(' ','')
        print(' rail%d enc   '%n,rail_enc(t,n),'  dec',rail_dec(t,n))
