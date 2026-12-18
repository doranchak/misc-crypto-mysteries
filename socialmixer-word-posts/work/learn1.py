import sys, json
sys.path.insert(0, 'work')
from smcode import *
from align import try_align
msgs = load_messages(sys.argv[1])
print('messages', len(msgs), 'fields', sum(len(m['fields']) for m in msgs))
hdr = b'-----BEGIN CERTIFICATE-----\n'
W0 = "fais Haye fais hemm Funk ANN Gath dis Fury dewy geht Goat Gin EACH Fund Haye fais Haye".split()
b = bits_of(hdr)
val = {w: int(b[12*i:12*i+12], 2) for i, w in enumerate(W0)}
cands = [b'-----BEGIN CERTIFICATE-----\n', b'\n-----END CERTIFICATE-----\n', b'-----END CERTIFICATE-----\n']
changed = True
while changed:
    changed = False
    inv = {v: w for w, v in val.items()}
    for m in msgs:
        for f in m['fields']:
            for s in cands:
                for off in range(-len(s) * 2 + 3, len(f) * 3):
                    ag, cf, new = try_align(f, val, inv, s, off)
                    if ag >= 4 and cf == 0 and new:
                        val.update(new); inv = {v: w for w, v in val.items()}; changed = True
print('known words', len(val))
json.dump(val, open('results/val_stage1.json', 'w'), indent=0, sort_keys=True)
for w, v in sorted(val.items(), key=lambda kv: kv[1]): print(f'{v:4d} {v:03x} {w}')
