"""Render the low-frequency 'drawn digit' after each voice line as a smoothed spectrogram tile sheet.
usage: spectro_digits.py audio48.wav out.png t0,t1 [t0,t1 ...]"""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import spectrogram
from scipy.ndimage import gaussian_filter
from PIL import Image, ImageDraw
path, out = sys.argv[1], sys.argv[2]
wins = [tuple(map(float, a.split(','))) for a in sys.argv[3:]]
sr, x = wavfile.read(path); x = x.astype(np.float32)
if x.ndim > 1: x = x.mean(1)
tiles = []
for t0, t1 in wins:
    seg = x[int(t0*sr):int(t1*sr)]
    f, t, S = spectrogram(seg, fs=sr, nperseg=2048, noverlap=2048-256, mode='magnitude')
    m = (f >= 100) & (f <= 1100)
    S = 20*np.log10(S[m] + 1e-6)
    S = gaussian_filter(S, (1.0, 2.0))
    lo, hi = np.percentile(S, 55), np.percentile(S, 99.5)
    img = (255*np.clip((S-lo)/(hi-lo), 0, 1)[::-1]).astype(np.uint8)
    im = Image.fromarray(img).resize((360, 240)).convert('RGB')
    ImageDraw.Draw(im).text((4, 4), f'{t0:.1f}-{t1:.1f}s', fill=(255, 80, 80))
    tiles.append(im)
cols = 4; rows = (len(tiles)+cols-1)//cols
sheet = Image.new('RGB', (cols*364, rows*244), 'gray')
for i, im in enumerate(tiles): sheet.paste(im, ((i % cols)*364, (i//cols)*244))
sheet.save(out)
