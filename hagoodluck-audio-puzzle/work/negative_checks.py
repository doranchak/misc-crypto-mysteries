# Quick negative checks requested for audio puzzles: DTMF (Goertzel), tonal FSK/Morse (spectral peaks),
# LSB plane structure, and file-level extras (chunks, trailing bytes).
import sys, numpy as np, struct
from scipy.io import wavfile
fn = sys.argv[1]
data = open(fn, 'rb').read()
print('file size', len(data))
i = 12
while i < len(data):
    cid = data[i:i+4]; sz = struct.unpack('<I', data[i+4:i+8])[0]
    print('chunk', cid, sz, data[i+8:i+8+min(sz, 64)] if cid != b'data' else '')
    i += 8 + sz + (sz & 1)
print('trailing bytes after last chunk:', len(data) - i)
sr, x = wavfile.read(fn); x = x.astype(float)
m = x.mean(1)
# DTMF: Goertzel energy of the 8 DTMF tones in 50 ms frames vs total energy
tones = [697, 770, 852, 941, 1209, 1336, 1477, 1633]
N = int(0.05*sr)
best = 0
for k in range(0, len(m) - N, N):
    f = m[k:k+N] - m[k:k+N].mean()
    tot = (f**2).sum() + 1e-9
    spec = np.abs(np.fft.rfft(f * np.hanning(N)))**2
    freqs = np.fft.rfftfreq(N, 1/sr)
    e = [spec[np.argmin(abs(freqs - t))] for t in tones]
    frac = sorted(e)[-2:]
    best = max(best, sum(frac) / (spec.sum() + 1e-9))
print('max fraction of frame power in the two strongest DTMF bins:', round(best, 4))
# spectral peaks of the whole file after the overlay: fundamental of the comb
seg = m[21098:]
spec = np.abs(np.fft.rfft(seg - seg.mean()))
freqs = np.fft.rfftfreq(len(seg), 1/sr)
top = np.argsort(spec[(freqs > 20)])[::-1][:8]
ff = freqs[freqs > 20][top]
print('strongest spectral lines (Hz):', np.round(np.sort(ff), 2).tolist(), ' row rate 44100/400 =', 44100/400)
# LSB plane: fraction of ones and lag-1 correlation, also folded by the 400-sample row stride
lsb = (x[21098:].astype(int) & 1)
print('LSB ones fraction L/R', lsb.mean(0).round(4), 'lag-1 corr L', np.corrcoef(lsb[:-1,0], lsb[1:,0])[0,1].round(4))
fold = lsb[: (len(lsb)//400)*400, 0].reshape(-1, 400).mean(0)
print('LSB folded by 400: min/max column mean', fold.min().round(3), fold.max().round(3))
