"""Blind check: can the 42 grey-star counts be read as a simple substitution without the thread's answer?
Simulated annealing over injective symbol->letter maps scored with English quadgrams (no word breaks).
Prints only scores and the best key/decryption per restart group."""
import json, math, random, sys
import numpy as np
Q = np.load(sys.argv[1]).astype(float)
sol = json.load(open(sys.argv[2]))
ct = [len(p) - 2 for p in sol['paths']]
syms = sorted(set(ct)); idx = {s: i for i, s in enumerate(syms)}
c = [idx[x] for x in ct]
L = 26
def score(k):
    t = [k[x] for x in c]
    return sum(Q[((t[i]*26+t[i+1])*26+t[i+2])*26+t[i+3]] for i in range(len(t)-3))
def anneal(seed, iters=60000):
    rnd = random.Random(seed)
    letters = list(range(26)); rnd.shuffle(letters)
    k = letters[:len(syms)]; spare = letters[len(syms):]
    s = score(k); best = (s, k[:])
    T0 = 0.12*len(c)
    for it in range(iters):
        T = T0*(1-it/iters) + 1e-3
        i = rnd.randrange(len(k))
        if rnd.random() < 0.5:
            j = rnd.randrange(len(k)); k[i], k[j] = k[j], k[i]; undo = ('s', i, j)
        else:
            j = rnd.randrange(len(spare)); k[i], spare[j] = spare[j], k[i]; undo = ('p', i, j)
        s2 = score(k)
        if s2 >= s or rnd.random() < math.exp((s2-s)/T):
            s = s2
            if s > best[0]: best = (s, k[:])
        else:
            if undo[0] == 's': k[i], k[j] = k[j], k[i]
            else: k[i], spare[j] = spare[j], k[i]
    return best
truth = 'WATCHINGTHEWORLDBURSTINTOFLAMESFORNOREASON'
tk = [None]*len(syms)
for x, ch in zip(c, truth): tk[x] = ord(ch)-65
print('true plaintext quadgram score', round(score(tk), 2))
res = []
for seed in range(int(sys.argv[3]) if len(sys.argv) > 3 else 40):
    s, k = anneal(seed)
    res.append((s, ''.join(chr(65+k[x]) for x in c)))
res.sort(reverse=True)
hits = sum(1 for s, p in res if p == truth)
print('restarts', len(res), 'exact hits', hits, 'best score', round(res[0][0], 2))
print('best decryption:', res[0][1])
