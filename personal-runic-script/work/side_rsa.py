"""Side puzzle in the same thread (deleted commenter, 2020-09-11): zero-width characters + '90952775100967'.
The 200 invisible characters use the 4-symbol set of 330k's 'Unicode Steganography with Zero-Width Characters'
tool (U+200C, U+200D, U+202C, U+FEFF = base-4 digits 0-3, 8 digits per character)."""
import json, sys
d = json.load(open(sys.argv[1]))
body = [c for c in d['comments'] if c['thingid'] == 't1_g4uraci'][0]['body']
digit = {'\u200c': '0', '\u200d': '1', '\u202c': '2', '\ufeff': '3'}
q = ''.join(digit[ch] for ch in body if ch in digit)
hidden = ''.join(chr(int(q[i:i + 8], 4)) for i in range(0, len(q), 8))
print('hidden text:', hidden)
n = 118735913353201; e = 65537; c = int(''.join(ch for ch in body if ch.isdigit()))
assert 3301 ** 4 == n
phi = 3301 ** 3 * 3300; dkey = pow(e, -1, phi); m = pow(c, dkey, n)
print('c =', c, ' n = 3301^4 ', ' d =', dkey, ' m =', m, ' ->', bytes.fromhex(format(m, 'x')).decode())
