"""Signal 3 (r5t9k2w6x1p4.wav): 52 s, 16-bit mono, 32 kHz.
- melody: two runs of five struck notes B A D G E over a C-G-E drone -> key BADGE
- spectrogram: text drawn with 57 tones (8.25-14.8 kHz band plus a descender band), time-reversed
  -> XAOTYU TUUQCOQK JKOUJ -> Vigenere BADGE -> WALNUT TROMBONE FJORD
Writes results/signal3_*.txt, results/signal3_notes.json and figures in img/.
Run with /opt/homebrew/bin/python3.11 (numpy + PIL).
"""
import os, json, wave, struct, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WAV = os.path.join(ROOT, "signal3", "r5t9k2w6x1p4.wav")
log = []

raw = open(WAV, "rb").read()
p, chunks = 12, []
while p + 8 <= len(raw):
    cid, n = raw[p:p + 4].decode("latin1"), struct.unpack("<I", raw[p + 4:p + 8])[0]
    chunks.append((cid, n, p)); p += 8 + n + (n & 1)
log.append(f"{os.path.basename(WAV)}: {len(raw)} bytes; RIFF chunks " + ", ".join(f"{c}({n})" for c, n, _ in chunks))
c2 = [c for c in chunks if c[0] == "C2PA"]
if c2:
    _, n, off = c2[0]
    blob = raw[off + 8:off + 8 + n]
    strs = [s.decode() for s in re.findall(rb"[\x20-\x7e]{6,}", blob)]
    keep = [s for s in strs if any(k in s for k in ("anthropic", "Anthropic", "Claude", "softwareAgent", "c2pa.opened"))]
    log.append("C2PA manifest strings: " + " | ".join(keep[:8]))

w = wave.open(WAV)
sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(float)
log.append(f"audio: {sr} Hz, {w.getsampwidth()*8}-bit, {w.getnchannels()} channel, {len(x)/sr:.2f} s, peak {int(np.abs(x).max())}")

NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
def note_name(f):
    m = 69 + 12 * np.log2(f / 440); r = int(round(m)); return f"{NAMES[r % 12]}{r // 12 - 1}", m - r

# ---- melody: energy in 300-1500 Hz (above the drone, below the text) ----
def band_energy(sig, lo, hi, N=1024, H=160):
    fr = np.array([sig[i:i + N] * np.hanning(N) for i in range(0, len(sig) - N, H)])
    S = np.abs(np.fft.rfft(fr, axis=1)); f = np.fft.rfftfreq(N, 1 / sr)
    return S[:, (f >= lo) & (f < hi)], f[(f >= lo) & (f < hi)], H
S, fb, H = band_energy(x, 300, 1500)
env = S.sum(1); thr = 0.25 * env.max()
onsets = [i for i in range(1, len(env)) if env[i] > thr and env[i - 1] <= thr]
notes = []
for i in onsets:
    s = i * H + int(0.05 * sr); seg = x[s:s + int(0.8 * sr)]
    F = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))); f = np.fft.rfftfreq(len(seg), 1 / sr)
    m = (f >= 300) & (f < 1500); f0 = f[m][np.argmax(F[m])]
    nm, cents = note_name(f0)
    # note end: band energy falls below 10% of its peak
    j = i
    while j < len(env) and env[j] > 0.1 * env[i:i + 20].max(): j += 1
    notes.append({"t": round(i * H / sr, 3), "end": round(j * H / sr, 3), "f": round(float(f0), 1), "note": nm, "cents": round(float(cents) * 100)})
log.append("struck notes: " + ", ".join(f"{n['t']:.2f}s {n['note']} ({n['f']} Hz)" for n in notes))
letters = "".join(n["note"][0] for n in notes)
log.append(f"note letters: {letters}  -> repeated unit {letters[:5]}" + (" (twice)" if letters[:5] == letters[5:10] else ""))
key = letters[:5]

# drone: strongest partials below 300 Hz in the quiet middle of the noise section
seg = x[int(26 * sr):int(27 * sr)]
F = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))); f = np.fft.rfftfreq(len(seg), 1 / sr)
m = (f > 40) & (f < 300)
pk = [k for k in range(1, len(F) - 1) if m[k] and F[k] > F[k - 1] and F[k] >= F[k + 1] and F[k] > 0.3 * F[m].max()]
log.append("drone partials: " + ", ".join(f"{f[k]:.0f} Hz {note_name(f[k])[0]}" for k in pk))

# ---- spectrogram text ----
step = (14797 - 8250) / 47
ks = np.arange(-12, 52)
freqs = 8250 + ks * step
t0, t1 = 21.5, 33.5
seg = x[int(t0 * sr):int(t1 * sr)]
N, Ht = 1024, 64
fr = np.array([seg[i:i + N] * np.hanning(N) for i in range(0, len(seg) - N, Ht)])
E = np.abs(fr @ np.exp(-2j * np.pi * np.outer(np.arange(N), freqs) / sr))
on = E > np.percentile(E, 60) * 2.5
rowact = on.mean(0)
active = np.nonzero(rowact > 0.005)[0]
log.append(f"text tones: {len(active)} active of {len(freqs)} probed, {freqs[active[0]]:.0f}-{freqs[active[-1]]:.0f} Hz, spacing {step:.1f} Hz "
           f"(= {len(active)//3} font rows x 3 tones)")
