"""Static figures for the report (matplotlib)."""
import json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.io import wavfile
from scipy import signal
plt.rcParams.update({"font.size": 10, "font.family": "DejaVu Sans"})
sr, x = wavfile.read("data/audio_stereo.wav"); x = x.astype(float)

def spec(sig, nper=2048, fmax=8000):
    f, t, S = signal.spectrogram(sig, sr, nperseg=nper, noverlap=nper*3//4)
    S = 10*np.log10(S+1e-9); m = f <= fmax
    return f[m], t, S[m]

# ---- A: two-channel overview with segment labels
fig, axs = plt.subplots(2, 1, figsize=(13, 5.6), sharex=True)
for ax, ch, name in ((axs[0], 0, "Left channel"), (axs[1], 1, "Right channel")):
    f, t, S = spec(x[:, ch])
    lo, hi = np.percentile(S, 3), np.percentile(S, 99.8)
    ax.pcolormesh(t, f/1000, S, vmin=lo, vmax=hi, cmap="magma", shading="auto", rasterized=True)
    ax.set_ylabel(f"{name}\nkHz"); ax.set_ylim(0, 8)
for ax in axs:
    for a, b in ((3.4, 9.6), (16.3, 30.65)):
        ax.axvspan(a, b, ymin=0.97, ymax=1, color="#5fd1a2", clip_on=False)
    ax.axvline(30.35, color="white", lw=0.8, ls=":")
axs[0].text(6.5, 7.2, "reversed voice\n(left channel only)", color="white", ha="center", va="top", fontsize=9)
axs[0].text(23.5, 7.2, "RTTY burst 1608 / 1790 Hz\n(both channels)", color="white", ha="center", va="top", fontsize=9)
axs[0].text(47, 7.2, "left channel silent here", color="white", ha="center", va="top", fontsize=9)
axs[1].text(12.8, 7.2, "footsteps in\ndry leaves", color="white", ha="center", va="top", fontsize=9)
axs[1].text(47, 7.2, "forest ambience: twig and leaf crackles", color="white", ha="center", va="top", fontsize=9)
axs[1].text(30.5, 0.4, "clip cut 30.35 s", color="white", fontsize=8)
axs[1].set_xlabel("time in video (s)"); axs[1].set_xlim(0, 62.9)
fig.tight_layout(); fig.savefig("media/audio_overview.png", dpi=110); plt.close(fig)

# ---- B: RTTY close-up with decoded characters
import sys; sys.path.insert(0, "work")
import rtty_decode as RD
chars = json.load(open("results/rtty_chars.json"))
a, b = 16.62, 18.62
seg = x[int(a*sr):int(b*sr), 0]
fig, axs = plt.subplots(2, 1, figsize=(13, 4.8), sharex=True, gridspec_kw={"height_ratios": [1, 1]})
f, t, S = signal.spectrogram(seg, sr, nperseg=2048, noverlap=2000)
m = (f > 1480) & (f < 1920)
SS = 10*np.log10(S[m]+1e-9)
axs[0].pcolormesh(t+a, f[m], SS, cmap="magma", shading="gouraud", rasterized=True, vmin=np.percentile(SS, 50), vmax=SS.max())
axs[0].axhline(1608, color="#5fd1a2", lw=0.7, ls="--"); axs[0].axhline(1790, color="#ffb070", lw=0.7, ls="--")
axs[0].text(a+0.01, 1622, "mark 1608 Hz (= 1)", color="#5fd1a2", fontsize=9)
axs[0].text(a+0.01, 1804, "space 1790 Hz (= 0)", color="#ffb070", fontsize=9)
axs[0].set_ylabel("Hz"); axs[0].set_ylim(1480, 1920)
full = x[int(16*sr):int(31.5*sr), 0]
disc = RD.demod(full, sr, 1608.0, 1790.0)
tt = np.arange(len(disc))/sr + 16
k = (tt >= a) & (tt < b)
dn = disc[k]/np.abs(disc[k]).max()
axs[1].plot(tt[k][::20], dn[::20], color="#333", lw=0.8)
axs[1].axhline(0, color="#999", lw=0.5)
bit = 1/45.45
for c in chars:
    if a <= c["t"] < b - 7.5*bit:
        axs[1].axvspan(c["t"], c["t"]+bit, color="#4aa3ff", alpha=0.25, lw=0)
        axs[1].axvspan(c["t"]+6*bit, c["t"]+7.5*bit, color="#bbbbbb", alpha=0.25, lw=0)
        for j in range(5):
            v = (c["code"] >> j) & 1
            axs[1].text(c["t"]+(j+1.5)*bit, 0.0, str(v), ha="center", va="center", fontsize=8, color="#0b6e4f" if v else "#a4400f", family="DejaVu Sans Mono")
        lab = c["ch"].replace("<FIGS>", "FIGS").replace("<LTRS>", "LTRS").replace(" ", "SP")
        axs[1].text(c["t"]+3.5*bit, 1.25, lab, ha="center", va="center", fontsize=12, fontweight="bold")
axs[1].set_ylim(-1.15, 1.5); axs[1].set_ylabel("mark − space")
axs[1].set_xlabel("time in video (s)  ·  blue = start bit, grey = 1.5 stop bits, digits = 5 data bits in the order sent")
axs[1].set_xlim(a, b)
fig.tight_layout(); fig.savefig("media/rtty_closeup.png", dpi=110); plt.close(fig)

# ---- C: voice, as heard and reversed, with Whisper word times
words = json.load(open("results/reversed_speech_words.json"))["words"]
a, b = 3.0, 9.6
seg = x[int(a*sr):int(b*sr), 0]
fig, axs = plt.subplots(2, 1, figsize=(13, 5.2))
for ax, sig, title, rev in ((axs[0], seg, "As heard in the video (left channel, 3.0–9.6 s)", False),
                            (axs[1], seg[::-1], "Reversed: “The guilt is killing me. I feel so lonely without them.”", True)):
    f, t, S = signal.spectrogram(sig, sr, nperseg=1024, noverlap=900)
    m = f < 5000
    ax.pcolormesh(t, f[m]/1000, 10*np.log10(S[m]+1e-9), cmap="magma", shading="auto", rasterized=True,
                  vmin=np.percentile(10*np.log10(S[m]+1e-9), 5))
    ax.set_title(title, fontsize=10); ax.set_ylabel("kHz"); ax.set_xlim(0, b-a)
    for w in words:
        s, e = (w["rev_start"], w["rev_end"]) if rev else (w["orig_start"]-a, w["orig_end"]-a)
        ax.axvline(s, color="white", lw=0.4, alpha=0.5)
        ax.text((s+e)/2, 4.6, w["w"] if rev else w["w"][::-1], color="white", ha="center", fontsize=10 if rev else 8,
                fontweight="bold" if rev else "normal", alpha=1 if rev else 0.75)
axs[0].text(0.05, 0.3, "word labels here are the reversed words, spelled backwards", color="#ddd", fontsize=8)
axs[1].set_xlabel("seconds into clip")
fig.tight_layout(); fig.savefig("media/voice_spectrogram.png", dpi=110); plt.close(fig)

# ---- D: space-time plot of the moving specks (vertical position vs time)
d = json.load(open("results/moving_specks_60fps.json"))
fig, ax = plt.subplots(figsize=(13, 4.2))
T, Y, P = [], [], []
for fr in d:
    if 31 <= fr["t"]:
        for xx, yy, ar, pk in fr["s"]:
            T.append(fr["t"]); Y.append(yy); P.append(pk)
ax.scatter(T, Y, s=1.6, c=np.clip(P, 45, 160), cmap="YlOrBr", vmin=0, vmax=160, lw=0)
for a2, b2 in ((31, 37.0), (46.2, 49.3)):
    ax.axvspan(a2, b2, color="#888", alpha=0.25, lw=0)
    ax.text((a2+b2)/2, 30, "camera\nmoving", ha="center", va="top", fontsize=8, color="#444")
ax.set_ylim(1080, 0); ax.set_xlim(31, 63); ax.set_xlabel("time in video (s)"); ax.set_ylabel("height in frame (px, 1080p)")
ax.set_title("Every moving speck detected in the second half (60 fps). Insects show as slanted streaks: straight climbs and drops, with V and Λ turns", fontsize=10)
fig.tight_layout(); fig.savefig("media/specks_space_time.png", dpi=110); plt.close(fig)
print("ok")
