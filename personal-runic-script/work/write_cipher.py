"""Write the rune text as solver input: one phrase per line (split at the punctuation marks), tokens space-separated."""
import sys
sys.path.insert(0, 'work')
from transcript import TOKENS, PUNCT
seq = [t for l in TOKENS for t in l]
phr = []; cur = []
for t in seq:
    if t in PUNCT:
        if cur: phr.append(cur); cur = []
    else: cur.append(t)
if cur: phr.append(cur)
open('results/cipher_phrases.txt', 'w').write('\n'.join(' '.join(p) for p in phr) + '\n')
print([len(p) for p in phr])
