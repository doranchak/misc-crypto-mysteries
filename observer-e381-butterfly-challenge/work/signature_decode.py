# Decode the "signature" the author added to the r/ciphers 1ykprko post in an edit on 2026-12-15
# (src/post_edited_2026-12-16.json): Base64 -> 8-bit binary groups -> ASCII Morse -> hex pairs -> ASCII.
# Reproduces u/delaziu's reported result (comment 19u5tfhnawn0j). Then a few numerology checks on 24 / S385-54.
import base64, json, os, re
here = os.path.dirname(os.path.abspath(__file__))
post = json.load(open(os.path.join(here, '..', 'src', 'post_edited_2026-12-16.json')))['data'][0]
sig = re.search(r'\(([A-Za-z0-9+/=\s]+)\)', post['selftext']).group(1)
sig = re.sub(r'\s', '', sig)
print('layer 0: Base64, %d characters, ends %r' % (len(sig), sig[-12:]))
l1 = base64.b64decode(sig).decode('ascii')
groups = l1.split()
print('layer 1: %d bytes of ASCII, %d space-separated 8-bit groups; distinct groups: %s' % (len(l1), len(groups), sorted(set(groups))))
l2 = ''.join(chr(int(g, 2)) for g in groups)
print('layer 2 (binary -> ASCII):', l2)
MORSE = {'.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E', '..-.': 'F', '--.': 'G', '....': 'H', '..': 'I',
         '.---': 'J', '-.-': 'K', '.-..': 'L', '--': 'M', '-.': 'N', '---': 'O', '.--.': 'P', '--.-': 'Q', '.-.': 'R',
         '...': 'S', '-': 'T', '..-': 'U', '...-': 'V', '.--': 'W', '-..-': 'X', '-.--': 'Y', '--..': 'Z',
         '-----': '0', '.----': '1', '..---': '2', '...--': '3', '....-': '4', '.....': '5', '-....': '6',
         '--...': '7', '---..': '8', '----.': '9'}
words = [w.split() for w in l2.split('/')]
l3 = [''.join(MORSE[c] for c in w) for w in words]
print('layer 3 (Morse, "/" = word gap):', ' '.join(l3))
l4 = ''.join(chr(int(h, 16)) for h in l3)
print('layer 4 (hex -> ASCII):', l4)
print('reported by u/delaziu: S385-54  ->', 'MATCH' if l4 == 'S385-54' else 'DIFFERENT')
print()
print('Numerology on S385-54 and the reported file result 24 (nothing here is confirmed):')
code, num = l4.split('-')
d = [int(x) for x in code[1:]]
print('  first-gate rule (digit sum of the code): 3+8+5 =', sum(d), '(not 54)')
print('  S as A1Z26 = 19: 19+3+8+5 =', 19 + sum(d), '; as hex byte 0x53 = 83: 83+3+8+5 =', 83 + sum(d))
print('  products: 3*8*5 =', d[0] * d[1] * d[2], '; E381 digits 3*8*1 =', 3 * 8 * 1, '(= the reported 24)')
print('  hex digits of the signature bytes 53 33 38 35: sum =', sum(int(c, 16) for c in '53333835'))
print('  0x54 =', repr(chr(0x54)), '; 0x24 =', repr(chr(0x24)), '; 54 - 24 =', 54 - 24)
print('  E381 vs S385 as bytes:', '45 33 38 31 -> 53 33 38 35, differences', [0x53 - 0x45, 0, 0, 0x35 - 0x31])
