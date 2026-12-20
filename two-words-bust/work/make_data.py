"""Collect everything the report's JavaScript needs into results/report_data.json."""
import json, os
MODL = next(p for p in ('../mod-l-challenge', '../../mod-l-challenge') if os.path.isdir(p))
S = json.load(open('results/hem_slots.json'))
sil = json.load(open('results/silhouette.json'))
T = json.load(open(MODL + '/results/transcription.json'))
b = {int(k): v for k, v in sil['bottom'].items()}
prof = [[x, b[x]] for x in range(150, 1051) if x in b]
G = {}
rules = {}
for line in open('results/gallery_match.txt'):
    if line.startswith('gallery'):
        name = line.split()[0]
        import re
        m = re.search(r'slot =\s*(\d+)\*i \+\s*(\d+) \(mod 28\), hem digit 0123 -> (\d{4})', line)
        rules[name] = dict(stride=int(m.group(1)), offset=int(m.group(2)), map=[int(c) for c in m.group(3)])
files = {'gallery1_triangle': 'gallery1_triangle_13wwx5b0128i1.png', 'gallery2_star': 'gallery2_star_t0c2bvc0128i1.png',
         'gallery3_ring': 'gallery3_ring_iu9piyd0128i1.png', 'gallery4_blob': 'gallery4_blob_yxjyqze0128i1.png',
         'gallery5_spiral': 'gallery5_spiral_61byhzf0128i1.png'}
for name, f in files.items():
    v = T[name]
    if 'vertices' in v:
        angs = [round(x['angle'], 2) for x in v['vertices'] if not x.get('marker')]
    else:
        angs = [round(x['angle'], 2) for x in v['slots']]
    G[name] = dict(file='src/mod-l-gallery/' + f, digits=v['levels'], angles=angs, rule=rules[name])
out = dict(hem=dict(digits=S['digits'], raw=[round(r, 3) for r in S['raw']], grid=S['grid'], baseline=S['baseline']),
           profile=prof, gallery=G)
json.dump(out, open('results/report_data.json', 'w'))
print({k: (v['rule'], len(v['angles'])) for k, v in G.items()})

# ---- canonical frame (solved): 8 x 5-bit A1Z26 letters + CRC-16/CCITT-FALSE, as 28 base-4 digits
import numpy as np
def crc16(data):
    c = 0xFFFF
    for x in data:
        c ^= x << 8
        for _ in range(8): c = ((c << 1) ^ 0x1021) & 0xFFFF if c & 0x8000 else (c << 1) & 0xFFFF
    return c
TEXT = 'BREAK ME'
bits = ''.join(format(0 if ch == ' ' else ord(ch) - 64, '05b') for ch in TEXT) + format(crc16(TEXT.encode()), '016b')
CAN = [int(bits[i:i + 2], 2) for i in range(0, 56, 2)]
def rule(A, B):
    for s in range(1, 28):
        if np.gcd(s, 28) != 1: continue
        for o in range(28):
            f = {}; ok = True
            for i in range(28):
                if f.setdefault(A[i], B[(s * i + o) % 28]) != B[(s * i + o) % 28]: ok = False; break
            if ok and len(set(f.values())) == 4: return dict(stride=s, offset=o, map=[f[d] for d in range(4)])
out['canonical'] = dict(digits=CAN, crc=crc16(TEXT.encode()), hem_rule=rule(CAN, S['digits'][2:30]),
                        gallery_rules={n: rule(CAN, G[n]['digits']) for n in G})
json.dump(out, open('results/report_data.json', 'w'))
print(out['canonical'])
