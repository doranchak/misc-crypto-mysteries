"""Signal 1 (a7k2m9x4q1w8.txt): headerless unsigned 8-bit mono PCM at 8 kHz
carrying 35 DTMF key presses.  Decodes them with Goertzel filters, writes the
tone table, a labelled spectrogram, a WAV copy for the page's player, and the
tone timings as JSON for the keypad visualizer.

Run with /opt/homebrew/bin/python3.11 (numpy + PIL).
"""
import os, json, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RAW = os.path.join(ROOT, "signal1", "a7k2m9x4q1w8.txt")
SR = 8000
LOW, HIGH = [697, 770, 852, 941], [1209, 1336, 1477, 1633]
KEYS = ["123A", "456B", "789C", "*0#D"]

u8 = np.fromfile(RAW, dtype=np.uint8)
x = u8.astype(float) - 128
log = [f"{os.path.basename(RAW)}: {len(u8)} bytes = {len(u8)/SR:.2f} s of 8-bit unsigned mono PCM at {SR} Hz (no header)"]

# --- WAV copy (same samples, 44-byte header) ---
with wave.open(os.path.join(ROOT, "signal1", "signal1.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(1); w.setframerate(SR); w.writeframes(u8.tobytes())

# --- segment by RMS in 10 ms blocks ---
B = SR // 100
nb = len(x) // B
rms = np.sqrt((x[:nb * B].reshape(nb, B) ** 2).mean(1))
on = rms > 10
segs, i = [], 0
while i < nb:
    if on[i]:
        j = i
        while j < nb and on[j]:
            j += 1
        segs.append((i * B, j * B)); i = j
    else:
        i += 1

def goertzel(sig, f):
    n = np.arange(len(sig))
    return abs(np.sum(sig * np.exp(-2j * np.pi * f * n / SR)))

noise = np.concatenate([x[:segs[0][0] - B], x[segs[-1][1] + B:]])
log.append(f"noise floor outside the tones: mean {noise.mean():.2f}, std {noise.std():.2f}")
tones, keys = [], []
for s, t in segs:
    core = x[s + 2 * B:t - 2 * B]
    lp = [goertzel(core, f) for f in LOW]; hp = [goertzel(core, f) for f in HIGH]
    li, hi = int(np.argmax(lp)), int(np.argmax(hp))
    k = KEYS[li][hi]
    keys.append(k)
    tones.append({"start": s / SR, "end": t / SR, "key": k, "low": LOW[li], "high": HIGH[hi],
                  "lowRatio": round(sorted(lp)[-2] / max(lp), 3), "highRatio": round(sorted(hp)[-2] / max(hp), 3)})
digits = "".join(keys)
words = digits.split("#")
text = " ".join("".join(chr(int(c)) for c in w.split("*")) for w in words)
durs = [t["end"] - t["start"] for t in tones]
gaps = [b["start"] - a["end"] for a, b in zip(tones, tones[1:])]
log.append(f"{len(tones)} tones; length {min(durs)*1000:.0f}-{max(durs)*1000:.0f} ms, gaps {min(gaps)*1000:.0f}-{max(gaps)*1000:.0f} ms; "
           f"first at {tones[0]['start']:.2f} s, last ends {tones[-1]['end']:.2f} s")
log.append(f"worst runner-up/peak ratio: low group {max(t['lowRatio'] for t in tones)}, high group {max(t['highRatio'] for t in tones)}")
log.append(f"keys: {digits}")
log.append("'*' separates numbers, '#' separates words: " + " | ".join(" ".join(w.split('*')) for w in words))
log.append(f"decimal ASCII -> {text}")

# low bit planes: any ASCII?
for plane in (0, 1):
    bits = (u8 >> plane) & 1
    best = max(np.mean((lambda b: (b >= 32) & (b < 127))(np.packbits(bits[o:o + (len(bits) - o) // 8 * 8], bitorder=bo)))
               for o in range(8) for bo in ("big", "little"))
    log.append(f"bit plane {plane} read as bytes (8 offsets x 2 bit orders): best printable fraction {best:.3f} (random ~0.37)")

with open(os.path.join(ROOT, "results", "signal1_tones.txt"), "w") as f:
    f.write("#  start_s  end_s   key  low_Hz high_Hz  runner-up/peak(low,high)\n")
    for n, t in enumerate(tones):
        f.write(f"{n:2d} {t['start']:7.3f} {t['end']:7.3f}   {t['key']}   {t['low']:4d}  {t['high']:4d}    {t['lowRatio']:.3f} {t['highRatio']:.3f}\n")
open(os.path.join(ROOT, "results", "signal1_decode.txt"), "w").write("\n".join(log) + "\n")
json.dump({"sr": SR, "tones": tones, "digits": digits, "text": text},
          open(os.path.join(ROOT, "results", "signal1_tones.json"), "w"), indent=1)
print("\n".join(log))

# --- labelled spectrogram, 0-2000 Hz ---
N, H = 256, 40
frames = np.array([x[i:i + N] * np.hanning(N) for i in range(0, len(x) - N, H)])
S = np.abs(np.fft.rfft(frames, axis=1)).T          # bins x frames
fmax = 2000
nbins = int(fmax / (SR / N)) + 1
L = 20 * np.log10(S[:nbins] + 1e-3)
lo, hi = np.percentile(L, 5), np.percentile(L, 99.7)
img = (np.clip((L - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)[::-1]
Wpx, Hpx, left, top, bottom = 1600, 420, 70, 46, 40
spec = Image.fromarray(img).resize((Wpx, Hpx), Image.BILINEAR).convert("RGB")
canvas = Image.new("RGB", (Wpx + left + 10, Hpx + top + bottom), (12, 12, 12))
canvas.paste(spec, (left, top))
d = ImageDraw.Draw(canvas)
try:
    font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 15)
    small = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 12)
except OSError:
    font = small = ImageFont.load_default()
dur = len(x) / SR
fy = lambda f: top + Hpx * (1 - f / fmax)
tx = lambda s: left + Wpx * s / dur
for f in LOW + HIGH:
    d.line([(left - 6, fy(f)), (left, fy(f))], fill=(200, 200, 200))
    d.text((4, fy(f) - 8), f"{f}", fill=(200, 200, 200), font=small)
for t in tones:
    cx = (tx(t["start"]) + tx(t["end"])) / 2
    d.text((cx - 5, 8), t["key"], fill=(255, 205, 40), font=font)
for s in range(0, int(dur) + 1, 2):
    d.line([(tx(s), top + Hpx), (tx(s), top + Hpx + 5)], fill=(200, 200, 200))
    d.text((tx(s) - 8, top + Hpx + 8), f"{s}s", fill=(200, 200, 200), font=small)
d.text((left, top + Hpx + 22), "spectrogram 0-2000 Hz; ticks on the left = DTMF row/column frequencies; yellow = decoded key",
       fill=(150, 150, 150), font=small)
canvas.save(os.path.join(ROOT, "img", "signal1_spectrogram.jpg"), quality=85)
