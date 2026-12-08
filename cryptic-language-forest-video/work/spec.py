import sys, numpy as np
from scipy.io import wavfile
from scipy import signal
from PIL import Image
fn, out = sys.argv[1], sys.argv[2]
t0 = float(sys.argv[3]) if len(sys.argv)>3 else 0
t1 = float(sys.argv[4]) if len(sys.argv)>4 else None
fmax = float(sys.argv[5]) if len(sys.argv)>5 else 24000
nper = int(sys.argv[6]) if len(sys.argv)>6 else 2048
sr, x = wavfile.read(fn)
x = x.astype(float)
if x.ndim>1: x = x.mean(1)
a = int(t0*sr); b = int(t1*sr) if t1 else len(x)
x = x[a:b]
f, t, S = signal.spectrogram(x, sr, nperseg=nper, noverlap=nper*3//4)
S = 10*np.log10(S+1e-10)
S = S[f<=fmax]
lo, hi = np.percentile(S, 5), np.percentile(S, 99.9)
img = np.clip((S-lo)/(hi-lo),0,1)
img = (255*img[::-1]).astype(np.uint8)
im = Image.fromarray(img)
W = min(4000, img.shape[1])
im = im.resize((W, min(1000,img.shape[0]*2)))
im.save(out)
print(sr, len(x)/sr, img.shape)
