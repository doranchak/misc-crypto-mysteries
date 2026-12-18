# Final transcription of the recovered picture (display orientation, 637x430): glyph boxes, glyph class,
# plaintext letter, word breaks; plus the key table data used by the report's JS.
import json, numpy as np
from PIL import Image
pic = np.load('results/picture_637x430.npy')
segs = json.load(open('results/segments_raw.json'))
d = json.load(open('results/glyph_lines.json'))
bms = {i: np.array(b, bool) for i, b in enumerate(d['bitmaps'])}
place = {0:1, 1:0, 2:0, 3:0, 4:0, 5:0, 6:0, 7:-1, 8:0, 9:-1, 10:2, 11:0, 12:-1, 13:0, 14:0, 15:-1, 16:0,
         17:0, 18:0, 19:0, 20:0, 21:0, 22:0, 23:0}
b17 = bms[17].copy(); b17[5:8, 4:7] = False; bms[24] = b17; place[24] = 0     # |_|  (not in text)
b14 = bms[14].copy(); b14[4:7, 4:7] = True; bms[25] = b14; place[25] = 0       # dotted box (not in text)
KEY = {19:'Y',6:'H',24:'Z',17:'I',3:'A',16:'J',21:'V',1:'E',14:'W',25:'F',20:'X',22:'G',8:'S',18:'B',
       5:'T',4:'C',11:'U',2:'D',10:'N',0:'R',7:'L',12:'P',9:'M',15:'Q',23:'K',13:'O'}
# shape names in display orientation
NAME = {19:'right+bottom', 24:'left+right+bottom', 3:'left+bottom', 21:'top+right+bottom', 14:'box', 20:'top+left+bottom',
        8:'top+right', 5:'top+left+right', 11:'top+left', 6:'right+bottom, dot', 17:'left+right+bottom, dot', 16:'left+bottom, dot',
        1:'top+right+bottom, dot', 25:'box, dot', 22:'top+left+bottom, dot', 18:'top+right, dot', 4:'top+left+right, dot',
        2:'top+left, dot', 10:'V (opens up)', 7:'> (opens left)', 9:'< (opens right)', 23:'^ (opens down)',
        0:'V, dot', 12:'>, dot', 15:'<, dot', 13:'^, dot'}
inv = {}
for k, b in bms.items(): inv[b.tobytes() + bytes(b.shape)] = k
lines = []
for L in segs:
    y0, y1 = L['y0'], L['y1']
    if y1 - y0 > 14: continue
    glyphs = []
    for (x0, x1) in L['segs']:
        sub = pic[y0:y1, x0:x1]; ys = np.nonzero(sub.any(1))[0]
        sub = sub[ys.min():ys.max()+1]
        cls = inv[sub.tobytes() + bytes(sub.shape)]
        glyphs.append({'x': int(x0), 'y': int(y0 + ys.min()), 'w': int(x1 - x0), 'h': int(sub.shape[0]), 'c': int(cls), 'p': KEY[cls]})
    lines.append(glyphs)
# bottom line (lower half hidden by the overlay): slots from last_line_partial.py + reading
CLS = {'H':6,'U':11,'M':9,'B':18,'L':7,'E':1,'D':2,'P':12,'S':8,'I':17,'V':21,'R':0,'N':10}
X0 = [5,18,32,46,62,74,101,115,129,144,170,184,200,212,226,239,267,281,294,309,325,337]
text = 'HUMBLEDEEPSILVERBUNDLE'
ambig = {1:'U/X', 10:'S/V', 13:'S/V', 17:'U/X'}
last = []
for i, (x0, ch) in enumerate(zip(X0, text)):
    c = CLS[ch]; b = bms[c]
    last.append({'x': x0, 'y': 414 + place[c], 'w': b.shape[1], 'h': b.shape[0], 'c': c, 'p': ch, 'partial': True, 'cand': ambig.get(i, ch)})
lines.append(last)
out_lines = []
for g in lines:
    words = []; cur = []
    for i, gl in enumerate(g):
        if i and gl['x'] - (g[i-1]['x'] + g[i-1]['w']) > 6:
            words.append(cur); cur = []
        cur.append(gl)
    words.append(cur)
    for wi, w in enumerate(words):
        for gl in w: gl['word'] = wi
    out_lines.append({'glyphs': g, 'plain': ' '.join(''.join(gl['p'] for gl in w) for w in words)})
for l in out_lines: print(l['plain'])
glyphs = {str(k): {'bits': [''.join('1' if v else '0' for v in row) for row in b], 'dy': place[k], 'letter': KEY[k], 'shape': NAME[k]} for k, b in bms.items()}
from collections import Counter
cnt = Counter(gl['c'] for l in out_lines for gl in l['glyphs'])
for k in glyphs: glyphs[k]['count'] = cnt.get(int(k), 0)
json.dump({'lines': out_lines, 'glyphs': glyphs}, open('results/transcription.json', 'w'))
open('results/plaintext.txt', 'w').write('\n'.join(l['plain'] for l in out_lines) + '\n')
print('glyph count', sum(cnt.values()), 'distinct', len(cnt))
