import sys, numpy as np
from scipy.io import wavfile
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fn, out, t0, t1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
sr, x = wavfile.read(fn)
i0, i1 = int(t0*sr), int(t1*sr)
fig, axs = plt.subplots(2,1,figsize=(18,7),sharex=True)
tt = np.arange(i0,i1)/sr
axs[0].plot(tt, x[i0:i1,0], lw=0.6); axs[0].set_title('L')
axs[1].plot(tt, x[i0:i1,1], lw=0.6, color='C1'); axs[1].set_title('R')
if i1-i0 < 3000:
    axs[0].plot(tt, x[i0:i1,0], '.', ms=2)
plt.tight_layout(); plt.savefig(out, dpi=80)
