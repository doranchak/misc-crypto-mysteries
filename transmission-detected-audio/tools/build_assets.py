"""Build the report's images and data/analysis.json from transmission-01.wav.

Run from the report folder with a Python that has numpy, scipy, Pillow and matplotlib:
    /opt/homebrew/bin/python3.11 -I tools/build_assets.py [codec.wasm|URL]

Needs node (for tools/encode.mjs, which runs cfreq.codes' own codec to make the
comparison encodings). Writes img/spectrogram.png, img/spectrogram-low.png,
data/analysis.json.
"""
import hashlib, json, os, random, subprocess, sys, tempfile, urllib.request, wave
from collections import Counter

import numpy as np
from matplotlib import colormaps
from PIL import Image
from scipy.signal import butter, find_peaks, sosfiltfilt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WAV = os.path.join(ROOT, "transmission-01.wav")
SR = 44100
WASM = sys.argv[1] if len(sys.argv) > 1 else "https://cfreq.codes/assets/xwf_codec_bg-kKHkZftA.wasm"
TMP = tempfile.mkdtemp(prefix="cfreq-variants-")


def rd(p):
    w = wave.open(p)
    assert w.getframerate() == SR and w.getsampwidth() == 2 and w.getnchannels() == 1
    return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64)


def encode(name, payload, out):
    args = ["node", os.path.join(HERE, "encode.mjs"), "--out", out, "--wasm", WASM]
    if name is not None:
        args += ["--name", name]
    if payload is not None:
        args += ["--payload", payload]
    log = subprocess.run(args, check=True, capture_output=True, text=True).stdout
    return log.split("bytes:")[1].split()[0] if "bytes:" in log else None


# ---------------------------------------------------------------- spectrograms
def stft_db(x, n=2048, hop=256):
    win = np.hanning(n)
    frames = np.lib.stride_tricks.sliding_window_view(x, n)[::hop] * win
    S = np.abs(np.fft.rfft(frames, axis=1)) ** 2
    return 10 * np.log10(S + 1e-6)


def save_spec(x, path, fmax, width, height, floor_db=85, n=2048, hop=256):
    D = stft_db(x, n, hop)
    f = np.fft.rfftfreq(n, 1 / SR)
    D = D[:, f <= fmax]
    D = np.clip((D - (D.max() - floor_db)) / floor_db, 0, 1)
    rgb = (colormaps["magma"](D.T[::-1])[:, :, :3] * 255).astype(np.uint8)
    Image.fromarray(rgb).resize((width, height), Image.LANCZOS).save(path, optimize=True)


x = rd(WAV)
dur = len(x) / SR
os.makedirs(os.path.join(ROOT, "img"), exist_ok=True)
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
save_spec(x, os.path.join(ROOT, "img", "spectrogram.png"), 15000, 1562, 420)
save_spec(x, os.path.join(ROOT, "img", "spectrogram-low.png"), 5000, 1562, 300, n=4096, hop=256)

# ---------------------------------------------------------------- timeline
env = np.sqrt(np.convolve(x ** 2, np.ones(441) / 441, "same"))
pk, _ = find_peaks(env[: int(3.4 * SR)], height=env.max() * 0.15, distance=int(0.05 * SR))
chord_onsets = [round(p / SR, 3) for p in pk]

nb = sosfiltfilt(butter(6, [9000, 13000], "band", fs=SR, output="sos"), x)
ne = np.sqrt(np.convolve(nb ** 2, np.ones(2205) / 2205, "same"))
act = ne > ne.max() * 0.25
edges = np.flatnonzero(np.diff(act.astype(int)))
blocks = [[round(edges[i] / SR, 3), round(edges[i + 1] / SR, 3)] for i in range(0, len(edges) - 1, 2)]

