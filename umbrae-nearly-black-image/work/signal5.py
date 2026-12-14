"""Signal 5 (k4w9z2t7b5q1.wav): two SSTV pictures, one per stereo channel.
  0-20 s     chord pad (G, F, Em, F), identical in both channels
  20-135.2 s an SSTV transmission played BACKWARDS: reversed, it is VIS code 44 (Martin M1)
             then 256 lines x 446.446 ms, 320 px, G-B-R scans.
             left  -> ENTRY 5 / ELE WECXY PVOIS V GGBU / QA PZEMC DHHN
             right -> QR, light modules on dark: "KEY = WORDS 3 AND 8 OF DOOR FOUR"
  Decoded forwards (as the file plays) the same lines give both pictures rotated 180 degrees.
Door four = THE FERRY LEAVES WHEN THE FOG IS THIN -> words 3, 8 = LEAVES THIN -> key LEAVESTHIN.
Vigenere (letters only, key runs on across lines) -> THE BAKER HIDES A COIN IN EVERY LOAF.
Writes img/signal5_*.png|jpg and results/signal5_decode.txt.  Run with /opt/homebrew/bin/python3.11.
"""
import os, re, wave, hashlib
import numpy as np
from PIL import Image, ImageOps
from scipy.signal import hilbert, butter, sosfiltfilt
import cv2

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "signal5", "k4w9z2t7b5q1.wav")
IMG = os.path.join(ROOT, "img"); RES = os.path.join(ROOT, "results")
raw = open(SRC, "rb").read()
log = [f"{os.path.basename(SRC)}: {len(raw)} bytes, md5 {hashlib.md5(raw).hexdigest()}"]

# ---- RIFF chunks ----
o, chunks = 12, []
while o + 8 <= len(raw):
    cid = raw[o:o + 4].decode("latin1"); n = int.from_bytes(raw[o + 4:o + 8], "little")
    chunks.append((cid, o, n)); o += 8 + n + (n & 1)
log.append("RIFF chunks: " + ", ".join(f"{c} @{p} ({n} B)" for c, p, n in chunks))
c2 = raw[[p for c, p, n in chunks if c == "C2PA"][0]:]
log.append("C2PA strings: " + " | ".join(s.decode() for s in re.findall(rb"[ -~]{20,}", c2)
                                           if b"Claude" in s or b"Anthropic" in s))

w = wave.open(SRC); sr = w.getframerate(); nf = w.getnframes()
x = np.frombuffer(w.readframes(nf), "<i2").reshape(-1, 2).astype(float)
log.append(f"{sr} Hz, {w.getnchannels()} ch, {w.getsampwidth()*8}-bit, {nf/sr:.2f} s")
same = np.all(x[:int(20 * sr), 0] == x[:int(20 * sr), 1])
log.append(f"first 20 s identical in both channels: {same}")

