import sys, numpy as np
from scipy.io import wavfile
from scipy import signal
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fn, out = sys.argv[1], sys.argv[2]
t0 = float(sys.argv[3]) if len(sys.argv)>3 else 0
t1 = float(sys.argv[4]) if len(sys.argv)>4 else None
fmax = float(sys.argv[5]) if len(sys.argv)>5 else 22050
nper = int(sys.argv[6]) if len(sys.argv)>6 else 2048
chan = sys.argv[7] if len(sys.argv)>7 else 'L'
sr, x = wavfile.read(fn)
x = x.astype(float)
if chan=='L': y = x[:,0]
elif chan=='R': y = x[:,1]
elif chan=='D': y = x[:,0]-x[:,1]
else: y = x.mean(1)
i0 = int(t0*sr); i1 = int(t1*sr) if t1 else len(y)
y = y[i0:i1]
f, t, S = signal.spectrogram(y, sr, nperseg=nper, noverlap=nper*7//8, window='hann')
S = 10*np.log10(S+1e-6)
m = f<=fmax
fig, ax = plt.subplots(figsize=(18,7))
vmax = S[m].max(); 
ax.pcolormesh(t+t0, f[m], S[m], shading='auto', cmap='magma', vmin=vmax-80, vmax=vmax)
ax.set_xlabel('time (s)'); ax.set_ylabel('Hz'); ax.set_title(f'{fn.split("/")[-1]} chan={chan} nperseg={nper}')
plt.tight_layout(); plt.savefig(out, dpi=80)
