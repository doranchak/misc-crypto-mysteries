"""Verified solution of r/codes 1ywtlz5 'Classical Cipher' (u/TTFH3500).
Quagmire III, alphabet keyword GIRASOL, period key SUN (indicator under the first letter of
the keyed alphabet, i.e. shift = position of the key letter in the keyed alphabet).
'?' passes through and takes no key position. The key skips 2 positions before letter 86
and 1 position before letter 185 (0-based letter indices) - the poster's
"3 missing characters (total) at 2 positions".
Run: /opt/homebrew/bin/python3.11 solve.py  -> ../results/solution.json
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def keyed(kw):
    out = ''
    for c in kw + A:
        if c not in out: out += c
    return out
K = keyed('GIRASOL')
KEY = 'SUN'
SLIPS = {86: 2, 185: 1}          # letter index -> extra key steps taken just before it
ct = open(os.path.join(HERE, 'ct.txt')).read().strip()

def key_positions(nletters, slips):
    pos, k = [], 0
    for i in range(nletters):
        k += slips.get(i, 0)
        pos.append(k % len(KEY)); k += 1
    return pos

def run(text, mode, slips=SLIPS):
    letters = [c for c in text if c.isalpha()]
    kp = key_positions(len(letters), slips)
    out, i = [], 0
    for c in text:
        if not c.isalpha(): out.append(c); continue
        s = K.index(KEY[kp[i]])
        out.append(K[(K.index(c) + (s if mode == 'enc' else -s)) % 26]); i += 1
    return ''.join(out)

if __name__ == '__main__':
    pt = run(ct, 'dec')
    back = run(pt, 'enc')
    assert back == ct, 'round trip failed'
    letters = ct.replace('?', '')
    segs = [(0, 85), (86, 184), (185, len(letters) - 1)]
    res = {'keyed_alphabet': K, 'period_key': KEY, 'shifts': [K.index(c) for c in KEY],
           'slips_before_letter_index': SLIPS, 'plaintext_raw': pt,
           'segments_letter_index': segs,
           'key_phase_of_letter_0_of_each_segment': [key_positions(len(letters), SLIPS)[a] for a, b in segs],
           'roundtrip_ok': back == ct}
    json.dump(res, open(os.path.join(HERE, '..', 'results', 'solution.json'), 'w'), indent=1)
    print(K, [K.index(c) for c in KEY], 'roundtrip', back == ct)
    print(pt)
