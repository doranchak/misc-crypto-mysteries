"""Make a synthetic Quagmire-II test cipher like the real one: ~326 letters with word breaks,
c = sigma(p + k[i mod P]).  Usage: make_synth.py corpus.txt outdir seed [P] [nletters]"""
import sys, re, random, os, unicodedata
corpus, out, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
P = int(sys.argv[4]) if len(sys.argv) > 4 else 36; NL = int(sys.argv[5]) if len(sys.argv) > 5 else 326
rnd = random.Random(seed)
s = unicodedata.normalize('NFKD', open(corpus, encoding='utf-8', errors='ignore').read().lower())
words = re.sub(r'[^a-z]+', ' ', ''.join(c for c in s if not unicodedata.combining(c))).split()
st = rnd.randrange(len(words) - 200)
ws = []; n = 0
while n < NL:
    w = words[st]; st += 1
    if n + len(w) > NL: w = w[:NL - n]
    ws.append(w); n += len(w)
pt = ''.join(ws)
sigma = list(range(26)); rnd.shuffle(sigma)
key = [rnd.randrange(26) for _ in range(P)]
if os.environ.get('PHRASEKEY'):
    st2 = rnd.randrange(len(words) - 100); kk = ''.join(words[st2:st2 + 40])[:P]
    key = [ord(ch) - 97 for ch in kk]
ct = [sigma[(ord(ch) - 97 + key[i % P]) % 26] for i, ch in enumerate(pt)]
os.makedirs(out, exist_ok=True)
open(out + '/ct.txt', 'w').write(' '.join(map(str, ct)) + '\n' + ' '.join(str(len(w)) for w in ws) + '\n')
sinv = [0] * 26
for x, c in enumerate(sigma): sinv[c] = x
open(out + '/truth.txt', 'w').write(' '.join(ws) + '\n' + ','.join(map(str, sinv)) + '\n' + ','.join(map(str, key)) + '\n')
