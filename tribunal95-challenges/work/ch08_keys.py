"""Ch8: try many Blowfish keys (ECB, CBC IV=0, CBC IV=first block) on the 136-byte ciphertext."""
import sys, re; sys.path.insert(0, sys.argv[1])
from blowfish import Blowfish
t = open(sys.argv[2]).read()
L = [l.strip() for l in t.split('\n') if l.startswith('    ') and l.strip()][0]
num = L.split()[0]
s = ''.join(chr(int(num[i:i+3])) for i in range(0, len(num), 3))
s = s[:s.index(' CLUE')]
tri = {n*(n+1)//2 for n in range(1, 40)}
ct = bytes.fromhex(''.join(c for i, c in enumerate(s, 1) if i not in tri))
words = set(re.findall(r"[A-Za-z0-9']+", t))
base = ['puzzle', 'blowfish', 'hsifwolb', 'termials', 'termial', 'skey', 's key', 's', 'S/KEY', 'shift',
        'tribunal95', 'tribunal', 'challenge 8', 'challenge8', 'i followed the rules', 'v sbyybjrq gur ehyrf',
        'happy hunting', 'clue', 'hint', 'key', 'secret', 'password', 'elzzup', 'puzzle...', 'blowfish-puzzle',
        'hsifwolb-puzzle', 'clue:hsifwolb-puzzle...', 'codes', 'reddit', 'threes', 'good things come in threes']
cands = set()
for w in list(words) + base:
    for v in (w, w.lower(), w.upper(), w.capitalize(), w[::-1], w.replace(' ', '')):
        cands.add(v)
shiftmap = dict(zip("1234567890-=[];',./`", '!@#$%^&*()_+{}:"<>?~'))
for w in list(cands):
    cands.add(''.join(shiftmap.get(ch, ch.upper()) for ch in w))
best = []
for k in sorted(cands):
    if not k or len(k) > 56: continue
    bf = Blowfish(k.encode())
    for mode, pt in (('ecb', bf.decrypt_ecb(ct)), ('cbc0', bf.decrypt_cbc(ct)), ('cbcIV', bf.decrypt_cbc(ct[8:], ct[:8]))):
        pr = sum(32 <= b < 127 or b in (9, 10, 13) for b in pt) / len(pt)
        best.append((pr, k, mode, pt))
best.sort(reverse=True)
print(len(cands), 'keys tried')
for pr, k, mode, pt in best[:5]:
    print(round(pr, 2), repr(k), mode, pt[:60] if pr > 0.8 else '')
