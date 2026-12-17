import sys, json, random, itertools
sys.path.insert(0, '.')
from noita import load
M = load(); C = json.load(open('claim_plaintexts.json'))
P4 = C['AE4']   # index 0 = '*' (first trigram), 1..118 = Mead
print('E4[54..70]:', ' '.join('%d%s' % (i, P4[i]) for i in range(54, 71)))
# W4 junction: +2 pair (56,68)->(58,70) and +3 pair (68,86)->(71,89)
# inclusive model: P_W4[58..70]=P_E4[56..68], P_W4[71..89]=P_E4[68..86]
w = {}
for i in range(56, 69): w[i+2] = P4[i]
for i in range(68, 87): w.setdefault(i+3, P4[i])
print('W4 forced (inclusive model):', ''.join(w.get(i, '?') for i in range(56, 92)))
w = {}
for i in range(57, 69): w[i+2] = P4[i]
for i in range(69, 87): w.setdefault(i+3, P4[i])
print('W4 forced (deck model)     :', ''.join(w.get(i, '?') for i in range(56, 92)))
print('claim W4 56..91            :', C['AW4'][56:92])

# "repeated trigrams fall where the wording repeats letters"? within E4
E4 = M['E4']
pairs = [(i, j) for i in range(1, 119) for j in range(i+1, 119) if E4[i] == E4[j]]
same = sum(P4[i] == P4[j] for i, j in pairs)
allp = list(itertools.combinations(range(1, 119), 2))
base = sum(P4[i] == P4[j] for i, j in allp) / len(allp)
print('E4 repeated-trigram pairs: %d, plaintext letters equal in %d (%.1f%%); baseline any pair %.1f%%' % (len(pairs), same, 100*same/len(pairs), 100*base))
random.seed(5); ge = 0; N = 20000
txt = P4[1:]
for _ in range(N):
    k = random.randrange(118); t = txt[k:] + txt[:k]   # rotate the text against the ciphertext
    s = sum(t[i-1] == t[j-1] for i, j in pairs)
    ge += s >= same
print('P(rotated text matches as well) = %.3f' % (ge/N))
