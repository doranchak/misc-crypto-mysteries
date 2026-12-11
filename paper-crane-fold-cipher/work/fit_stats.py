"""How much of the drawing falls on faces that are visible on the folded crane?
usage: fit_stats.py state.json puzzle.png"""
import sys, json
import numpy as np, cv2
st = json.load(open(sys.argv[1])); img = cv2.imread(sys.argv[2], 0)
verts = st['verts']; faces = st['faces']
TOP = [10, 13, 14, 23, 25, 26, 33, 39, 45]; BOT = [3, 5, 7, 17, 19, 21, 31, 37, 49]
sq = img[500:2500, 500:2500]
ink = (sq < 128).astype(np.uint8)
inner = np.zeros_like(ink); inner[40:1960, 40:1960] = 1   # drop the paper border line
filled = cv2.morphologyEx(ink, cv2.MORPH_OPEN, np.ones((25, 25), np.uint8)) * inner
# outlined shapes: white regions fully enclosed by ink (not touching the white background)
white = (1 - ink) * inner
n, lab, stt, _ = cv2.connectedComponentsWithStats(white)
big = np.argmax(stt[1:, 4]) + 1
enclosed = ((lab > 0) & (lab != big) & (stt[lab, 4] > 1500)).astype(np.uint8)
vis = np.zeros_like(ink); top = np.zeros_like(ink); bot = np.zeros_like(ink)
for i, f in enumerate(faces):
    pts = (np.array([verts[v] for v in f]) * 2000).astype(np.int32)
    if i in TOP: cv2.fillPoly(top, [pts], 1)
    if i in BOT: cv2.fillPoly(bot, [pts], 1)
vis = top | bot
print(f'visible faces cover {vis.mean():.1%} of the paper (side A {top.mean():.1%}, side B {bot.mean():.1%})')
print(f'black fill inside visible faces: {(filled & vis).sum() / filled.sum():.1%}  (A {(filled & top).sum()/filled.sum():.1%}, B {(filled & bot).sum()/filled.sum():.1%})')
print(f'outlined-shape interiors inside visible faces: {(enclosed & vis).sum() / enclosed.sum():.1%}  (A {(enclosed & top).sum()/enclosed.sum():.1%}, B {(enclosed & bot).sum()/enclosed.sum():.1%})')
print(f'visible-face area that is black: side A {(filled & top).sum()/top.sum():.1%}, side B {(filled & bot).sum()/bot.sum():.1%}')
