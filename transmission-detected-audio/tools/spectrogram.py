"""Spectrogram of one transmission WAV, drawn the same way as img/spectrogram.jpg (0-15 kHz, 1562x420, magma).

Usage: python3 tools/spectrogram.py transmission-1.3.wav img/spectrogram-1.3.jpg
Needs numpy, matplotlib (for the colour map) and Pillow.
"""
import sys
import wave

import numpy as np
from matplotlib import colormaps
from PIL import Image

SR = 44100


def rd(p):
    w = wave.open(p)
    assert w.getframerate() == SR and w.getsampwidth() == 2 and w.getnchannels() == 1
    return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64)


def stft_db(x, n=2048, hop=256):
    win = np.hanning(n)
    frames = np.lib.stride_tricks.sliding_window_view(x, n)[::hop] * win
    S = np.abs(np.fft.rfft(frames, axis=1)) ** 2
    return 10 * np.log10(S + 1e-6)


def save_spec(x, path, fmax=15000, width=1562, height=420, floor_db=85, n=2048, hop=256):
    D = stft_db(x, n, hop)
    f = np.fft.rfftfreq(n, 1 / SR)
    D = D[:, f <= fmax]
    D = np.clip((D - (D.max() - floor_db)) / floor_db, 0, 1)
    rgb = (colormaps["magma"](D.T[::-1])[:, :, :3] * 255).astype(np.uint8)
    img = Image.fromarray(rgb).resize((width, height), Image.LANCZOS)
    if path.lower().endswith((".jpg", ".jpeg")):
        img.save(path, quality=85, optimize=True)
    else:
        img.save(path, optimize=True)


if __name__ == "__main__":
    save_spec(rd(sys.argv[1]), sys.argv[2])
    print("wrote", sys.argv[2])
