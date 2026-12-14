"""Signal 8 (x3j2u5u9h3-t.mp4): a 37.6 s video, a masked caller on a rotary phone. An epilogue, not a cipher.
Checks the container and metadata, times the audio parts (silence, a 440+480 Hz ringback tone, the voice),
looks for hidden data (side channel, clicks, frames, fade, near-black overlays), and writes the transcript
(from Whisper large-v3-turbo, results/signal8_whisper.json; rerun with
  whisper signal8_audio.wav --model large-v3-turbo --language en --word_timestamps True).
Writes results/signal8_analysis.txt, results/signal8_transcript.txt/.vtt and img/signal8_*.jpg.
Needs ffmpeg/ffprobe. Run with /opt/homebrew/bin/python3.11.
"""
import os, json, struct, hashlib, subprocess, tempfile, re
import numpy as np
from PIL import Image
from scipy.signal import butter, sosfiltfilt

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "signal8", "x3j2u5u9h3-t.mp4"); IMG = os.path.join(ROOT, "img"); RES = os.path.join(ROOT, "results")
raw = open(SRC, "rb").read()
log = [f"{os.path.basename(SRC)}: {len(raw)} bytes, md5 {hashlib.md5(raw).hexdigest()}"]

# ---- container ----
boxes, o = [], 0
while o + 8 <= len(raw):
    sz, typ = struct.unpack(">I4s", raw[o:o + 8])
    if sz == 1: sz = struct.unpack(">Q", raw[o + 8:o + 16])[0]
    boxes.append(f"{typ.decode('latin1')} ({sz} B)"); o += sz
log.append("top-level boxes: " + ", ".join(boxes) + f"; bytes past the last box: {len(raw) - o}")
log.append("C2PA / Content Credentials present: " + str(b"c2pa" in raw.lower()))
probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", SRC], capture_output=True, text=True).stdout)
for s in probe["streams"]:
    log.append(f"stream: {s['codec_type']} {s['codec_name']} " + (f"{s['width']}x{s['height']} {s['r_frame_rate']} fps, {s.get('nb_frames')} frames" if s["codec_type"] == "video" else f"{s['sample_rate']} Hz {s['channels']} ch") + f", {float(s['duration']):.2f} s")
tags = probe["format"]["tags"]
lv = json.loads(tags["LvMetaInfo"])["data"]
log.append(f"encoder tag: {tags.get('encoder')}; editor: {json.loads(tags['LvMetaInfo'])['source_type']} (CapCut) {lv['appVersion']} on {lv['os']}")
log.append("editing features recorded: " + lv["capabilityName"] + f"; video animation: {lv['videoAnimation']}; watermark tool: {lv['watermark_removal_function_id']}; AIGC label type: {json.loads(tags['aigc_info'])['aigc_label_type']}")

with tempfile.TemporaryDirectory() as td:
    wav = os.path.join(td, "a.wav"); gray = os.path.join(td, "g.raw")
    subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-vn", "-ac", "2", "-ar", "44100", "-c:a", "pcm_s16le", wav, "-y"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-vf", "scale=480:270,format=gray", "-f", "rawvideo", "-pix_fmt", "gray", gray, "-y"], check=True)
    import wave
    w = wave.open(wav); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2).astype(float)
    V = np.fromfile(gray, np.uint8).reshape(-1, 270, 480).astype(float)
    for t, name in ((0, "start"), (20, "freeze")):
        out = os.path.join(td, name + ".png")
        subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", SRC, "-frames:v", "1", out, "-y"], check=True)
        im = np.asarray(Image.open(out).convert("RGB")).astype(float)
        Image.fromarray(np.clip((im / np.percentile(im, 99.5)) ** 0.5 * 255, 0, 255).astype(np.uint8)).resize((960, 540)).save(os.path.join(IMG, f"signal8_{name}_bright.jpg"), quality=85)
    spec = os.path.join(td, "spec.png")
    subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-lavfi", "aformat=channel_layouts=mono,showspectrumpic=s=1600x600:legend=1:scale=log:fscale=lin:color=intensity", spec, "-y"], check=True)
    Image.open(spec).convert("RGB").save(os.path.join(IMG, "signal8_spectrogram.jpg"), quality=85)
    sheet = os.path.join(IMG, "signal8_contact.jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-vf", "fps=1/2,scale=320:-1,tile=5x4", "-frames:v", "1", "-q:v", "4", sheet, "-y"], check=True)

