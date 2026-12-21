import sys; sys.path.insert(0, sys.argv[1])
from blowfish import Blowfish
t = open(sys.argv[2]).read()
L = [l.strip() for l in t.split('\n') if l.startswith('    ') and l.strip()][0]
num = L.split()[0]
s = ''.join(chr(int(num[i:i+3])) for i in range(0, len(num), 3))
s = s[:s.index(' CLUE')]
tri = {n*(n+1)//2 for n in range(1, 40)}
hidden = ''.join(c for i, c in enumerate(s, 1) if i in tri)
hx = ''.join(c for i, c in enumerate(s, 1) if i not in tri)
print('hidden:', hidden)
ct = bytes.fromhex(hx); print(len(ct))
for key in sys.argv[3:]:
    bf = Blowfish(key.encode())
    for mode in ('ecb', 'cbc'):
        pt = bf.decrypt_ecb(ct) if mode == 'ecb' else bf.decrypt_cbc(ct)
        printable = sum(32 <= b < 127 for b in pt) / len(pt)
        print(key, mode, round(printable, 2), pt[:140] if printable > 0.8 else '')
