"""Interpolated (Witten-Bell-like add-1 backoff) 4-gram log-prob table over the 81 PANUL symbols.
Usage: build_lm81.py TRAIN.txt OUT.f32   (TRAIN = Gutenberg text, whitespace collapsed, non-PANUL chars dropped)"""
import sys,numpy as np
AL="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,;:'\"?!-()#$%@&[]"
K=81
lut=np.full(256,255,np.uint8)
for i,ch in enumerate(AL): lut[ord(ch)]=i
s=open(sys.argv[1],'rb').read()
a=lut[np.frombuffer(s,np.uint8)]; a=a[a<255].astype(np.int64)
print('chars',len(a))
c1=np.bincount(a,minlength=K).astype(np.float64)
c2=np.bincount(a[:-1]*K+a[1:],minlength=K**2).astype(np.float64).reshape(K,K)
c3=np.bincount((a[:-2]*K+a[1:-1])*K+a[2:],minlength=K**3).astype(np.float64).reshape(K,K,K)
c4=np.bincount(((a[:-3]*K+a[1:-2])*K+a[2:-1])*K+a[3:],minlength=K**4).astype(np.float32).reshape(K,K,K,K)
p1=(c1+1)/(c1.sum()+K)
p2=(c2+2*p1[None,:])/(c2.sum(1,keepdims=True)+2)
p3=(c3+2*p2[None,:,:])/(c3.sum(2,keepdims=True)+2)
del c3
p4=(c4+2*p3[None,:,:,:].astype(np.float32))/(c4.sum(3,keepdims=True)+2)
np.log(p4).astype(np.float32).tofile(sys.argv[2])
print('done')
