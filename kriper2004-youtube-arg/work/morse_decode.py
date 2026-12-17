"""Decode the Morse tone in the original audio (3-9 s): find the strongest tone, envelope, threshold, run lengths."""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt
path, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
sr, x = wavfile.read(path); x = x.astype(np.float64)
seg = x[int(t0*sr):int(t1*sr)]
F = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))); fr = np.fft.rfftfreq(len(seg), 1/sr)
f0 = fr[np.argmax(F[fr > 200]) + np.sum(fr <= 200)]
print('tone Hz', round(f0, 1))
sos = butter(4, [f0-60, f0+60], btype='band', fs=sr, output='sos')
y = np.abs(sosfiltfilt(sos, seg))
win = int(sr*0.005); env = np.convolve(y, np.ones(win)/win, mode='same')
thr = 0.5*np.percentile(env, 99)
on = env > thr
runs = []; cur = on[0]; n = 0
for v in on:
    if v == cur: n += 1
    else: runs.append((cur, n/sr)); cur = v; n = 1
runs.append((cur, n/sr))
for v, d in runs: print('ON ' if v else 'off', round(d*1000))
