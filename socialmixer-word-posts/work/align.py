"""Learn word values from known plaintext aligned to words (nibble-level), iterating to a fixed point."""
import sys, json, itertools
sys.path.insert(0, sys.argv[0].rsplit('/', 1)[0])
from smcode import *

def try_align(words, val, inv, s, nib_off):
    """Plaintext bytes s placed starting at nibble offset nib_off of field `words`.
    Return (agree, conflict, newpairs) for words whose 3 nibbles are fully covered."""
    pn = s.hex()
    agree = conflict = 0; new = {}
    for wi, w in enumerate(words):
        a = wi * 3 - nib_off
        if a < 0 or a + 3 > len(pn): continue
        v = int(pn[a:a+3], 16)
        if w in val:
            if val[w] == v: agree += 1
            else: conflict += 1
        elif w in new and new[w] != v: conflict += 1
        elif v in inv and inv[v] != w: conflict += 1
        else: new[w] = v
    # injectivity within new
    rev = {}
    for w, v in new.items():
        if v in rev and rev[v] != w: conflict += 1
        rev[v] = w
    return agree, conflict, new
