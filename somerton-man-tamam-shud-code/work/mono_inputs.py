"""Make inputs for monosa: planted mono-substituted English (44 letters), within-line permutations of the code,
and the code itself.  Writes ../results/mono_inputs.json and prints the ciphertexts (one per line) to stdout."""
import json, os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import A, VARIANTS, code
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', 'results')
random.seed(44)
C = json.load(open(os.path.join(R, 'controls.json')))
items = []
for v in ['police', 'wikipedia']:
    items.append(dict(kind='code', variant=v, ct=code(v)))
for s in C['prose_text44'][500:530]:
    perm = random.sample(A, 26); m = dict(zip(A, perm))
    items.append(dict(kind='planted', pt=s, ct=''.join(m[c] for c in s)))
for s in C['prose_init44'][500:530]:      # mono-substituted English INITIALS (a code-like plaintext)
    perm = random.sample(A, 26); m = dict(zip(A, perm))
    items.append(dict(kind='planted_initials', pt=s, ct=''.join(m[c] for c in s)))
for _ in range(30):
    items.append(dict(kind='null_perm', ct=''.join(''.join(random.sample(x, len(x))) for x in VARIANTS['police'])))
json.dump(items, open(os.path.join(R, 'mono_inputs.json'), 'w'))
for it in items: print(it['ct'])
