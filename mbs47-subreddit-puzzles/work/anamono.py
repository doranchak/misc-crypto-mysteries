"""anamono.py: simulated annealing for a monoalphabetic substitution whose plaintext WORDS may also be anagrammed.
Score: each cipher word, deciphered and letter-sorted, is looked up in an anagram dictionary (sorted letters -> best
word frequency); matched words score log(freq) scaled by length, unmatched words get a penalty.  Also a tiny unigram term.
usage: anamono.py "CIPHERTEXT WORDS" [restarts] [iters]"""
import sys, os, re, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
FREQ = {}
for i, l in enumerate(open(os.path.join(D, 'count_1w_top50k.txt'))):
    w, c = l.split(); w = w.upper()
    if i > 30000: break
    if len(w) == 1 and w not in ('A', 'I', 'O'): continue
    k = ''.join(sorted(w))
    FREQ[k] = max(FREQ.get(k, 0), math.log(int(c)))
BEST = {}
for i, l in enumerate(open(os.path.join(D, 'count_1w_top50k.txt'))):
    w = l.split()[0].upper()
    if i > 30000: break
    BEST.setdefault(''.join(sorted(w)), w)
EN = [8.2,1.5,2.8,4.3,12.7,2.2,2.0,6.1,7.0,0.15,0.77,4.0,2.4,6.7,7.5,1.9,0.095,6.0,6.3,9.1,2.8,0.98,2.4,0.15,2.0,0.074]
LU = [math.log(x / 100) for x in EN]

def score(words, key, allow_anagram=True):
    s = 0.0
    for w in words:
        p = ''.join(key[ord(c) - 65] for c in w)
        k = ''.join(sorted(p)) if allow_anagram else p
        f = FREQ.get(k) if allow_anagram else None
        if f is not None: s += len(w) * (f - 12.0) / 2.0
        else: s -= len(w) * 3.0
        s += 0.15 * sum(LU[ord(c) - 65] for c in p)
    return s

def solve(ct, restarts=30, iters=20000, seed=1):
    rnd = random.Random(seed)
    words = re.findall('[A-Z]+', ct.upper())
    best = (-1e9, None)
    for r in range(restarts):
        key = list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'); rnd.shuffle(key)
        cur = score(words, key)
        for it in range(iters):
            T = 3.0 * (1 - it / iters) + 0.05
            a, b = rnd.sample(range(26), 2)
            key[a], key[b] = key[b], key[a]
            s = score(words, key)
            if s >= cur or rnd.random() < math.exp((s - cur) / T): cur = s
            else: key[a], key[b] = key[b], key[a]
        if cur > best[0]: best = (cur, key[:])
    return best

if __name__ == '__main__':
    ct = sys.argv[1]
    s, key = solve(ct, int(sys.argv[2]) if len(sys.argv) > 2 else 30, int(sys.argv[3]) if len(sys.argv) > 3 else 20000)
    words = re.findall('[A-Z]+', ct.upper())
    dec = [''.join(key[ord(c) - 65] for c in w) for w in words]
    print(round(s, 1))
    print(' '.join(dec))
    print(' '.join(BEST.get(''.join(sorted(d)), '?' + d) for d in dec))
