#!/usr/bin/env python3
"""Hack Across America 2013 challenge coin: the whole solution chain, reproduced.

1. WEP-64 key from the Hak5 slogan  -> 32D274BD48 (the code on the HAK5 brick)
2. AES-256-CBC (OpenSSL "Salted__", EVP_BytesToKey MD5) of the front ciphertext with that key
3. ZIP-code one-time pad (digit pairs mod 26) on the back letters
4. Babylonian numerals + clock positions -> coordinates of the brick house

Pure Python, no third-party packages (aes.py and wep.py sit beside this file).
Run:  python3 haa_solve.py
"""
import base64, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aes, wep

# 1. WEP-64 passphrase key generation (Neesus Datacom algorithm)
keys = wep.wep64('trust your technolust')
print('WEP-64 keys of "trust your technolust":', keys)
key = keys[0]
assert key == '32D274BD48'

# 2. Front of the coin: two lines of Base64, the second printed upside down.
#    Readings of the ambiguous relief glyphs were fixed by brute force on the
#    CBC padding (see haa_block2_brute.py).
L1 = 'U2FsdGVkX19j+07Yg/IuLAXxN8GmCyLiD'
L2 = 'U/bDhmo2ZqygAwDWvZOWfT1c3OIvHSO'
raw = base64.b64decode(L1 + L2)
assert raw[:8] == b'Salted__'
salt, ct = raw[8:16], raw[16:]
k, iv = aes.evp(key.encode(), salt)          # EVP_BytesToKey, MD5, 1 round: 32-byte key + 16-byte IV
pt = aes.cbc_dec(k, iv, ct)
pt = pt[:-pt[-1]]                             # PKCS#7
print('salt', salt.hex(), '-> AES-256-CBC plaintext:', pt.decode())
assert pt == b'EEF5204D6A.COM/32D274BD48/HAA'

# 3. Back of the coin: ZIP codes = one-time pad, two digits at a time, mod 26, C = P + K
ZIPS = ('33441 28782 23185 23188 21401 91019 07030 10001 15627 13602 '
        '48201 45201 38343 65583 73101 87124 85283 92116 94104').split()
digits = ''.join(ZIPS)
pad = [int(digits[i:i + 2]) % 26 for i in range(0, len(digits) - 1, 2)]

def otp(text, sign):
    out, j = [], 0
    for c in text:
        if c.isalpha():
            out.append(chr((ord(c.upper()) - 65 + sign * pad[j]) % 26 + 65)); j += 1
        else:
            out.append(c)
    return ''.join(out)

ct_back = 'HSDWE QZORZNCG YGLWXO GDEK'
print('pad (pair mod 26):', pad[:23])
print('back letters', ct_back, '->', otp(ct_back, -1))
assert otp(ct_back, -1) == 'AARNA THOMPSON ONETWO FOUR'   # grouping as on the coin
# Hint found at eef5204d6a.com (per Hak5): "ZWP '/QWAOE/MCYKB'/C"
print('hint', "ZWP '/QWAOE/MCYKB'/C", '->', otp("ZWP '/QWAOE/MCYKB'/C", -1))

# 4. Clocks on the degree ring (38 deg, inverted at 122 deg) + sexagesimal numerals
lat = 38 + 14 / 60 + 5 / 3600
lon = -(122 + 38 / 60 + 33 / 3600)
print(f'38 14 05 N, 122 38 33 W = {lat:.6f}, {lon:.4f}  (TWiT Brick House, Petaluma CA)')
