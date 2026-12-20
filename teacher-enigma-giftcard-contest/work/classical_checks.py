"""Quick non-Enigma checks: IC, Caesar, Atbash, Vigenere/Beaufort/variant/autokey with themed keys,
Vigenere key derived from crib THE at any period. Prints scores/keys only."""
import sys; sys.path.insert(0, '.')
from lm import qscore, ic, A
CT = "FMPMBGIDHALTDBFHTVPJSCMKLRVVABPZMOWNXLMOSPNZEQJLEUITMUNUT"
print("len", len(CT), "IC %.4f" % ic(CT), "(English ~0.066, random 0.038)")
from collections import Counter
print("freq", Counter(CT).most_common())
# English reference
for name, f in [("plain", lambda t: t)]:
    print("score of CT itself %.3f" % qscore(CT))
best = []
for k in range(26):
    pt = "".join(A[(A.index(c)-k) % 26] for c in CT)
    best.append((qscore(pt), "caesar", k, pt[:3]))
pt = "".join(A[25-A.index(c)] for c in CT); best.append((qscore(pt), "atbash", 0, pt[:3]))
keys = ["TURING","ALAN","ALANTURING","ADAMTURING","ADAM","ENIGMA","BOMBE","BLETCHLEY","BLETCHLEYPARK","CHRISTOPHER","TARGET",
        "GIFTCARD","CODE","TEACHER","TURINGTEST","MACHINE","COMPUTER","WAR","ULTRA","HUT","HUTEIGHT","CRYPTII","KEY","SECRET","IMITATIONGAME","ENIGMAMACHINE","APPLE","CYANIDE"]
def vig(ct, key, mode):
    out=[]; k=[A.index(c) for c in key]
    for i,c in enumerate(ct):
        x=A.index(c); y=k[i%len(k)]
        if mode=="vig": out.append(A[(x-y)%26])
        elif mode=="beau": out.append(A[(y-x)%26])
        elif mode=="var": out.append(A[(x+y)%26])
    return "".join(out)
def autokey(ct, key):
    out=[]; k=[A.index(c) for c in key]
    for i,c in enumerate(ct):
        y = k[i] if i < len(k) else A.index(out[i-len(k)])
        out.append(A[(A.index(c)-y)%26])
    return "".join(out)
for key in keys:
    for mode in ("vig","beau","var"):
        pt = vig(CT, key, mode); best.append((qscore(pt), mode, key, pt[:3]))
    pt = autokey(CT, key); best.append((qscore(pt), "autokey", key, pt[:3]))
best.sort(reverse=True)
for b in best[:8]: print("%.3f %s %s starts=%s" % b)
# crib THE with Vigenere: key letters forced at positions 0-2
kv = [(A.index(c)-A.index(p))%26 for c,p in zip(CT,"THE")]
print("Vigenere key fragment from THE:", "".join(A[x] for x in kv))
kb = [(A.index(c)+A.index(p))%26 for c,p in zip(CT,"THE")]
print("Beaufort key fragment from THE:", "".join(A[x] for x in kb))
