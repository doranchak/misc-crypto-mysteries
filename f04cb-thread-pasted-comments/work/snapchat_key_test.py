#!/usr/bin/env python3
"""Decrypt every 16-byte window of nzl7517's bytes (Windows-1252 reading) with
the static AES-128-ECB key early Snapchat clients used for media
(M02cnQ51Ji97vwT4, published by Adam Caudill 2012 / Gibson Security 2013).
Needs pycryptodome.  Writes results/snapchat_key_test.txt"""
import os
from Crypto.Cipher import AES
HERE = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(HERE, '..', 'src', 'nzl7517_body.txt')).read()
by = bytearray()
for c in t:
    try: by += c.encode('cp1252')
    except UnicodeEncodeError: by += b'?'
aes = AES.new(b'M02cnQ51Ji97vwT4', AES.MODE_ECB)
rows = []
for i in range(len(by) - 15):
    p = aes.decrypt(bytes(by[i:i + 16]))
    rows.append((sum(32 <= x < 127 for x in p), p.count(0), i, p))
rows.sort(key=lambda r: -(r[0] + r[1]))
out = [f"{len(rows)} windows decrypted; random 16 bytes average {16*95/256:.1f} printable",
       "best 5 (printable, zero bytes, offset, plaintext hex):"]
out += [f"  {r[0]:2d} {r[1]} {r[2]:3d} {r[3].hex()}" for r in rows[:5]]
out.append(f"mean printable per window: {sum(r[0] for r in rows)/len(rows):.2f}")
open(os.path.join(HERE, '..', 'results', 'snapchat_key_test.txt'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
