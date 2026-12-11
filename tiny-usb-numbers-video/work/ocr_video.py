"""OCR every frame: list of full text lines (top y, digit string, min margin) and separator bars."""
import cv2, numpy as np, pickle, sys, json
sys.path.insert(0, 'work')
from ocr_lib import *
T = pickle.load(open('results/templates.pkl', 'rb')); FT = build_fast(T)
vid, out = sys.argv[1], sys.argv[2]
cap = cv2.VideoCapture(vid); i = 0; frames = []
while True:
    ok, fr = cap.read()
    if not ok: break
    g = ink(fr)
    items = []
    bs = bands(g)
    heights = [b - a for a, b, f in bs if f]
    for a, b, full in bs:
        if not full: continue
        d, sc = read_line_fast(g, a, b, FT)
        mm = min((s - s2 for s, s2, *_ in sc), default=0)
        ms = min((s for s, *_ in sc), default=0)
        items.append(dict(y=a, t='L', d=d, mm=round(mm, 3), ms=round(ms, 3)))
    for a, b in separators(g):
        items.append(dict(y=a, t='S', y1=b))
    items.sort(key=lambda x: x['y'])
    frames.append(dict(i=i, items=items))
    i += 1
json.dump(frames, open(out, "w"), default=lambda o: o.item())
print(vid.split('/')[-1], 'frames', i)
