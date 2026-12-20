# Group ink components into text lines (by vertical centre) and words (by x gaps); print a summary.
import json, sys
comps = [c for c in json.load(open(sys.argv[1])) if c['x'] > 450]
bands = [(760,975),(880,1015),(1020,1200),(1170,1310),(1290,1460),(1390,1540),(1660,1850),(1840,1975),(1950,2065),(2030,2200),(2330,2600),(2600,2800),(2920,3130),(3110,3300)]
used=set()
for bi,(y0,y1) in enumerate(bands):
    row=[]
    for c in comps:
        cy=c['y']+c['h']/2
        if y0<=cy<y1 and c['id'] not in used:
            row.append(c)
    for c in row: used.add(c['id'])
    row.sort(key=lambda c:c['x'])
    s=' '.join(f"{c['id']}:{c['x']}-{c['x']+c['w']}/{c['y']}-{c['y']+c['h']}" for c in row)
    print(bi, len(row)); print('   ', s)
print('unused', [ (c['id'],c['x'],c['y'],c['w'],c['h']) for c in comps if c['id'] not in used])
