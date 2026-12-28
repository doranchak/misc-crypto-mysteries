"""Challenge 12 first word, retry of 26 December 2026."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
import math
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
QW = 'QWERTYUIOPASDFGHJKLZXCVBNM'
W = {}
for line in open(os.path.join(HERE, 'data', 'count_1w_top50k.txt')):
    w, c = line.split()
    if w.isalpha() and len(w) >= 4: W[w.upper()] = math.log10(int(c))
CRIBS = """NAGASAKI BINGO SPAMMIMIC PASSWORD FATMAN CITY SECRET HINT ANSWER CLUE LETTER ATBASH SHESHACH SPIRAL REVERSE VIGNERE
VIGENERE ENIGMA WELLDONE YOUWIN CONGRATS SOLVED THEEND FINISH WINNER CHALLENGE THIRTEEN TWELVE PUZZLE BLOOD TEAPOT
LAUGHTER RING WIND HIROSHIMA BABEL TRIBUNAL KEYWORD THEKEYIS THEANSWERIS THESECRET""".split()
texts = {'w': 'OFRBNINCDFBR', 'raw': 'GYKWFOFERYWK'}
texts.update({k + '_rev': v[::-1] for k, v in list(texts.items())})
texts['w_atb'] = ''.join(A[25 - A.index(c)] for c in 'OFRBNINCDFBR')
out = []
for tn, t in texts.items():
    for crib in CRIBS:
        if len(crib) > len(t): continue
        for pos in range(len(t) - len(crib) + 1):
            seg = t[pos:pos+len(crib)]
            for op in ('vig', 'beau', 'var'):
                k = ''
                for c, p in zip(seg, crib):
                    x, y = A.index(c), A.index(p)
                    k += A[{'vig': x - y, 'beau': x + y, 'var': y - x}[op] % 26]
                # periodicity score: smallest period consistent
                per = next((p for p in range(1, len(k)) if all(k[i] == k[i+p] for i in range(len(k)-p))), None)
                # any word of length>=4 inside key
                best = max((W[k[i:j]], k[i:j]) for i in range(len(k)) for j in range(i+4, len(k)+1) if k[i:j] in W) if any(k[i:j] in W for i in range(len(k)) for j in range(i+4, len(k)+1)) else None
                if (per and len(k) - per >= 3) or (best and len(best[1]) >= max(5, len(k) - 2)):
                    out.append((tn, crib, pos, op, k, per, best))
for o in out: print(o)
print(len(out))
