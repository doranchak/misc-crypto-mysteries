# Build final glyph boxes (positions from ink segmentation, labels from the verified transcription)
import cv2, numpy as np, json, sys
sys.path.insert(0,'.')
from common import LINES
im=cv2.imread('../src/img.jpg')
b,g,r=[im[:,:,i].astype(int) for i in range(3)]
mask=(((b-r)>40)&(b>90)).astype(np.uint8)*255
mask=cv2.morphologyEx(mask,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
mask=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
raw=json.load(open('../results/glyph_boxes_raw.json'))
# line 5: re-segment its band with a lower area threshold
l5=raw[4]; y0=min(c['y'] for c in l5)-80; y1=max(c['y']+c['h'] for c in l5)+80; x1=max(c['x']+c['w'] for c in l5)+80
n,lab,st,cen=cv2.connectedComponentsWithStats(mask[y0:y1,:x1])
cs=[dict(x=int(st[i][0]),y=int(st[i][1])+y0,w=int(st[i][2]),h=int(st[i][3])) for i in range(1,n) if st[i][4]>120]
cs.sort(key=lambda c:c['x'])
print('line5 comps',len(cs),[ (c['w'],c['h']) for c in cs])
raw[4]=cs
final=[]
for li,(cs,ref) in enumerate(zip(raw,LINES)):
    assert len(cs)==len(ref),(li,len(cs),len(ref))
    final.append([dict(x=c['x'],y=c['y'],w=c['w'],h=c['h'],g=t) for c,t in zip(cs,ref)])
json.dump(final,open('../results/glyph_boxes.json','w'))
print('ok', [len(l) for l in final])
# NOTE: line 5 was then re-segmented with a looser threshold ((b-r)>22, area>300, close 11x11)
# because the pale first I was lost; its boxes were patched into results/glyph_boxes.json.
