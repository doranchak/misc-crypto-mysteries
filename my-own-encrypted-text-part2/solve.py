"""Reproduce the solution of u/atm_711's "My own encrypted text part2." (r/ciphers 1ygx99p).

Cipher: every byte of the UTF-8 plaintext (CR LF line ends) is XORed with one of 16 masks.
Each mask is a cyclic run of adjacent bits (00, 01, 06, 0E, 18, 1C, 20, 78 and their complements).
Plaintext: Petofi Sandor, "Arany Lacinak" (1847), the second half: "Volt egy ember, nagybajuszos." to the end.

Steps
 1. raw_post.json (Arctic Shift archive of the post) -> selftext -> bytes: the poster showed the bytes
    as Windows-1250 text; undefined cp1250 bytes (81 83 88 90 98) survive as C1 control characters;
    the Reddit editor added markdown backslash escapes.
 2. Reddit artefacts: two raw LF bytes (0x0A) were doubled into paragraph breaks ("\n\n").
    Ten of the 18 bytes shown as a space were really NUL (a plaintext space XOR mask 20); the other
    eight are genuine 0x20 (C3 XOR E3, 2E XOR 0E).
 3. Plaintext = Wikisource text of the poem from "Volt egy ember" + the poster's edition variants (EDITS).
 4. Check: plaintext XOR ciphertext is one of the 16 masks at every one of the 1,177 bytes.

Run:  python3 -I solve.py
Writes ciphertext_reddit.bin, ciphertext.bin, plaintext.txt, keystream.txt, solution.json
"""
import json, re, os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(HERE, *a)

# ---- 1. post text -> bytes -------------------------------------------------------------
post = json.load(open(P('raw_post.json')))['data'][0]
s = post['selftext']
marker = 'Try to decipher it!:'
txt = s[s.index(marker) + len(marker):][2:]          # drop the "\n\n" paragraph break
escapes = collections.Counter(re.findall(r'\\(.)', txt, flags=re.S))
txt = re.sub(r'\\(.)', r'\1', txt, flags=re.S)       # undo markdown escapes
raw = bytearray()
for ch in txt:
    o = ord(ch)
    raw += bytes([o]) if o < 0xA0 else ch.encode('cp1250')
open(P('ciphertext_reddit.bin'), 'wb').write(raw)

# ---- 2. undo Reddit artefacts (LF doubling) ----------------------------------------------
cb = bytearray(raw)
lf_doubled = []
while b'\n\n' in cb:
    k = cb.index(b'\n\n'); lf_doubled.append(k); del cb[k]

# ---- 3. plaintext ----------------------------------------------------------------------
wiki = open(P('sources', 'arany_lacinak.wiki'), encoding='utf-8').read()
body = wiki[wiki.index('<poem>') + 6: wiki.index('</poem')].strip('\n')
plain = body[body.index('Volt egy ember'):].rstrip()
EDITS = [  # (Wikisource, poster's edition) -- each forced by the mask rule
    ("vederbe',", 'vederbe’,'),            # typographic apostrophe (3 UTF-8 bytes)
    ("se' rest", 'se’ rest'),
    ('Elment a kúthoz', 'elment a kúthoz'),   # lower-case after the question mark
    ('Merítette', 'Meritette'),             # short i
    ('Ott az ürge.', 'Ott az ürge,'),       # comma
]
for a, b in EDITS:
    assert plain.count(a) == 1, a
    plain = plain.replace(a, b)
pb = plain.replace('\n', '\r\n').encode('utf-8')
open(P('plaintext.txt'), 'wb').write(pb)

# ---- 4. NULs shown as spaces, then verify -------------------------------------------------
def rotl(v, s): return ((v << s) | (v >> (8 - s))) & 255
MASKS = [0x00, 0x01, 0x06, 0x0E, 0x18, 0x1C, 0x20, 0x78]
MASKS += [m ^ 0xFF for m in MASKS]
assert len(pb) == len(cb), (len(pb), len(cb))
# a cipher "space" over a plaintext space is a NUL (20 XOR 20): plaintext spaces otherwise never take
# mask 20 (expected ~10 of 127) but would take mask 00 eleven times (expected ~3)
nul_positions = [i for i in range(len(cb)) if cb[i] == 0x20 and pb[i] == 0x20]
real_spaces = [i for i in range(len(cb)) if cb[i] == 0x20 and pb[i] != 0x20]
for i in nul_positions: cb[i] = 0x00
open(P('ciphertext.bin'), 'wb').write(cb)
ks = [a ^ b for a, b in zip(pb, cb)]
bad = [i for i, k in enumerate(ks) if k not in MASKS]
assert not bad, bad
runs = {}
for L in range(1, 8):
    for st in range(8):
        runs[rotl((1 << L) - 1, st)] = (st, L)
assert all(m in runs or m in (0, 255) for m in MASKS)
open(P('keystream.txt'), 'w').write(' '.join('%02X' % k for k in ks) + '\n')
hist = collections.Counter(ks)
sol = {
    'bytes': len(cb), 'lines': plain.count('\n') + 1, 'chars': len(plain.replace('\n', '')),
    'escapes_removed': dict(escapes), 'lf_doubled_at': lf_doubled,
    'nul_shown_as_space': nul_positions, 'real_0x20': real_spaces,
    'masks': {'%02X' % m: hist[m] for m in sorted(MASKS, key=lambda m: -hist[m])},
    'mask_runs': {'%02X' % m: ({'start': runs[m][0], 'length': runs[m][1]} if m in runs else ('none' if m == 0 else 'all'))
                  for m in MASKS},
}
json.dump(sol, open(P('solution.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps(sol, ensure_ascii=False))
print(plain[:200])
