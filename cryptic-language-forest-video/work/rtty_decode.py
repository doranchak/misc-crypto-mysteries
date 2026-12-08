"""RTTY (ITA2 Baudot, 45.45 baud, 1.5 stop bits) decoder for the video soundtrack.
usage: python rtty_decode.py audio.wav [t0 t1] [--mark-high|--mark-low] [--reverse]"""
import sys, numpy as np
from scipy.io import wavfile
from scipy import signal

LTRS = "\x00E\nA SIU\rDRJNFCKTZLWHYPQOBG\x0eMXV\x0f"
FIGS = "\x003\n- \x0787\r$4',!:(5\")2#6019?&\x0e./;\x0f"
# index 27 = FIGS shift (11011), 31 = LTRS shift (11111)

def demod(x, sr, fm, fs, bw=60):
    def env(f0):
        b, a = signal.butter(4, [f0-bw, f0+bw], btype='band', fs=sr)
        return np.abs(signal.hilbert(signal.filtfilt(b, a, x)))
    m, s = env(fm), env(fs)
    b, a = signal.butter(3, 100, fs=sr)
    return signal.filtfilt(b, a, m) - signal.filtfilt(b, a, s)

def uart(d, sr, baud=45.45, stop=1.5):
    """d>0 = mark (1). returns list of (time, code)"""
    bit = sr / baud
    i, out, n = 0, [], len(d)
    while i < n - int(7.5*bit):
        # wait for mark->space transition (start bit)
        if d[i] > 0 or (i > 0 and d[i-1] <= 0):
            i += 1; continue
        mid = i + bit/2
        if d[int(mid)] > 0:            # false start
            i += 1; continue
        code = 0
        for k in range(5):
            if d[int(mid + (k+1)*bit)] > 0:
                code |= 1 << k          # LSB first
        stopok = d[int(mid + 6*bit)] > 0
        out.append((i/sr, code, stopok))
        i = int(mid + 6*bit)            # resume in the stop bit
    return out

def baudot(codes):
    shift, s = LTRS, ""
    for c in codes:
        if c == 31: shift = LTRS; continue
        if c == 27: shift = FIGS; continue
        s += shift[c]
    return s

if __name__ == "__main__":
    a = sys.argv[1:]
    fn = a[0]
    sr, x = wavfile.read(fn); x = x.astype(float)
    if x.ndim > 1: x = x.mean(1)
    nums = [float(v) for v in a[1:] if v[0].isdigit()]
    if len(nums) == 2: x = x[int(nums[0]*sr):int(nums[1]*sr)]
    if '--reverse' in a: x = x[::-1]
    hi, lo = 1790.0, 1608.0
    fm, fs = (hi, lo) if '--mark-high' in a else (lo, hi)
    d = demod(x, sr, fm, fs)
    res = uart(d, sr)
    print(len(res), 'chars, stop-bit ok:', sum(r[2] for r in res))
    print(repr(baudot([r[1] for r in res])))
