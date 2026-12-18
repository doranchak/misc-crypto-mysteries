"""Bootstrap the word->12-bit table from the OpenPGP ASCII-armour header/footer (GnuPG v1)."""
import sys, json
sys.path.insert(0, 'work')
from smcode import *
from align import try_align
msgs = load_messages(sys.argv[1])
hdr = b'-----BEGIN PGP MESSAGE-----\nVersion: GnuPG v1\n\nhQ'
W0 = next(f for m in msgs for f in m['fields'] if f[:4] == ['fais', 'Haye', 'fais', 'hemm'])
b = bits_of(hdr)
val = {}
for i in range(len(b) // 12):
    w = W0[i]; v = int(b[12*i:12*i+12], 2)
    assert val.get(w, v) == v, (w, v)
    val[w] = v
# zero padding at the end of a field: L%3==1 -> '\n',0,0 ; L%3==2 -> '-','\n',0
cands = [hdr, b'\n-----END PGP MESSAGE-----\n', b'-----\n\x00\x00', b'-----\n\x00']
stats = []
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
json.dump(val, open(sys.argv[2], 'w'), indent=0, sort_keys=True)
print(' '.join(f'{w}={v:03x}' for w, v in sorted(val.items(), key=lambda kv: kv[1])))
