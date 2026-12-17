"""High-frequency-resolution spectrogram crop: spectro_zoom.py audio.wav t0 t1 fmin fmax nperseg out.png"""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import spectrogram
from PIL import Image
path, t0, t1, fmin, fmax, nper, out = sys.argv[1], *map(float, sys.argv[2:6]), int(sys.argv[6]), sys.argv[7]
sr, x = wavfile.read(path); x = x.astype(np.float32)
if x.ndim > 1: x = x.mean(1)
seg = x[int(t0*sr):int(t1*sr)]
hop = max(1, nper // 16)
f, t, S = spectrogram(seg, fs=sr, nperseg=nper, noverlap=nper-hop, mode='magnitude')
S = 20*np.log10(S + 1e-6)
m = (f >= fmin) & (f <= fmax); S = S[m]
lo, hi = np.percentile(S, 40), np.percentile(S, 99.7)
img = (255*np.clip((S-lo)/(hi-lo), 0, 1)[::-1]).astype(np.uint8)
Image.fromarray(img).resize((900, 500)).save(out)
print(S.shape, f[m][0], f[m][-1])
