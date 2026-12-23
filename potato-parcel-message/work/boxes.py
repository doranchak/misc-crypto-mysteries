#!/usr/bin/env python3
"""Hand-placed boxes for the 40 signs (pixels of the 1498x890 photo). Writes img/potato.jpg, results/boxes.json
and an overlay for checking.  usage: python3.11 -I boxes.py <report dir> <overlay.png>"""
import sys, json
from PIL import Image, ImageDraw
CT="QUXMIFIPVVIGU1BVRCBBUKUGQKVMTO5HIFRPIFVT"
B=[(186,272,292,412),(288,284,392,410),(392,290,496,424),(486,298,628,434),(628,298,664,426),(680,308,760,442),(760,312,796,444),(796,320,862,462),(860,332,940,464),(938,346,1024,472),(1030,360,1064,484),(1068,372,1154,506),(1156,386,1238,514),(1238,402,1318,538),(1312,410,1370,546),
(134,424,192,562),(194,434,262,572),(256,436,322,584),(324,448,406,586),(408,456,490,600),(490,466,564,606),(572,464,652,608),(654,480,740,614),(746,488,832,612),(828,498,932,634),(922,494,1002,644),(1010,510,1092,640),(1090,520,1200,662),(1204,542,1292,674),(1278,540,1352,656),
(138,558,210,664),(196,584,280,684),(264,590,320,696),(318,600,400,706),(400,606,494,714),(478,604,554,716),(556,618,602,718),(592,620,680,722),(676,628,752,726),(756,630,860,738)]
d=sys.argv[1]; im=Image.open(d+'/src/reddit-image/5pzj5gmnwcb81.png').convert('RGB')
im.save(d+'/img/potato.jpg',quality=86)
json.dump([dict(i=i,sign=c,box=b) for i,(c,b) in enumerate(zip(CT,B))],open(d+'/results/boxes.json','w'))
o=im.copy(); dr=ImageDraw.Draw(o)
for i,b in enumerate(B):
    dr.rectangle(b,outline=[(255,60,60),(60,200,255),(255,230,0)][i%3],width=2)
o.crop((90,240,1450,760)).save(sys.argv[2])
