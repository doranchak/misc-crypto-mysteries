"""Numecla (u/elmaxi95xd) decoder: QWERTY keyboard-position cipher.
plain digit d  -> key directly below digit d on the number row (top letter row QWERTYUIOP)
dA            -> d-th key of the row that contains A (ASDFGHJKL)
dB            -> d-th key of the row that contains B (ZXCVBNM)
"""
import re, sys
ROWS = {'': 'qwertyuiop', 'A': 'asdfghjkl', 'B': 'zxcvbnm'}
DIG = '1234567890'

def dec_token(tok):
    d, r = tok[0], tok[1:]
    return ROWS[r][DIG.index(d)]

def decode(ct):
    return re.sub(r'\d[AB]?', lambda m: dec_token(m.group()), ct)

def encode(pt):
    inv = {}
    for r, row in ROWS.items():
        for i, ch in enumerate(row):
            inv[ch] = DIG[i] + r
    return ''.join(inv.get(c.lower(), c) for c in pt)

if __name__ == '__main__':
    ct = open(sys.argv[1]).read()
    pt = decode(ct)
    print(pt)
    # round-trip check
    assert encode(pt) == ct, 'round trip failed'
    print('round-trip OK')
    print('key table:')
    for r, row in ROWS.items():
        print(' '.join(f'{DIG[i]}{r}={c.upper()}' for i, c in enumerate(row)))
