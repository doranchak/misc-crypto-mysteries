"""Render spectrogram segments of the original Russian audio track (numpy/scipy/PIL).
usage: spectrogram.py audio.wav t0 t1 fmax out.png [width]"""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import spectrogram
from PIL import Image
path, t0, t1, fmax, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
W = int(sys.argv[6]) if len(sys.argv) > 6 else 1600
sr, x = wavfile.read(path)
x = x.astype(np.float32)
if x.ndim > 1: x = x.mean(1)
seg = x[int(t0*sr):int(t1*sr)]
nper = 1024
hop = max(1, int(len(seg) / W))
f, t, S = spectrogram(seg, fs=sr, nperseg=nper, noverlap=max(0, nper-hop), mode='magnitude')
S = 20*np.log10(S + 1e-6)
S = S[f <= fmax]
lo, hi = np.percentile(S, 50), np.percentile(S, 99.8)
img = np.clip((S - lo) / (hi - lo), 0, 1)
img = (255 * img[::-1]).astype(np.uint8)
im = Image.fromarray(img).resize((W, 600))
im.save(out)
print(sr, len(seg)/sr, S.shape)
