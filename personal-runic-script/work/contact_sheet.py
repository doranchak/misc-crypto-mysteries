"""One row per transcript label: every glyph crop carrying that label (verification of the transcription)."""
import sys, json
sys.path.insert(0, sys.argv[3])
from PIL import Image, ImageDraw
from transcript import TOKENS
im = Image.open(sys.argv[1]).convert('L')
boxes = json.load(open(sys.argv[2]))
H = 70
rows = {}
for li, (toks, bb) in enumerate(zip(TOKENS, boxes)):
    for k, (t, b) in enumerate(zip(toks, bb)):
        c = im.crop((b[0]-6, b[1]-6, b[2]+6, b[3]+6))
        w = max(8, int(c.width * H / c.height)) if t not in ('.',) else 30
        c = c.resize((w, H)) if t != '.' else c.resize((30, 30))
        rows.setdefault(t, []).append((c, f'{li+1}.{k+1}'))
order = sorted(rows, key=lambda t: (t in ('.','//',':_','./','>'), t))
sel = sys.argv[5].split(',') if len(sys.argv) > 5 else order
sel = [t for t in order if t in sel]
Wmax = 1900
sheet_rows = []
for t in sel:
    x = 60; line_imgs = []
    for c, lab in rows[t]:
        line_imgs.append((x, c, lab)); x += c.width + 26
    sheet_rows.append((t, line_imgs, x))
Wt = min(Wmax, max(r[2] for r in sheet_rows) + 10)
# wrap long rows
out_rows = []
for t, li, x in sheet_rows:
    cur = []; off = 0
    for (xx, c, lab) in li:
        if xx - off + c.width > Wt:
            out_rows.append((t, cur)); cur = []; off = xx - 60
        cur.append((xx - off, c, lab))
    out_rows.append((t, cur))
sheet = Image.new('L', (Wt, len(out_rows) * (H + 22) + 10), 255)
d = ImageDraw.Draw(sheet)
for r, (t, li) in enumerate(out_rows):
    y = 5 + r * (H + 22)
    d.text((5, y + 25), t, fill=0)
    for (x, c, lab) in li:
        sheet.paste(c, (x, y))
        d.text((x, y + H + 2), lab, fill=90)
sheet.save(sys.argv[4])
print(sheet.size, len(out_rows))