tact = np.nonzero(on[:, active].any(1))[0]
log.append(f"text time span: {t0 + tact[0]*Ht/sr:.2f}-{t0 + tact[-1]*Ht/sr:.2f} s")
# font rows = groups of 3 tones; bitmap = mean of the group, thresholded
grp = active[: len(active) // 3 * 3].reshape(-1, 3)
R = np.array([E[:, g].mean(1) for g in grp]).T          # frames x font rows (low->high)
bit = (R > np.percentile(E, 60) * 2.5).astype(np.uint8)
bm = bit[tact[0]:tact[-1] + 1].T[::-1]                  # rows top=high freq, columns = time
# reading direction: the text is mirrored in time
img = Image.fromarray((bm * 255).astype(np.uint8))
img_m = ImageOps.mirror(img)
# display proportions: each font row 6 px tall, time compressed 6:1 (2 ms frames -> 12 ms per px)
cols = int(round(img.size[0] / 6))
for im, name in [(img, "as_recorded"), (img_m, "mirrored")]:
    small = im.resize((cols, im.size[1]), Image.BOX).point(lambda v: 255 if v > 100 else 0)
    big = small.resize((cols, im.size[1] * 6), Image.NEAREST)
    framed = Image.new("L", (cols + 24, big.size[1] + 24), 0); framed.paste(big, (12, 12))
    framed.save(os.path.join(ROOT, "img", f"signal3_text_{name}.png"), optimize=True)
CT = "XAOTYU TUUQCOQK JKOUJ"      # read from img/signal3_text_mirrored.png
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
pt, i = [], 0
for ch in CT:
    if ch.isalpha():
        pt.append(A[(A.index(ch) - A.index(key[i % len(key)])) % 26]); i += 1
    else:
        pt.append(ch)
pt = "".join(pt)
log.append(f"spectrogram text (time-reversed reading): {CT}")
log.append(f"Vigenere key {key}: {pt}")

# ---- other checks ----
lsb = (x.astype(int) & 1)
best = max(np.mean((lambda q: (q >= 32) & (q < 127))(np.packbits(lsb[o:o + (len(lsb) - o) // 8 * 8], bitorder=bo)))
           for o in range(8) for bo in ("big", "little"))
log.append(f"sample LSB: ones {lsb.mean():.4f}; read as bytes, best printable fraction {best:.3f} (random ~0.37)")
# what else sounds: 1 s RMS profile of the drone band (<300 Hz) after the text
Sd, fd, Hd = band_energy(x, 40, 300)
ed = Sd.sum(1); tt = np.arange(len(ed)) * Hd / sr
prof = [f"{int(t)}s:{ed[(tt >= t) & (tt < t + 1)].mean() / ed.max():.2f}" for t in range(33, 52, 2)]
log.append("drone level after the text (fraction of max): " + " ".join(prof))

open(os.path.join(ROOT, "results", "signal3_decode.txt"), "w").write("\n".join(log) + "\n")
json.dump({"notes": notes, "key": key, "ct": CT, "pt": pt}, open(os.path.join(ROOT, "results", "signal3_notes.json"), "w"), indent=1)
print("\n".join(log))

# ---- annotated full spectrogram 0-16 kHz ----
N, Hs = 2048, 256
fr = np.array([x[i:i + N] * np.hanning(N) for i in range(0, len(x) - N, Hs)])
Sp = np.abs(np.fft.rfft(fr, axis=1)).T[::-1]
L = 20 * np.log10(Sp + 1e-3); lo, hi = np.percentile(L, 20), np.percentile(L, 99.9)
sp = Image.fromarray((np.clip((L - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)).resize((1500, 520), Image.BILINEAR).convert("RGB")
left, top, bottom = 60, 14, 46
cv = Image.new("RGB", (1500 + left + 10, 520 + top + bottom), (12, 12, 12)); cv.paste(sp, (left, top))
d = ImageDraw.Draw(cv)
try:
    font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 13)
except OSError:
    font = ImageFont.load_default()
dur = len(x) / sr
tx = lambda s: left + 1500 * s / dur
fy = lambda f: top + 520 * (1 - f / (sr / 2))
for kHz in range(0, 17, 2):
    d.line([(left - 5, fy(kHz * 1000)), (left, fy(kHz * 1000))], fill=(200, 200, 200)); d.text((6, fy(kHz * 1000) - 7), f"{kHz}k", fill=(200, 200, 200), font=font)
for s in range(0, 53, 4):
    d.line([(tx(s), top + 520), (tx(s), top + 525)], fill=(200, 200, 200)); d.text((tx(s) - 8, top + 528), f"{s}s", fill=(200, 200, 200), font=font)
for n in notes:
    d.text((tx(n["t"]) + 2, fy(1400)), n["note"][0], fill=(255, 205, 40), font=font)
d.rectangle([tx(21.9), fy(14950), tx(33.1), fy(7700)], outline=(255, 205, 40))
d.text((tx(21.9), fy(15700)), "text band (reads right-to-left)", fill=(255, 205, 40), font=font)
d.text((left, top + 528 + 16), "0-16 kHz; yellow letters = struck notes; low lines = C-G-E drone", fill=(150, 150, 150), font=font)
cv.save(os.path.join(ROOT, "img", "signal3_spectrogram.jpg"), quality=85)
