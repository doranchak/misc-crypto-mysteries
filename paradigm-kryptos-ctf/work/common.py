import os,math,collections
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
DATA=os.path.join(HERE,'..','data')
A='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
Q=np.load(os.path.join(HERE,'quad_en.npy'))
def ct(i): return open(f'{DATA}/pk{i}.txt').read().strip()
def keyed(kw,base=A):
    out=''
    for ch in kw+base:
        if ch not in out: out+=ch
    return out
KA=keyed('KRYPTOS')
def toidx(s): return np.frombuffer(s.encode(),dtype=np.uint8).astype(np.int64)-65
def qs(s):
    a=toidx(s) if isinstance(s,str) else np.asarray(s)
    if len(a)<4: return -99.0
    k=((a[:-3]*26+a[1:-2])*26+a[2:-1])*26+a[3:]
    return float(Q[k].mean())
def ic(s):
    c=collections.Counter(s);n=len(s)
    return sum(v*(v-1) for v in c.values())/(n*(n-1)) if n>1 else 0
# Quagmire / Vigenere family with arbitrary plaintext/cipher alphabets
def quag_dec(c,key,PA=A,CA=A,indA=None):
    """Kryptos-style Vigenere tableau: row for key letter k is CA shifted so it starts at k (indicator in CA).
    Decrypt: find row starting with key letter; plaintext = PA[pos of c in row]."""
    out=[]
    for i,ch in enumerate(c):
        k=key[i%len(key)]
        sh=CA.index(k)
        out.append(PA[(CA.index(ch)-sh)%26])
    return ''.join(out)
def quag_enc(p,key,PA=A,CA=A):
    out=[]
    for i,ch in enumerate(p):
        k=key[i%len(key)]
        sh=CA.index(k)
        out.append(CA[(PA.index(ch)+sh)%26])
    return ''.join(out)
