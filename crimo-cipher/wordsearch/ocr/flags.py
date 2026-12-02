"""List cells where the four reads (kNN/CNN x puzzle-page/solution-page) are
not unanimous, or the CNN is unsure; write review montages."""
import pickle
from extract import SCRATCH
from review import pairs_montage

C = pickle.load(open(SCRATCH + '/consensus.pkl', 'rb'))
N = pickle.load(open(SCRATCH + '/cnn.pkl', 'rb'))


def kpair(pz):
    kA = 1 if pz == 1 else pz // 2 + 1
    return kA, kA + 18


def flagged(pthr=0.5):
    out = []
    for pz, d in sorted(C.items()):
        kA, kB = kpair(pz)
        for r in range(d['R']):
            for c in range(d['K']):
                a, b = N[(kA, pz, r, c)], N[(kB, pz, r, c)]
                reads = {d['A'][r][c], d['B'][r][c], a[0], b[0]}
                if len(reads) > 1 or a[1] < pthr or b[1] < pthr:
                    out.append((pz, r, c, d['A'][r][c], d['B'][r][c], a, b))
    return out


if __name__ == '__main__':
    F = flagged()
    print(len(F))
    items = []
    for pz, r, c, ka, kb, a, b in F:
        print('P%d %d,%d knn %s/%s cnn %s %.2f (%s %.2f) / %s %.2f (%s %.2f)' % (pz, r, c, ka, kb, a[0], a[1], a[2], a[3], b[0], b[1], b[2], b[3]))
        items.append((pz, r, c, 'P%d %d,%d %s%s %s%s' % (pz, r, c, ka, kb, a[0], b[0])))
    for i in range(0, len(items), 36):
        pairs_montage(items[i:i + 36], SCRATCH + '/flag_%d.png' % (i // 36))
