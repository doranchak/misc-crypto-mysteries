"""Write the compact folded-state data used by index.html (results/crane_page_data.js)
and the downscaled texture image. usage: export_page_data.py state.json puzzle.png outdir"""
import sys, json
import numpy as np, cv2
st = json.load(open(sys.argv[1])); out = sys.argv[3]
verts = st['verts']; faces = st['faces']
T = [np.array(t) for t in st['T']]
TOP = [10, 13, 14, 23, 25, 26, 33, 39, 45]; BOT = [3, 5, 7, 17, 19, 21, 31, 37, 49]
edges = []
seen = set()
for a, b, e, asg in st['adj']:
    k = tuple(sorted(e))
    if k not in seen:
        seen.add(k); edges.append([k[0], k[1], asg])
for f in faces:
    for i in range(len(f)):
        k = tuple(sorted((f[i], f[(i + 1) % len(f)])))
        if k not in seen:
            seen.add(k); edges.append([k[0], k[1], 'B'])
data = {
    'verts': [[round(x, 6), round(y, 6)] for x, y in verts],
    'faces': faces,
    'T': [[round(t[0, 0], 6), round(t[1, 0], 6), round(t[0, 1], 6), round(t[1, 1], 6), round(t[0, 2], 6), round(t[1, 2], 6)] for t in T],
    'flip': st['flip'],
    'order': st['global_order'],
    'sideA': TOP, 'sideB': BOT,
    'edges': edges,
}
open(f'{out}/crane_page_data.js', 'w').write('const CRANE = ' + json.dumps(data, separators=(',', ':')) + ';\n')
img = cv2.imread(sys.argv[2])
small = cv2.resize(img, (1200, 1200), interpolation=cv2.INTER_AREA)
cv2.imwrite(f'{out}/puzzle_1200.png', small)
print(len(faces), 'faces', len(edges), 'edges')