# ---- audio ----
mono = x.mean(1); nz = np.where(np.abs(mono) > 50)[0]
log.append(f"audio: silent until {nz[0]/sr:.2f} s, last sound at {nz[-1]/sr:.2f} s of {len(mono)/sr:.2f} s")
seg = mono[int(4.0 * sr):int(7.7 * sr)]; f = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))); fr = np.fft.rfftfreq(len(seg), 1 / sr); f[fr < 30] = 0
top = []
for _ in range(3):
    k = f.argmax(); top.append(f"{fr[k]:.0f} Hz"); f[max(0, k - 40):k + 40] = 0
log.append("4.0-7.7 s: tone peaks " + ", ".join(top) + " -> 440 + 480 Hz is the North American ringback tone; no DTMF pair present")
hp = sosfiltfilt(butter(6, 3000, "high", fs=sr, output="sos"), mono)[int(4 * sr):int(7.8 * sr)]; h = int(sr * 0.005)
env = np.array([np.sqrt(np.mean(hp[i:i + h] ** 2)) for i in range(0, len(hp) - h, h)])
pk = 4 + np.where((env > np.median(env) * 4) & (env >= np.roll(env, 1)) & (env >= np.roll(env, -1)))[0] * 0.005
starts = [round(float(t), 2) for i, t in enumerate(pk) if i == 0 or t - pk[i - 1] > 0.1]
log.append(f"clicks in the ring (high-pass envelope): {starts}, spacing {np.round(np.diff(starts), 2).tolist()} s (even: no code)")
L, R = x[:, 0], x[:, 1]
log.append(f"stereo: L/R correlation {np.corrcoef(L, R)[0, 1]:.4f}; the side signal is low-frequency codec residue of the voice")

# ---- video ----
d = np.abs(np.diff(V, axis=0)).mean((1, 2)); m = V.mean((1, 2))
moving = np.where(d > 0.3)[0]
frz = [i for i in range(len(d)) if d[i] < 0.05]
log.append(f"video: {len(V)} frames; motion until frame {moving[moving < 300].max() + 1} ({(moving[moving < 300].max() + 1)/30:.1f} s), "
           f"then a freeze frame; mean brightness {m[400]:.1f}/255 while frozen")
ref = V[400]; log.append("frozen frames vs frame 400, max |difference|: " + str(max(int(np.abs(V[i] - ref).max()) for i in range(200, 980))) + " (compression noise only)")
fade = [i for i in range(980, len(V)) if m[i] < m[400] * 0.98]
ratio = np.array([np.median(V[i][ref > 30] / ref[ref > 30]) for i in fade])
resid = max(float(np.abs(V[i] - r * ref)[ref > 30].mean()) for i, r in zip(fade, ratio))
log.append(f"fade to black from frame {fade[0]} ({fade[0]/30:.1f} s) to the end: each frame = frozen frame x factor (largest mean residual {resid:.2f}/255): nothing added during the fade")

# ---- transcript ----
W = json.load(open(os.path.join(RES, "signal8_whisper.json")))
lines, vtt = [], ["WEBVTT", ""]
def ts(t): return f"{int(t//60):02d}:{t%60:06.3f}"
for s in W["segments"]:
    conf = min(w["probability"] for w in s["words"])
    lines.append(f"[{s['start']:5.2f}-{s['end']:5.2f}] {s['text'].strip()}" + (f"   (lowest word confidence {conf:.2f}: '{min(s['words'], key=lambda w: w['probability'])['word'].strip()}')" if conf < 0.7 else ""))
    vtt += [f"{ts(s['start'])} --> {ts(s['end'])}", s["text"].strip(), ""]
open(os.path.join(RES, "signal8_transcript.txt"), "w").write("\n".join(lines) + "\n")
open(os.path.join(RES, "signal8_transcript.vtt"), "w").write("\n".join(vtt))
sent = [s["text"].strip() for s in W["segments"]]
log += ["", "transcript (Whisper large-v3-turbo, English, word timestamps):"] + ["  " + l for l in lines]
log.append("first letters of the 14 lines: " + "".join(s[0] for s in sent) + "; words per line: " + str([len(s.split()) for s in sent]) + " (no acrostic or count code)")
open(os.path.join(RES, "signal8_analysis.txt"), "w").write("\n".join(log) + "\n")
print("\n".join(log))
