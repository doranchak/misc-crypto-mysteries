import sys, numpy as np, wave, cv2
from scipy import signal
def render(fn,out,t0,t1,f0,f1,nper=1024,hop=64,W=1600,H=500,pct=55,inv=True):
    w=wave.open(fn); sr=w.getframerate(); ch=w.getnchannels()
    x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)
    if ch>1: x=x.reshape(-1,ch).mean(1)
    x=x[int(t0*sr):int(t1*sr)]
    f,t,Z=signal.stft(x,fs=sr,nperseg=nper,noverlap=nper-hop)
    sel=(f>=f0)&(f<=f1)
    A=20*np.log10(np.abs(Z[sel])+1e-3)[::-1]
    lo,hi=np.percentile(A,pct),np.percentile(A,99.8)
    img=np.clip((A-lo)/(hi-lo)*255,0,255).astype(np.uint8)
    img=cv2.resize(img,(W,H),interpolation=cv2.INTER_AREA)
    cv2.imwrite(out,255-img if inv else img)
if __name__=='__main__':
    a=sys.argv
    render(a[1],a[2],float(a[3]),float(a[4]),float(a[5]),float(a[6]),*(int(v) for v in a[7:9]))