# ---------------------------------------------------------------- comparison encodings
variants = {}
random.seed(1663)
rand178 = "".join(random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789") for _ in range(173))
for key, name, payload in [("reencoded", "Transmission One", "THREE RESCUES SECT"),
                           ("tiny", None, "A"),
                           ("secure", "Transmission One", "SECURE THE SECRETS"),
                           ("env178", None, rand178)]:
    p = os.path.join(TMP, key + ".wav")
    variants[key] = {"envelope_hex": encode(name, payload, p), "path": p}
re_identical = open(variants["reencoded"]["path"], "rb").read() == open(WAV, "rb").read()

lp = butter(8, 4800, "low", fs=SR, output="sos")
bp = butter(8, [4800, 15000], "band", fs=SR, output="sos")
W = int(0.05 * SR)


def residual_map(a, b):
    """Per 50 ms window: dB of (b - g*a) relative to a, after the best gain g; None = silence."""
    out = {}
    for name, sos in (("low", lp), ("high", bp)):
        fa, fb = sosfiltfilt(sos, a), sosfiltfilt(sos, b)
        row = []
        for i in range(0, len(fa) - W, W):
            u, v = fa[i:i + W], fb[i:i + W]
            eu = u @ u
            if eu < 1e3 * W:
                row.append(None)
                continue
            g = (v @ u) / eu
            r = v - g * u
            row.append(round(float(10 * np.log10((r @ r) / eu + 1e-12)), 1))
        out[name] = row
    return out


tiny, secure, e178 = (rd(variants[k]["path"]) for k in ("tiny", "secure", "env178"))
maps = {"window_s": 0.05,
        "orig_vs_tiny": residual_map(x, tiny),
        "orig_vs_secure": residual_map(x, secure),
        "tiny_vs_env178": residual_map(tiny, e178)}
gain_tiny = float((tiny @ x) / (x @ x))

# ---------------------------------------------------------------- melodic motif slots
G = {"G1": [506, 560, 700, 754], "G2": [905, 1066, 1195, 1400, 1508], "G3": [1605, 2003, 2132], "G4": [3005, 4006, 4265, 4803]}
starts = [b[0] for b in blocks]


def slots(sig):
    rows = []
    for s0 in starts:
        row = []
        for k in range(5):
            i = int((s0 + 0.005 + 0.4 * k) * SR)
            seg = sig[i:i + int(0.2 * SR)]
            S = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
            f = np.fft.rfftfreq(len(seg), 1 / SR)
            sc = {g: np.mean([S[np.argmin(abs(f - q))] for q in qs]) for g, qs in G.items()}
            ref = np.median(S[(f > 300) & (f < 4800)])
            best = max(sc, key=sc.get)
            row.append(best if sc[best] > 20 * ref else None)
        rows.append(row)
    return rows


motif = {"groups_hz": G, "orig": slots(x), "tiny": slots(tiny), "secure": slots(secure)}

# ---------------------------------------------------------------- frequency comb (+5 / +10 Hz per 15 Hz slot)
L = 8820 * 8
slot_k = list(range(int(5000 / 15), int(14000 / 15) + 1))


def comb_bits(sig, s0):
    seg = sig[int((s0 + 0.2) * SR):int((s0 + 0.2) * SR) + L]
    S = np.abs(np.fft.rfft(seg * np.hanning(L)))
    return [int(S[int(round((15 * k + 10) * L / SR))] > S[int(round((15 * k + 5) * L / SR))]) for k in slot_k]


comb = {"slot_base_hz": [15 * k for k in slot_k], "bit_meaning": "1 = tone at slot+10 Hz, 0 = tone at slot+5 Hz",
        "orig": [comb_bits(x, s) for s in starts], "tiny": [comb_bits(tiny, s) for s in starts],
        "secure": [comb_bits(secure, s) for s in starts]}
seg = x[int((starts[0] + 0.2) * SR):int((starts[0] + 0.2) * SR) + L]
S = np.abs(np.fft.rfft(seg * np.hanning(L)))
f = np.fft.rfftfreq(L, 1 / SR)
m = (f >= 6000) & (f <= 6300)
comb["zoom"] = {"f0": float(f[m][0]), "df": float(f[1] - f[0]),
                "db": [round(float(v), 1) for v in 20 * np.log10(S[m] / S.max() + 1e-9)]}

# ---------------------------------------------------------------- anagram enumeration (6 THE 7)
src = "THREE RESCUES SECT"
pool = Counter(src.replace(" ", ""))
rest = pool - Counter("THE")
wl = os.path.join(TMP, "en_50k.txt")
urllib.request.urlretrieve("https://raw.githubusercontent.com/hermitdave/FrequencyWords/master/content/2018/en/en_50k.txt", wl)
freq = {}
for line in open(wl, encoding="utf-8"):
    w, c = line.split()
    if w.isalpha() and w.isascii():
        freq[w.upper()] = int(c)
pairs = []
for a in (w for w in freq if len(w) == 6 and not (Counter(w) - rest)):
    need = rest - Counter(a)
    for b in (w for w in freq if len(w) == 7 and Counter(w) == need):
        pairs.append({"six": a, "seven": b, "f6": freq[a], "f7": freq[b]})
pairs.sort(key=lambda p: -min(p["f6"], p["f7"]))

# ---------------------------------------------------------------- write
wasm_sha = None
if not WASM.startswith("http"):
    wasm_sha = hashlib.sha256(open(WASM, "rb").read()).hexdigest()
analysis = {
    "file": {"name": "transmission-01.wav", "bytes": os.path.getsize(WAV),
             "sha256": hashlib.sha256(open(WAV, "rb").read()).hexdigest(),
             "md5": hashlib.md5(open(WAV, "rb").read()).hexdigest(),
             "samples": len(x), "seconds": round(dur, 4), "rate": SR},
    "codec": {"url": WASM if WASM.startswith("http") else None, "sha256": wasm_sha or "428d1118550ec4aa176842a3de5254ec0398bff26a666c41bfacd10a5a26411e"},
    "decoded": {"envelope_hex": "01a200705472616e736d697373696f6e204f6e650252544852454520524553435545532053454354",
                "name": "Transmission One", "link": None, "payload": "THREE RESCUES SECT", "has_sig": False},
    "reencode_byte_identical": re_identical,
    "variants": {k: v["envelope_hex"] for k, v in variants.items()},
    "timeline": {"chord_onsets": chord_onsets, "noise_blocks": blocks},
    "gain_tiny_vs_orig": round(gain_tiny, 4),
    "maps": maps, "motif": motif, "comb": comb,
    "anagram": {"source": src, "letters": dict(sorted(pool.items())), "after_THE": dict(sorted(rest.items())),
                "wordlist": "hermitdave FrequencyWords en_50k (2018)", "pairs": pairs},
}
with open(os.path.join(ROOT, "data", "analysis.json"), "w") as fh:
    json.dump(analysis, fh, separators=(",", ":"))
print("byte-identical re-encode:", re_identical)
print("blocks:", blocks)
print("anagram pairs:", [(p["six"], p["seven"]) for p in pairs])
print("comb ones per block:", [sum(b) for b in comb["orig"]])
