"""Reproduce the solution of u/atm_711's "My own encrypted text" (r/ciphers 1yatt4j).

Cipher: every byte of the UTF-8 plaintext (CRLF line ends) has exactly ONE of its 8 bits flipped.
Plaintext: Arany Janos, Toldi, Canto I (Elso enek), whole canto.

Steps
 1. raw_post.json (Arctic Shift archive of the post) -> selftext -> bytes:
    the poster showed the bytes as Windows-1250 text; undefined cp1250 bytes (81 83 88 90 98)
    survive as C1 control characters; the Reddit editor added markdown backslash escapes.
 2. Reddit artefacts: one raw LF (0x0A) was doubled into a paragraph break, and every NUL byte
    (0x00) was shown as a space, so each 0x20 in the post is really 0x00.
 3. Plaintext = Wikisource text of Canto I + the variants this edition has (list EDITS below).
 4. Check: plaintext XOR ciphertext has exactly one bit set at every one of the 5,206 positions.

Run:  /opt/homebrew/bin/python3.11 -I solve.py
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

# ---- 2. undo Reddit artefacts ----------------------------------------------------------
cb = bytearray(raw)
lf2 = cb.index(b'\n\n'); del cb[lf2]                # a lone 0x0A became "\n\n"
nul_positions = [i for i, x in enumerate(cb) if x == 0x20]
for i in nul_positions: cb[i] = 0x00                # NUL was displayed as a space
open(P('ciphertext.bin'), 'wb').write(cb)

# ---- 3. plaintext ----------------------------------------------------------------------
wiki = open(P('sources', 'toldi_01.wiki'), encoding='utf-8').read()
body = wiki[wiki.index('<poem>') + 6: wiki.index('</poem>')]
body = re.sub(r'<ref>.*?</ref>', '', body, flags=re.S).replace("'''", '')
body = re.sub(r'^:+', '', body, flags=re.M)
body = re.sub(r'^ +', '', body, flags=re.M)          # this edition does not indent lines 5-8
body = re.sub(r'^(\d+)$', r'\1.', body, flags=re.M)  # stanza numbers carry a full stop
plain = 'TOLDI\nELSŐ ÉNEK\n' + body.strip('\n')
EDITS = [  # (Wikisource, poster's edition) -- each forced by the one-bit rule
    ('ELSŐ ÉNEK\n‚Nyomó', 'ELSŐ ÉNEK.\n,Nyomó'),       # heading full stop; low quote typed as a comma
    ('utat mutatja', 'utát mutatja'),
    ('vala.’\nIlosvai\n', 'vala.”\nIlosvai.\n'),     # closing mark: ” „ ‘ or — all fit (see AMBIGUOUS)
    ('kútágas', 'kutágas'),
    ('Szörnyű', 'Szörnyü'),
    ('Ütve ‚által', 'Ütve ,által'),
    ('jóéjszakát', 'jóéjtszakát'),
    ('lekét', 'lelkét'),                             # Wikisource typo
    ('apja: György is álnok', 'apja; György is, álnok'),
    ('szívébe', 'szivébe'),
    ('„Én paraszt', 'Én paraszt'),
    ('?” – Amit', '?” - Amit'),
    ('könnyedén', 'könnyeden'),
    ('Elvonúl a hadnép', 'Elvonul a hadnép'),
    ('mért ne jősz', 'mért nem jősz'),
]
for a, b in EDITS:
    assert plain.count(a) == 1, a
    plain = plain.replace(a, b)
pb = plain.replace('\n', '\r\n').encode('utf-8')
open(P('plaintext.txt'), 'wb').write(pb)

# ---- 4. verify -------------------------------------------------------------------------
assert len(pb) == len(cb), (len(pb), len(cb))
flips = [a ^ b for a, b in zip(pb, cb)]
bad = [i for i, f in enumerate(flips) if bin(f).count('1') != 1]
assert not bad, bad
bits = [f.bit_length() - 1 for f in flips]
open(P('keystream.txt'), 'w').write(''.join(map(str, bits)) + '\n')
i_amb = pb.index('vala.”'.encode()) + len('vala.'.encode()) + 2
AMBIGUOUS = {'byte': i_amb, 'cipher': '%02x' % cb[i_amb],
             'options': {'”': 0, '„': 1, '‘': 2, '—': 3}}
hist = collections.Counter(bits)
sol = {
    'bytes': len(cb), 'chars': len(plain.replace('\n', '\r\n')), 'lines': plain.count('\n') + 1,
    'escapes_removed': dict(escapes), 'lf_doubled_at': lf2, 'nul_shown_as_space': len(nul_positions),
    'nul_plain_bytes': dict(collections.Counter('%02x' % pb[i] for i in nul_positions)),
    'bit_histogram': {str(k): hist[k] for k in range(8)}, 'ambiguous': AMBIGUOUS,
}
json.dump(sol, open(P('solution.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps(sol, ensure_ascii=False))
print(plain[:300])
