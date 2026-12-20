"""Shared helpers for the MBS47 puzzles: English quadgram scoring and classical ciphers."""
import os, re
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
Q = np.load(os.path.join(HERE, 'data', 'quad_en.npy'))
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

def letters(s):
    return re.sub('[^A-Z]', '', s.upper())

def qscore(s):
    """mean quadgram log-prob per quadgram (letters only); English ~ -9.5..-10.5, random ~ -15"""
    t = letters(s)
    if len(t) < 4:
        return -99.0
    a = np.frombuffer(t.encode(), dtype=np.uint8) - 65
    return float(Q[a[:-3], a[1:-2], a[2:-1], a[3:]].mean())

def caesar(s, k):
    out = []
    for c in s:
        if 'A' <= c <= 'Z': out.append(chr((ord(c) - 65 + k) % 26 + 65))
        elif 'a' <= c <= 'z': out.append(chr((ord(c) - 97 + k) % 26 + 97))
        else: out.append(c)
    return ''.join(out)

def atbash(s):
    out = []
    for c in s:
        if 'A' <= c <= 'Z': out.append(chr(90 - (ord(c) - 65)))
        elif 'a' <= c <= 'z': out.append(chr(122 - (ord(c) - 97)))
        else: out.append(c)
    return ''.join(out)

def vig(s, key, mode='vig', skip_nonletters=True):
    """decrypt: vig P=C-K, beau P=K-C, var P=C+K"""
    key = [ord(k) - 65 for k in letters(key)]
    out = []; i = 0
    for c in s:
        up = c.upper()
        if 'A' <= up <= 'Z':
            x = ord(up) - 65; k = key[i % len(key)]
            p = {'vig': x - k, 'beau': k - x, 'var': x + k}[mode] % 26
            ch = chr(p + 65)
            out.append(ch if c.isupper() else ch.lower()); i += 1
        else:
            out.append(c)
            if not skip_nonletters: i += 1
    return ''.join(out)

def rail_pattern(n, rails, offset=0):
    if rails < 2: return [0] * n
    cyc = 2 * (rails - 1)
    return [((i + offset) % cyc) if ((i + offset) % cyc) < rails else cyc - ((i + offset) % cyc) for i in range(n)]

def rail_decrypt(c, rails, offset=0):
    n = len(c); pat = rail_pattern(n, rails, offset)
    order = sorted(range(n), key=lambda i: (pat[i], i))
    out = [''] * n
    for ch, i in zip(c, order): out[i] = ch
    return ''.join(out)

def rail_encrypt(p, rails, offset=0):
    n = len(p); pat = rail_pattern(n, rails, offset)
    order = sorted(range(n), key=lambda i: (pat[i], i))
    return ''.join(p[i] for i in order)
