import sys,itertools
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import aes
L1="U2FsdGVkX19j+07Yg/IuLAXxN8GmCyLiD"
L2="U/bDhmo2ZqyqAwDWvZOWlT1c30IvHSO"
full=L1+L2
B64='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
def tobytes(chars):
    bits=''.join(format(B64.index(c),'06b') for c in chars)
    return bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-len(bits)%8,8))
b=tobytes(full); salt=b[8:16]; C1=b[16:32]
key,iv=aes.evp(b'32D274BD48',salt); rk=aes.expand(key)
print(aes.cbc_dec(key,iv,C1))
a2={11:'qg',14:'D0O',16:'vryV',17:'Zz2',18:'O0',20:'lI1Tfti',21:'T1Ilfti',22:'1lITfti',25:'0O',26:'Il1i',29:'S5',30:'O0'}
pos=sorted(a2)
pr=set(range(32,127)); n=0; sols=[]
for combo in itertools.product(*[a2[p] for p in pos]):
    l2=list(L2)
    for p,c in zip(pos,combo): l2[p]=c
    C2=tobytes(list(L1)+l2)[32:48]
    P2=bytes(x^y for x,y in zip(aes.dec_block(rk,C2),C1))
    k=P2[-1]
    if 1<=k<=16 and P2[-k:]==bytes([k])*k and all(x in pr for x in P2[:-k]):
        sols.append((''.join(l2),P2)); print(''.join(l2),P2,flush=True)
print('done',len(sols))
