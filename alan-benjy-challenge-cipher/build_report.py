"""Build index.html from template.html.
Reads private/solution.json (gitignored: copyrighted lyrics) for the key and derived numbers:
the number-to-letter key, letter counts, the two hint words, a SHA-256 of the plaintext.
The page prints the key but never writes the lyrics out.
Fails if any 12-letter run of the plaintext would end up in the page."""
import json, hashlib, math, collections, random, re
from pathlib import Path
D = Path(__file__).resolve().parent
ct = [int(x) for x in (D / 'ciphertext.txt').read_text().split()]
N = len(ct)
sol = json.loads((D / 'private/solution.json').read_text())
pt = sol['plaintext']; key = {int(k): v for k, v in sol['key'].items()}
assert ''.join(key[s] for s in ct) == pt

cnt = collections.Counter(ct)
dist = collections.Counter(cnt.values())
lam = N / len(cnt)
poisson = {k: round(len(cnt) * math.exp(-lam) * lam ** k / math.factorial(k), 1) for k in range(0, 8)}

lf = collections.Counter(pt)
hom = collections.defaultdict(list)
for s in sorted(key): hom[key[s]].append(s)
keystats = sorted(({'letter': c, 'occ': lf[c], 'homs': len(hom[c]), 'nums': hom[c]} for c in hom), key=lambda r: (-r['homs'], -r['occ'], r['letter']))

# numbering pattern
adj = sum(key[n] == key[n + 1] for n in range(1, len(key)))
vals = [key[n] for n in range(1, len(key) + 1)]; r = random.Random(1); sims = []
for _ in range(20000):
    r.shuffle(vals); sims.append(sum(vals[i] == vals[i + 1] for i in range(len(vals) - 1)))
mu = sum(sims) / len(sims); sd = (sum((x - mu) ** 2 for x in sims) / len(sims)) ** .5
p0 = sum(1 for x in sims if x == 0) / len(sims)
first16 = ''.join(key[n] for n in range(1, 17))

# hint words: POLICEMAN / POLICEMEN
hint = {}
for w in ('POLICEMAN', 'POLICEMEN'):
    i = pt.find(w); assert i >= 0 and pt.find(w, i + 1) < 0
    hint[w] = i
a, b = hint['POLICEMAN'], hint['POLICEMEN']
shared = [k for k in range(9) if ct[a + k] == ct[b + k]]
hintcells = {str(a + k): pt[a + k] for k in range(9)}
hintcells.update({str(b + k): pt[b + k] for k in range(9)})

walrus = json.loads((D / 'results/walrus_transcriptions.json').read_text())
controls = json.loads((D / 'results/solver_controls.json').read_text())
real = json.loads((D / 'results/solver_real_cipher.json').read_text())

data = dict(
    ct=ct, n=N, nsym=len(cnt), dist={str(k): dist.get(k, 0) for k in range(0, 8)}, poisson={str(k): v for k, v in poisson.items()},
    key={str(n): key[n] for n in sorted(key)},
    keystats=keystats, unused=[c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if c not in hom],
    adj=adj, adjMean=round(mu, 1), adjSd=round(sd, 1), adjP0=p0, first16=first16,
    hint=hint, hintcells=hintcells, sharedHint=shared,
    sha=hashlib.sha256(pt.encode()).hexdigest(),
    songs=walrus['songs'], letters=walrus['letters'], pairs=walrus['constraint_pairs'],
    walrus=walrus['transcriptions'], controls=controls, real=real,
)
html = (D / 'template.html').read_text().replace('/*DATA*/null', json.dumps(data, separators=(',', ':')))
# safety: no 12-letter run of the lyrics may appear in the page (outside the two hint words)
# the song title is allowed (it is also the title of this page); '|' stops runs joining across it
letters_only = re.sub(r'[^A-Z|]', '', re.sub(r'(?i)I\s+Am\s+the\s+Walrus', '|', html).upper())
for i in range(N - 11):
    run = pt[i:i + 12]
    assert run not in letters_only, f'plaintext run at {i} leaked into the page'
(D / 'index.html').write_text(html)
print('index.html written', len(html), 'bytes; adj', adj, mu, sd, 'p0', p0, 'first16', first16, 'shared hint numbers', shared)
