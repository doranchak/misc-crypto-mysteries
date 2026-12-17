# Tests prompted by the author's private reply "Snake for lotus butterfly" (2026-12-16).
# 1) SNAKE / LOTUS / BUTTERFLY (and combinations) as Vigenere, Beaufort and variant keys on every ciphertext in the E381 chain.
# 2) "Snake" (boustrophedon) and other reading orders of the 121x121 QR module grid, raw and with the mask removed, as bits -> ASCII.
# 3) The reply under the gate's own operations is in key_ops (printed briefly).
# Usage: python3 work/reply_tests.py   (run from observer-e381-seek-first-gate/)
import json, itertools, numpy as np
A='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
EN=set('THE AND FOR ARE KEY GATE SEAL NEXT SEEK FIND LOOK SNAKE LOTUS BUTTERFLY COCOON MIRROR MORSE THREE TRUTH PRIME HIDDEN'.split())
def vig(ct,key,mode):
    out=[];j=0
    for c in ct:
        if c not in A: out.append(c); continue
        k=A.index(key[j%len(key)]); x=A.index(c); j+=1
        out.append(A[(x-k)%26] if mode=='vig' else A[(k-x)%26] if mode=='beau' else A[(x+k)%26])
    return ''.join(out)
cts={'lock I (Atbash text)':'GSV UIRHG PVB RH NRIILI','lock IV (shift text)':'UIF LFZ JT UISFF',
     'title ATSSDQEKX':'ATSSDQEKX','entry 002 KRDWRO':'KRDWRO','lock III as letters':'MORSE',
     'answers concatenated':'MIRRORMORSETHREE'}
keys=['SNAKE','LOTUS','BUTTERFLY','LOTUSBUTTERFLY','SNAKELOTUSBUTTERFLY','SNAKEFORLOTUSBUTTERFLY','EKANS','SUTOL']
print('== 1) keyed decryptions (all printed; flag = contains a 4+ letter word from a small list)')
for (name,ct),k,mode in itertools.product(cts.items(),keys,('vig','beau','var')):
    pt=vig(ct.upper(),k,mode)
    flag='*' if any(w in pt.replace(' ','') for w in EN if len(w)>=4) else ' '
    print(f'{flag} {name:22s} {k:22s} {mode:4s} {pt}')
print()
print('== 2) QR module grid read in snake / other orders')
g=np.array(json.load(open('results/grid.json'))['grid'],dtype=np.uint8); n=g.shape[0]
i,j=np.indices(g.shape); mask3=((i+j)%3==0).astype(np.uint8)
def as_text(bits):
    for inv in (0,1):
        b=bits^inv
        by=np.packbits(b[:len(b)//8*8])
        pr=np.mean((by>=32)&(by<127))
        run=best=0
        for x in by:
            run=run+1 if 32<=x<127 else 0; best=max(best,run)
        yield inv,pr,best,bytes(by[:24])
for gname,G in (('raw',g),('unmasked (mask 3)',g^mask3)):
    orders={'rows':G.ravel(),'snake rows':np.concatenate([r if k%2==0 else r[::-1] for k,r in enumerate(G)]),
            'cols':G.T.ravel(),'snake cols':np.concatenate([r if k%2==0 else r[::-1] for k,r in enumerate(G.T)])}
    for oname,bits in orders.items():
        for inv,pr,best,head in as_text(bits):
            print(f'{gname:18s} {oname:10s} invert={inv} printable={pr:.3f} longest printable run={best:2d} head={head!r}')