# ---- intro chords ----
names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
def nm(fr):
    m = int(round(69 + 12 * np.log2(fr / 440))); return names[m % 12] + str(m // 12 - 1)
chords = []
for t in range(0, 20, 5):
    seg = x[int((t + 1) * sr):int((t + 4) * sr)].mean(1); f = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
    fr = np.fft.rfftfreq(len(seg), 1 / sr); f[fr < 80] = 0; top = []
    for _ in range(3):
        k = f.argmax(); top.append(nm(fr[k])); f[max(0, k - 20):k + 20] = 0
    chords.append(f"{t}-{t+5} s: " + " ".join(sorted(top, key=lambda s: (s[-1], names.index(s[:-1])))))
log.append("intro chords: " + "; ".join(chords))

# ---- FM demodulation (instantaneous frequency) ----
sos = butter(6, [900, 2600], btype="band", fs=sr, output="sos")
def inst_freq(sig):
    a = hilbert(sosfiltfilt(sos, sig)); f = np.diff(np.unwrap(np.angle(a))) * sr / (2 * np.pi)
    k = int(sr * 0.0005); return np.convolve(f, np.ones(k) / k, "same")
START = int(20 * sr)                                 # the SSTV part starts where the intro ends
REV = [inst_freq(x[START:, c][::-1].copy()) for c in (0, 1)]    # played backwards
FWD = [inst_freq(x[START:, c]) for c in (0, 1)]                 # as the file plays

# ---- VIS header (at the start of the reversed audio, i.e. the last 0.91 s of the file) ----
def runs(f, t1):
    q = np.round(f[:int(t1 * sr)] / 100) * 100; out, st = [], 0
    for i in range(1, len(q) + 1):
        if i == len(q) or q[i] != q[st]:
            if i - st > sr * 0.003: out.append(f"{int(q[st])} Hz {1000*(i-st)/sr:.0f} ms")
            st = i
    return out
log.append("reversed audio, first 0.95 s (left): " + ", ".join(runs(REV[0], 0.95)))
VIS0 = 0.300 + 0.010 + 0.300                         # leader, break, leader -> start bit
for c in (0, 1):
    bits = [int(np.median(REV[c][int((VIS0 + 0.038 + 0.03 * i) * sr):int((VIS0 + 0.052 + 0.03 * i) * sr)]) < 1200) for i in range(8)]
    code = sum(b << i for i, b in enumerate(bits[:7]))
    log.append(f"VIS ch {'LR'[c]}: bits LSB-first {bits[:7]} parity {bits[7]} -> code {code}"
               f" ({'Martin M1' if code == 44 else '?'}; even parity {'ok' if sum(bits) % 2 == 0 else 'BAD'})")
t0 = 0.910                                           # VIS = 300+10+300+30+8*30+30 ms; first sync follows

# ---- Martin M1 line timing, checked against the sync pulses ----
SYNC, PORCH, SCAN, SEP = 0.004862, 0.000572, 0.146432, 0.000572   # seconds
T = SYNC + PORCH + 3 * (SCAN + SEP)
W, H = 320, 256
def pulses(f):
    low = f < 1350; d = np.diff(low.astype(int)); st = np.where(d == 1)[0] + 1; en = np.where(d == -1)[0] + 1
    en = en[en > st[0]]; m = min(len(st), len(en)); dur = (en[:m] - st[:m]) / sr
    return st[:m][(dur > 0.003) & (dur < 0.012)] / sr
p = pulses(REV[0]); p = p[p > t0 - 0.002]
dev = (p - t0) - np.round((p - t0) / T) * T
log.append(f"Martin M1: line = {T*1000:.3f} ms, 256 lines = {256*T:.2f} s; VIS + lines = {t0 + 256*T:.2f} s "
           f"(the SSTV part is {(len(x)-START)/sr:.2f} s); {len(p)} separate sync pulses (the first runs into the VIS stop bit), all within "
           f"{np.abs(dev).max()*1000:.2f} ms of the line grid")

def decode(f, t0, T):
    img = np.zeros((H, W, 3)); cs = np.concatenate([[0], np.cumsum(f)])
    for li in range(H):
        base = t0 + li * T + SYNC + PORCH
        for ci, col in enumerate((1, 2, 0)):            # Martin scan order: green, blue, red
            a = base + ci * (SCAN + SEP); edges = ((a + np.arange(W + 1) * SCAN / W) * sr).astype(int)
            img[li, :, col] = (cs[edges[1:]] - cs[edges[:-1]]) / np.maximum(1, edges[1:] - edges[:-1])
    return Image.fromarray(np.clip((img - 1500) / 800 * 255, 0, 255).astype(np.uint8))
left, right = decode(REV[0], t0, T), decode(REV[1], t0, T)
left.save(os.path.join(IMG, "signal5_left.png")); right.save(os.path.join(IMG, "signal5_right.png"))
# forwards: the first sync slot lies on the end of the intro; lines start 0.572 ms before the file's 20.000 s mark
fl, fr_ = decode(FWD[0], SEP - SYNC - PORCH + 0.0, T), decode(FWD[1], SEP - SYNC - PORCH, T)
fl.save(os.path.join(IMG, "signal5_left_forwards.png")); fr_.save(os.path.join(IMG, "signal5_right_forwards.png"))
agree = np.abs(np.asarray(fl.rotate(180).convert("L")).astype(int)[2:-2, 2:-2] - np.asarray(left.convert("L")).astype(int)[2:-2, 2:-2])
log.append(f"forwards decode rotated 180 vs reversed decode: median |diff| {np.median(agree):.0f}, "
           f"{np.mean(agree < 40):.3f} of pixels within 40 levels")
for name, im in (("right as decoded", right), ("right inverted", ImageOps.invert(right.convert("L")))):
    g = np.array(ImageOps.expand(im.convert("L").resize((W * 3, H * 3), Image.NEAREST), border=60,
                                 fill=0 if name.endswith("decoded") else 255))
    log.append(f"QR ({name}): {cv2.QRCodeDetector().detectAndDecode(g)[0]!r}")
qr = ImageOps.invert(right.convert("L")); qr.save(os.path.join(IMG, "signal5_qr.png"))
qtext = cv2.QRCodeDetector().detectAndDecode(np.array(ImageOps.expand(qr.resize((W * 3, H * 3), Image.NEAREST), border=60, fill=255)))[0]
log.append(f"QR text: {qtext}")
v = np.asarray(left.convert("L")).astype(int)
log.append(f"left picture: {np.mean(v < 40):.3f} of pixels black; R, G and B agree within "
           f"{np.abs(np.diff(np.asarray(left).astype(int), axis=2)).max()} levels (a grey picture)")

# ---- LSBs ----
for c in (0, 1):
    for s0 in (0, int(20 * sr)):
        bits = (x[s0:s0 + 8 * 4000, c].astype(int) & 1).reshape(-1, 8)
        by = np.packbits(bits, axis=1).ravel()
        log.append(f"ch {'LR'[c]} LSB bytes from {s0/sr:.0f} s: printable {np.mean((by >= 32) & (by < 127)):.3f} (random ~0.371)")

# ---- spectrogram figure ----
def spec(sig, nfft=1024, hop=256, fmax=2600):
    win = np.hanning(nfft); fr = np.fft.rfftfreq(nfft, 1 / sr); sel = fr <= fmax
    S = np.array([np.abs(np.fft.rfft(sig[i:i + nfft] * win))[sel] for i in range(0, len(sig) - nfft, hop)]).T
    S = 20 * np.log10(S + 1e-3); lo, hi = np.percentile(S, 20), S.max(); S = np.clip((S - lo) / (hi - lo), 0, 1)
    return Image.fromarray((S[::-1] * 255).astype(np.uint8)).resize((1600, 160), Image.BILINEAR)
fig = Image.new("L", (1600, 330), 0); fig.paste(spec(x[:, 0]), (0, 0)); fig.paste(spec(x[:, 1]), (0, 170))
fig.convert("RGB").save(os.path.join(IMG, "signal5_spectrogram.jpg"), quality=88)

# ---- Vigenere ----
CT = "ELE WECXY PVOIS V GGBU\nQA PZEMC DHHN"
DOOR4 = "THE FERRY LEAVES WHEN THE FOG IS THIN".split()
KEY = DOOR4[2] + DOOR4[7]
def vig(text, key, sign=-1):
    out, i = [], 0
    for ch in text:
        if ch.isalpha():
            out.append(chr((ord(ch) - 65 + sign * (ord(key[i % len(key)]) - 65)) % 26 + 65)); i += 1
        else: out.append(ch)
    return "".join(out)
PT = vig(CT, KEY)
log += ["", "ciphertext (left picture):", CT, f"door four words: {list(enumerate(DOOR4, 1))}",
        f"key = words 3 and 8 = {KEY}", "plaintext:", PT,
        f"re-encrypt check: {vig(PT, KEY, +1) == CT}",
        f"key restarted on line 2 instead: {vig(CT.split(chr(10))[1], KEY)}"]
open(os.path.join(RES, "signal5_decode.txt"), "w").write("\n".join(log) + "\n")
print("\n".join(log))
