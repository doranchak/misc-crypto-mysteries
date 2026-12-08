"""Convert figures to JPEG, copy trail image + contact sheet, write visualiser data."""
import json, sys, glob, numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile
sys.path.insert(0, "work")
import rtty_decode as RD
for n in ("audio_overview", "rtty_closeup", "voice_spectrogram", "specks_space_time"):
    Image.open(f"media/{n}.png").convert("RGB").save(f"media/{n}.jpg", quality=86)
Image.open("results/trails_37-46.jpg").save("media/trails_37-46.jpg", quality=86)
# contact sheet, 1 frame per 2 s
fs = sorted(glob.glob(sys.argv[1] + "/*.png"))[::2]
w, h = 320, 180; cols = 8; rows = (len(fs)+cols-1)//cols
sh = Image.new("RGB", (cols*w, rows*h), (20, 20, 20))
for i, f in enumerate(fs):
    im = Image.open(f).convert("RGB").resize((w, h)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 40, 16), fill=(0, 0, 0)); d.text((4, 2), f"{2*i}s", fill=(255, 255, 255))
    sh.paste(im, ((i % cols)*w, (i//cols)*h))
sh.save("media/contact_sheet.jpg", quality=84)
# visualiser data
sr, x = wavfile.read("data/left.wav"); x = x.astype(float)
a, b = 16.2, 30.8
disc = RD.demod(x[int(a*sr):int(b*sr)], sr, 1608.0, 1790.0)
step = sr // 500
dd = disc[::step]; dd = np.clip(np.round(dd/np.abs(dd).max()*100), -100, 100).astype(int)
chars = json.load(open("results/rtty_chars.json"))
words = json.load(open("results/reversed_speech_words.json"))
viz = {"clipStart": a, "discRate": 500, "disc": dd.tolist(), "chars": chars,
       "words": words["words"], "voiceClip": [3.0, 9.6]}
open("media/viz_data.js", "w").write("window.VIZ=" + json.dumps(viz, separators=(",", ":")) + ";\n")
print(len(dd), "disc samples;", len(chars), "chars")
