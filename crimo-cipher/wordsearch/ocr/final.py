"""Step 8: build final grids: unanimous automatic reads + manual overrides."""
import json
import pickle
from extract import SCRATCH

C = pickle.load(open(SCRATCH + '/consensus.pkl', 'rb'))
N = pickle.load(open(SCRATCH + '/cnn.pkl', 'rb'))
MAN = {k: v for k, v in json.load(open(__file__.replace('final.py', 'manual_overrides.json'))).items()
       if not k.startswith('_')}


def kpair(pz):
    kA = 1 if pz == 1 else pz // 2 + 1
    return kA, kA + 18


def build():
    grids = {}
    unresolved = []
    for pz, d in sorted(C.items()):
        kA, kB = kpair(pz)
        rows = []
        for r in range(d['R']):
            row = ''
            for c in range(d['K']):
                key = '%d:%d,%d' % (pz, r, c)
                reads = {d['A'][r][c], d['B'][r][c], N[(kA, pz, r, c)][0], N[(kB, pz, r, c)][0]}
                if key in MAN:
                    row += MAN[key]
                elif len(reads) == 1:
                    row += reads.pop()
                else:
                    unresolved.append((pz, r, c, reads))
                    row += '?'
            rows.append(row)
        grids[pz] = rows
    return grids, unresolved


if __name__ == '__main__':
    g, u = build()
    print('unresolved', u)
    pickle.dump(g, open(SCRATCH + '/final_grids.pkl', 'wb'))
