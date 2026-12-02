"""If c = p + k (mod 10) with key k independent of plaintext p, then for every frequency (f,g) on Z10xZ10
|FT(bigram dist of c)(f,g)| = |FT(p)(f,g)| * |FT(k)(f,g)| <= |FT(p)(f,g)|.
So a coefficient where Arcturus exceeds an encoding's own coefficient rules out that encoding under ANY independent additive key."""
import json, sys, numpy as np
sys.path.insert(0,'.')
import plants
from plants import a1z26, checkerboard, ascii3, t9, morbit, homophonic100, nihilist, letters, text
def ft2(d):
    a=np.array([int(c) for c in d]); P=np.zeros((10,10)); np.add.at(P,(a[:-1],a[1:]),1); P/=P.sum()
    return np.abs(np.fft.fft2(P))
crimo=json.load(open('corrected.json'))['digits']
FC=ft2(crimo)
# sampling noise of Arcturus coefficients: from shuffles of a same-size iid stream (~1/sqrt(n))
noise=1/np.sqrt(len(crimo))
enc={'A1Z26 (2-digit)':a1z26(letters[:60000]),'Straddling checkerboard':checkerboard(letters[:60000]),
     'ASCII decimal':ascii3(text[:40000]),'T9 keypad':t9(text[:60000]),'Morbit':morbit(text[:30000]),
     'Polybius coordinates (Nihilist base)':nihilist(letters[:60000],key='A'),
     'Homophonic 100 codes':homophonic100(letters[:60000])}
out={}
for name,d in enc.items():
    FP=ft2(d)
    excess=FC-FP; excess[0,0]=-1
    k=np.unravel_index(np.argmax(excess),excess.shape)
    out[name]={'max_excess':float(excess[k]),'at':[int(k[0]),int(k[1])],'arcturus':float(FC[k]),'encoding':float(FP[k]),
               'n_coeffs_exceeding_5sigma':int((excess>5*noise).sum())}
    print(f"{name:38s} max(|Arcturus|-|plain|)={excess[k]:+.4f} at {k}  (Arcturus {FC[k]:.4f} vs plain {FP[k]:.4f}); coeffs >5σ above: {(excess>5*noise).sum()}")
print('noise ~', round(noise,4))
json.dump(out,open('additive_bound.json','w'),indent=1)
