"""Content test: the July 26, 1970 letter says "The Mt. Diablo Code concerns Radians & #
inches along the radians". Generate bomb-location sentences of exactly 32 letters from
templates (numbers, inches, radians, Mt. Diablo...) and count how many are consistent with
the Z32 under (a) a free homophonic key (only the 3 repeated glyphs constrain), (b) the
extra ties of H9/H10, and (c) the Z340 / Z408 keys (letters that would have to differ)."""
import itertools, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zdata import *

NUM = 'ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT NINE TEN ELEVEN TWELVE'.split()
ORD = 'FIRST SECOND THIRD FOURTH FIFTH SIXTH'.split()
PRE = ['', 'THE BOMB IS ', 'BOMB IS ', 'IT IS ', 'DIG ', 'GO ', 'I BURIED IT ', 'BURIED ', 'LOOK ', 'IT IS SET ', 'SET ',
       'MY BOMB IS ', 'THE BOMB IS SET ', 'YOU WILL FIND IT ', 'FIND IT ', 'IT LIES ', 'WALK ', 'MEASURE ', 'COUNT ',
       'ITS ', 'IT IS BURIED ', 'BOMB ', 'THE BOMB ', 'DIG UP ', 'DIG AT ', 'I SET IT ', 'IT IS HID ', 'HIDDEN ']
CORE = [
    '{n} INCHES ALONG RADIAN {m}', '{n} INCHES ON RADIAN {m}', '{n} INCH ALONG RADIAN {m}', '{n} INCHES UP RADIAN {m}',
    'ALONG RADIAN {m} {n} INCHES', 'RADIAN {m} THEN {n} INCHES', '{n} INCHES ALONG {m} RADIANS', 'RADIAN {m} {n} INCHES', '{n} INCHES ALONG THE {o} RADIAN',
    'ON RADIAN {m} AT {n} INCHES', '{n} INCHES OUT ON RADIAN {m}', '{n} POINT {k} INCHES ON RADIAN {m}',
    'AT RADIAN {m} {n} INCHES OUT', '{n} RADIANS {k} INCHES', 'RADIAN {m} AND {n} INCHES', '{n} INCHES {m} RADIANS',
]
SUF = ['', ' FROM ZERO', ' FROM MT DIABLO', ' FROM DIABLO', ' NORTH', ' EAST', ' WEST', ' SOUTH', ' FROM THE TOP', ' FROM MAG N',
       ' FROM THE PEAK', ' OF MT DIABLO', ' FROM THE CROSS', ' FROM CENTER', ' OUT', ' DOWN', ' DEEP', ' AWAY', ' FROM HERE', ' ON MAP']
TIES = {'free': [(0, 25), (1, 31), (5, 13)]}
TIES['H9'] = TIES['free'] + [(4, 23)]
TIES['H10'] = TIES['free'] + [(4, 23), (4, 11)]


def gen():
    out = set()
    for pre, core, suf in itertools.product(PRE, CORE, SUF):
        for n, m, k, o in itertools.product(NUM, NUM[:6], NUM, ORD):
            s = (pre + core.format(n=n, m=m, k=k, o=o) + suf)
            if len(s.replace(' ', '')) == 32:
                out.add(s)
    return sorted(out)


def main():
    sents = gen()
    res = {'templates_32': len(sents)}
    for name, ties in TIES.items():
        ok = [s for s in sents if all(s.replace(' ', '')[a] == s.replace(' ', '')[b] for a, b in ties)]
        res[name] = {'count': len(ok), 'examples': ok[:25]}
    for kn, key in (('Z340', K340), ('Z408', K408)):
        best = []
        for s in sents:
            p = s.replace(' ', '')
            if not all(p[a] == p[b] for a, b in TIES['free']):
                continue
            mism = sum(1 for i, g in enumerate(Z32) if g in key and key[g] != p[i])
            best.append((mism, s))
        best.sort()
        res[kn] = {'min_mismatch': best[0][0] if best else None, 'best': best[:5],
                   'known_positions': sum(1 for g in Z32 if g in key)}
    json.dump(res, open(os.path.join(HERE, 'results', 'radians.json'), 'w'), indent=1)
    print(json.dumps({k: (v if not isinstance(v, dict) else {a: b for a, b in v.items() if a != 'examples'}) for k, v in res.items()}, indent=1))
    print(res['free']['examples'][:12])


if __name__ == '__main__':
    main()
