"""Word-length/position-conditioned letter model: start[Lc][26] = log P(first letter | length class),
pair[pc][26][26] = log P(next | prev, pair class). Classes: words of length 1..6 exact positions; longer words:
pair classes first, second, middle, last.  Output <prefix>.pos (float32)."""
import sys, re, unicodedata, numpy as np
files = sys.argv[1:-1]; prefix = sys.argv[-1]
txt = ''
for f in files:
    s = unicodedata.normalize('NFKD', open(f, encoding='utf-8', errors='ignore').read().lower())
    txt += re.sub(r"['’]", '', ''.join(c for c in s if not unicodedata.combining(c))) + ' '
words = re.findall(r'[a-z]+', txt)
NLC = 8  # length classes 1..7, 8 = 8+
def lclass(L): return min(L, 8) - 1
def pclass(L, j):  # pair (j, j+1) in a word of length L
    if L <= 6: return {2: 0, 3: 1, 4: 3, 5: 6, 6: 10}[L] + j      # 2:[0] 3:[1,2] 4:[3,4,5] 5:[6..9] 6:[10..14]
    if j == 0: return 15
    if j == 1: return 16
    if j == L - 2: return 18
    return 17
NPC = 19
st = np.zeros((NLC, 26)); pr = np.zeros((NPC, 26, 26)); gen = np.zeros((26, 26)); uni = np.zeros(26)
for w in words:
    L = len(w); a = [ord(c) - 97 for c in w]
    st[lclass(L), a[0]] += 1
    for j in range(L - 1):
        pr[pclass(L, j), a[j], a[j + 1]] += 1; gen[a[j], a[j + 1]] += 1
    for x in a: uni[x] += 1
uni = (uni + 1) / (uni.sum() + 26)
pg = (gen + 0.5 * uni[None, :]) / (gen.sum(1, keepdims=True) + 0.5)
alpha = 3.0
S = np.log((st + alpha * uni[None, :]) / (st.sum(1, keepdims=True) + alpha))
Pp = np.log((pr + alpha * pg[None, :, :]) / (pr.sum(2, keepdims=True) + alpha))
np.concatenate([S.ravel(), Pp.ravel()]).astype(np.float32).tofile(prefix + '.pos')
print(len(words), 'words; single-letter top:', ''.join(chr(97 + i) for i in np.argsort(-S[0])[:4]))
