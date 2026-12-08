# Segment the speech-bubble glyphs into connected components (for transcription + crops)
import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage
im = np.array(Image.open('img/speech-bubble.png').convert('L')).astype(float)
lines = [(100,148),(150,202),(203,256)]
out = []
for li,(y0,y1) in enumerate(lines):
    sub = im[y0:y1, 240:800]
    # local background ~ bright; ink dark
    mask = sub < 90
    lab, n = ndimage.label(mask)
    objs = ndimage.find_objects(lab)
    comps = []
    for i,s in enumerate(objs):
        area = (lab[s]==i+1).sum()
        if area < 12: continue
        comps.append((s[1].start+240, s[0].start+y0, s[1].stop+240, s[0].stop+y0, int(area)))
    comps.sort()
    print('line',li+1)
    for c in comps: print('  ',c)
    out.append(comps)
json.dump(out, open('work/components.json','w'))
