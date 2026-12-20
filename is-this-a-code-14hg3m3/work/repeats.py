# Repeated n-gram counts: real transcription vs shuffled nulls vs English passages of the same length
import sys, os, random, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from variants import variant
seq = variant(pairs=['kk', 'bb', 'ss', 'e'], canon=True)
def reps(s, n):
    c = collections.Counter(tuple(s[i:i + n]) for i in range(len(s) - n + 1))
    return sum(v - 1 for v in c.values() if v > 1)
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "corpus_test", "pg1900_typee.txt")).read()
letters = ''.join(c for c in src.lower() if 'a' <= c <= 'z')
print('n   real  shuffled(mean of 200)  english(mean of 50)')
for n in range(2, 8):
    r = reps(seq, n)
    sh = []
    for k in range(200):
        t = list(seq); random.Random(k).shuffle(t); sh.append(reps(t, n))
    en = []
    for k in range(50):
        st = random.Random(1000 + k).randrange(0, len(letters) - len(seq)); en.append(reps(letters[st:st + len(seq)], n))
    print(n, r, round(sum(sh) / len(sh), 1), round(sum(en) / len(en), 1))
# longest repeats in real
for n in range(8, 3, -1):
    c = collections.Counter(tuple(seq[i:i + n]) for i in range(len(seq) - n + 1))
    rr = [(''.join(k), v) for k, v in c.items() if v > 1]
    if rr: print(n, rr[:12])
