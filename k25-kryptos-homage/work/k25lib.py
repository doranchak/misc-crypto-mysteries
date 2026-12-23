"""Shared helpers for the K+25 analysis."""
import string
AZ = string.ascii_uppercase
CT = ''.join(open(__file__.replace('work/k25lib.py', 'results/ciphertext_810.txt')).read().split())
assert len(CT) == 810
K1 = CT[0:81]; K2 = CT[81:243]; K3 = CT[243:486]; K4 = CT[486:810]
K4D = K4[0::2]; K4P = K4[1::2]   # dark (walnut) = odd panel positions 487,489..; pale = even

def keyed(kw):
    out = ''
    for ch in kw.upper() + AZ:
        if ch in AZ and ch not in out: out += ch
    return out

def tab_decrypt(ct, key, alpha):
    """Kryptos-style tableau (Quagmire III): rows are the keyed alphabet shifted to start with the key letter."""
    return ''.join(alpha[(alpha.index(c) - alpha.index(key[i % len(key)])) % 26] for i, c in enumerate(ct))

def tab_encrypt(pt, key, alpha):
    return ''.join(alpha[(alpha.index(p) + alpha.index(key[i % len(key)])) % 26] for i, p in enumerate(pt))

def playfair_square(kw):
    a = keyed(kw.replace('J', 'I')).replace('J', '')
    return a

def playfair_decrypt(ct, kw):
    sq = playfair_square(kw)
    pos = {ch: divmod(i, 5) for i, ch in enumerate(sq)}
    out = ''
    for i in range(0, len(ct) - 1, 2):
        a, b = ct[i].replace('J', 'I'), ct[i + 1].replace('J', 'I')
        (ra, ca), (rb, cb) = pos[a], pos[b]
        if ra == rb: out += sq[ra * 5 + (ca - 1) % 5] + sq[rb * 5 + (cb - 1) % 5]
        elif ca == cb: out += sq[((ra - 1) % 5) * 5 + ca] + sq[((rb - 1) % 5) * 5 + cb]
        else: out += sq[ra * 5 + cb] + sq[rb * 5 + ca]
    return out

MORSE = {'.-':'A','-...':'B','-.-.':'C','-..':'D','.':'E','..-.':'F','--.':'G','....':'H','..':'I','.---':'J','-.-':'K','.-..':'L','--':'M','-.':'N','---':'O','.--.':'P','--.-':'Q','.-.':'R','...':'S','-':'T','..-':'U','...-':'V','.--':'W','-..-':'X','-.--':'Y','--..':'Z'}
