# Build image assets + results/transcription.json from the segmentation.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from segmentation import LINES, PLAIN, PUNCT
from key import KEY
from PIL import Image, ImageOps, ImageDraw, ImageFont
os.makedirs('img/letters', exist_ok=True); os.makedirs('img/words', exist_ok=True)
hi = Image.open('src/threads/DSaeBhijVRs_note_3252x1829.webp').convert('RGB')
W0, H0 = hi.size
# 1) display image of the whole note
disp = hi.resize((1600, round(1600 * H0 / W0)), Image.LANCZOS); disp.save('img/note_1600.jpg', quality=84)
def crop(box, pad, maxdim, name):
    x0, y0, x1, y1 = box
    c = hi.crop((max(0, x0 - pad), max(0, y0 - pad), min(W0, x1 + pad), min(H0, y1 + pad)))
    c = ImageOps.autocontrast(ImageOps.grayscale(c), cutoff=0.5)
    s = maxdim / max(c.size); c = c.resize((max(1, round(c.width * s)), max(1, round(c.height * s))), Image.LANCZOS)
    c.save(name, quality=82); return c.size
out = {"image": "src/threads/DSaeBhijVRs_note_3252x1829.webp", "size": [W0, H0], "plaintext": PLAIN, "lines": [], "punctuation": []}
for li, line in enumerate(LINES):
    L = []
    for wi, (word, wb, letters) in enumerate(line):
        wname = f'img/words/L{li+1}W{wi+1}.jpg'; crop(wb, 10, 300, wname)
        assert ''.join(l for l, _, _ in letters) == word, (word, letters)
        lets = []
        for k, (ch, b, conf) in enumerate(letters):
            fn = f'img/letters/L{li+1}W{wi+1}_{k+1}.jpg'; crop(b, 6, 120, fn)
            lets.append({"letter": ch, "box": b, "conf": conf, "crop": fn})
        L.append({"word": word, "box": wb, "crop": wname, "letters": lets})
    out["lines"].append(L)
out["punctuation"] = [{"mark": m, "box": b, "note": n} for m, b, n in PUNCT]
# consistency summary per letter
summ = {}
for L in out["lines"]:
    for w in L:
        for l in w["letters"]:
            s = summ.setdefault(l["letter"], {"n": 0, "h": 0, "m": 0, "l": 0, "words": []})
            s["n"] += 1; s[l["conf"]] += 1; s["words"].append(w["word"])
out["per_letter"] = summ
json.dump(out, open('results/transcription.json', 'w'), ensure_ascii=False, indent=1)
# 2) overview overlay (boxes coloured by confidence)
ov = hi.copy(); d = ImageDraw.Draw(ov, 'RGBA')
font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 38)
col = {'h': (0, 140, 0), 'm': (220, 130, 0), 'l': (210, 0, 0)}
for L in out["lines"]:
    for w in L:
        for l in w["letters"]:
            b = l["box"]; d.rectangle(b, outline=col[l["conf"]] + (210,), width=4)
            d.text(((b[0] + b[2]) / 2 - 11, (b[1] + b[3]) / 2 - 19), l["letter"], fill=col[l["conf"]] + (255,), font=font, stroke_width=3, stroke_fill=(255, 255, 255, 230))
ov.resize((1600, round(1600 * H0 / W0)), Image.LANCZOS).save('img/overlay.jpg', quality=82)
# 3) original Reddit screenshot copy for the page (already in src/reddit), annotated comment images converted to jpg for display
for f in ['fancy-looking-code-v0-5cj36c7mox8i1', 'fancy-looking-code-v0-yu73rq2ulh9i1']:
    Image.open(f'src/reddit/{f}.webp').convert('RGB').save(f'img/{f}.jpg', quality=85)
print({k: (v['n'], v['h'], v['m'], v['l']) for k, v in sorted(summ.items())})
print('letters', sum(v['n'] for v in summ.values()))
