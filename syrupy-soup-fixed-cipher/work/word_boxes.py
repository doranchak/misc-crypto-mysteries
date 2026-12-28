# Find word boxes per text line via vertical ink projection (gaps = spaces)
import cv2, numpy as np, json, sys
img = cv2.imread(sys.argv[1]); g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
th = cv2.adaptiveThreshold(g, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 51, 30)
s = 4032/1400
# core y-bands (preview coords) for each text line: only the main body, to avoid descenders of neighbours
lines = {'t1':(75,160),'t2':(180,235),'t3':(315,375),'p1':(430,478),'p2':(492,540),'p3':(570,618),'p4':(650,700),'p5':(730,780),'p6':(805,858),'p7':(875,925)}
out = {}
for k,(a,b) in lines.items():
    y0, y1 = int(a*s), int(b*s)
    band = th[y0:y1, int(60*s):int(1040*s)]
    # remove horizontal ruled lines: drop rows that are mostly ink-thin? use column counts with min 3 px
    col = (band > 0).sum(axis=0)
    ink = col >= 3
    xs = np.where(ink)[0]
    words = []; start = xs[0]; prev = xs[0]
    gap = int(16*s)
    for x in xs[1:]:
        if x - prev > gap:
            words.append((int(start+60*s), int(prev+60*s))); start = x
        prev = x
    words.append((int(start+60*s), int(prev+60*s)))
    out[k] = {'y':[y0,y1], 'words':words}
    print(k, len(words), [(w[0]//1, w[1]-w[0]) for w in words])
json.dump(out, open(sys.argv[2],'w'), indent=1)
