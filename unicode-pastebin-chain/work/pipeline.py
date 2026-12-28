"""Full decode + re-encode of the r/Decoders ov3rkr "Help with Unicode + More" challenge.
Usage: python3.11 -I pipeline.py <x0Ehr8Vj.txt> <results dir>
Layers (outermost first):
  L0 pastebin text  -> 'U+hh' tokens -> L1 text
  L1                -> 'U+hh' tokens -> L2 (184 chars, substituted Base32)
  L2  -> letter substitution (key below) -> L3 standard Base32 (A-Z2-7)
  L3  -> Base32 decode -> L4 Swedish spelling-alphabet words
  L4  -> first letters, '(mellanslag)' = space -> plaintext
"""
import sys, re, base64, json, os

# cipher symbol -> standard Base32 letter (found by annealing, see sa_base32.py)
SUB_CIPHER = 'YXbVUTSRtPONMLKJIHGFEDCBAZ'   # image of plain A..Z ; R unobserved (inferred from the pattern)
PLAIN      = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
ENC = dict(zip(PLAIN, SUB_CIPHER))
DEC = {c: p for p, c in ENC.items()}
SWEDISH = dict(A='Adam', B='Bertil', C='Caesar', D='David', E='Erik', F='Filip', G='Gustav', H='Helge',
               I='Ivar', J='Johan', K='Kalle', L='Ludvig', M='Martin', N='Niklas', O='Olof', P='Petter',
               Q='Qvintus', R='Rudolf', S='Sigurd', T='Tore', U='Urban', V='Viktor', W='Wilhelm',
               X='Xerxes', Y='Yngve', Z='Zäta')
SPACE_WORD = '(mellanslag)'

def from_codepoints(t):
    toks = t.split()
    assert all(re.fullmatch(r'U\+[0-9A-F]+', x) for x in toks)
    return ''.join(chr(int(x[2:], 16)) for x in toks)

def to_codepoints(t):
    return ' '.join('U+%X' % ord(c) for c in t)

def decode(L0):
    L1 = from_codepoints(L0)
    L2 = from_codepoints(L1)
    L3 = ''.join(DEC.get(c, c) for c in L2)
    L4 = base64.b32decode(L3).decode('ascii')
    words = L4.split(' ')
    rev = {v: k for k, v in SWEDISH.items()}
    plain = ''.join(' ' if w == SPACE_WORD else rev[w] for w in words)
    return dict(L0=L0, L1=L1, L2=L2, L3=L3, L4=L4, plain=plain)

def encode(plain):
    L4 = ' '.join(SPACE_WORD if ch == ' ' else SWEDISH[ch] for ch in plain.upper())
    L3 = base64.b32encode(L4.encode('ascii')).decode()
    L2 = ''.join(ENC.get(c, c) for c in L3)
    L1 = to_codepoints(L2)
    L0 = to_codepoints(L1)
    return L0

if __name__ == '__main__':
    L0 = open(sys.argv[1]).read()
    r = decode(L0)
    for k in ['L1', 'L2', 'L3', 'L4']:
        print(k, len(r[k]), r[k][:90] + ('...' if len(r[k]) > 90 else ''))
    print('PLAINTEXT:', r['plain'])
    again = encode(r['plain'])
    print('re-encode identical to pastebin:', again == L0)
    os.makedirs(sys.argv[2], exist_ok=True)
    json.dump({k: v for k, v in r.items()}, open(os.path.join(sys.argv[2], 'layers.json'), 'w'), indent=1, ensure_ascii=False)
    with open(os.path.join(sys.argv[2], 'plaintext.txt'), 'w') as f:
        f.write(r['L4'] + '\n' + r['plain'] + '\n')
