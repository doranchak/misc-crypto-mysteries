"""Turn the beam-search result into the equivalent key and decrypt the whole challenge end to end.
Equivalent key: 'canonical' code->letter table (letter = ring position of the code, A=0) + Vigenere key, standard tabula.
Writes results/solution.json."""
import json, os, re, collections
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(HERE)
L = json.load(open(R + '/results/layers.json'))
line = open(R + '/results/beam_best_line.txt').read().split()
pos = list(map(int, line[line.index('pos') + 1].split(','))); key = list(map(int, line[line.index('key') + 1].split(',')))
codes = sorted(L['placeholder'])                       # placeholder index -> code
code_to_letter = {codes[i]: chr(65 + pos[i]) for i in range(26)}
KEY = ''.join(chr(65 + k) for k in key)
# end-to-end: cover text -> bits -> groups -> letters (canonical) -> untranspose -> reverse -> Vigenere decrypt
text = open(R + '/src/cover_text.txt', encoding='utf-8').read()
bits = ''.join('1' if c.isupper() else '0' for c in text if c.isalpha())
groups = [bits[i:i + 10] for i in range(0, len(bits) - 9, 10)]
while groups[-1] == '0' * 10: groups.pop()
words, cur = [], ''
for g in groups:
    if g == L['sep']: words.append(cur); cur = ''
    else: cur += '.' if g == L['null'] else code_to_letter[g]
words.append(cur)
SEPH = ['KETER', 'BINAH', 'HOKMA', 'GEVURAH', 'HESED', 'TIFERET', 'NETZAH', 'HOD', 'YESOD', 'MALKUT']
def untr(w, k):
    n = len(k); r = len(w) // n; o = sorted(range(n), key=lambda i: (k[i], i)); g = [[None] * n for _ in range(r)]; x = 0
    for c in o:
        for i in range(r): g[i][c] = w[x]; x += 1
    return ''.join(''.join(row) for row in g).replace('.', '')
vig = [untr(w, SEPH[i // 10])[::-1] for i, w in enumerate(words)]
out = []; j = 0
for w in vig:
    s = ''
    for ch in w: s += chr((ord(ch) - 65 - key[j % 36]) % 26 + 97); j += 1
    out.append(s)
pt = ' '.join(out)
# per-column alphabets: placeholder -> plaintext letter for each key position
colalpha = [''.join(chr(97 + (pos[i] - key[c]) % 26) for i in range(26)) for c in range(36)]
ring = [None] * 26
for i, p in enumerate(pos): ring[p] = i
sol = dict(plaintext=pt, words=out, key=KEY, key_shifts=key, code_to_letter=code_to_letter,
           ring_codes=[codes[i] for i in ring], ring_placeholders=''.join(chr(97 + i) for i in ring),
           column_alphabets=colalpha, dp_score=float(line[line.index('dp') + 1]), q4_score=float(line[line.index('q4') + 1]),
           anchors={'codes': ['h', 'k', 'l'], 'arrangement': int(line[1]), 'offsets': [0, 1, 22]})
json.dump(sol, open(R + '/results/solution.json', 'w'), indent=1)
open(R + '/results/plaintext.txt', 'w').write(pt + '\n')
print(pt); print('key', KEY)
print('equivalent table (letter=code):', ' '.join(f'{v}={k}' for k, v in sorted(code_to_letter.items(), key=lambda x: x[1])))
