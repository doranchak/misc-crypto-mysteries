# Check a hypothesised plaintext against a stream: symbol -> letter multisets and conflicts
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mkstreams import V, stream
def check(which, P, show=True):
    s = stream(V[which]); assert len(P) == 340, len(P)
    m = collections.defaultdict(collections.Counter); where = collections.defaultdict(list)
    for i, (ch, p) in enumerate(zip(s, P)):
        if p != '?': m[ch][p] += 1; where[ch].append((i, p))
    conf = {ch: c for ch, c in m.items() if len(c) > 1}
    if show:
        for ch, c in sorted(conf.items()):
            print('CONFLICT', repr(ch), dict(c), where[ch])
    return m, conf
HYP = {}
HYP['v2'] = ('WELLDONECACHERYOUHAVEPROVENYOURABILITIES?OFINDYOUR'
             'PARADICEATNORTHFIFTYDEGREESFORTYFOURPOINTSEVENHUND'
             'REDANDFORTYTWOMINUTESBYEASTTHIRTEENDEGREESFIFTYNIN'
             'EPOINTEIGHTHUNDREDANDFOURMINUTES?????WHATAREYOUHUN'
             'TINGFORISHIDDENINAGAPBETWEENSTONESINTHESOUTHWESTFR'
             + '?' * 50 +
             'STONESEFILWILLEBNAEASYENONIECIDARAPDEATH')
if __name__ == '__main__':
    which = sys.argv[1]
    m, conf = check(which, HYP[which])
    key = {ch: c.most_common(1)[0][0] for ch, c in m.items()}
    s = stream(V[which])
    print(''.join(key.get(ch, '?') for ch in s))
    print('unkeyed symbols:', sorted(set(s) - set(key)))
