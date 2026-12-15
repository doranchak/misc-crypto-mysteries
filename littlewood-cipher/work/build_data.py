"""Collect everything the report needs into ../results/report_data.json.
The Borodino plaintext is read from the gitignored private folder; only the opening (to PRINCE BAGRATION)
and the closing clause are copied into the report data."""
import json, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, '..', 'results')
PRIV = os.path.join(HERE, '..', '..', 'private', 'littlewood-cipher')
def letters(s): return ''.join(c for c in s.upper() if c.isalpha())
def E(r):
    l = math.log10(r); return int(math.floor((l - math.floor(l)) * 1e7 + 0.5))
repro = letters(open(os.path.join(HERE, 'ct.txt')).read())
fixed = letters(open(os.path.join(RES, 'ciphertext_restored.txt')).read())
solve = json.load(open(os.path.join(RES, 'solve_results.json')))
perm = solve['restored_group_order']
N = 24681; Lc = len(fixed)
pt = open(os.path.join(PRIV, 'plaintext_N24681.txt')).read().strip()
assert len(pt) == Lc
i_open = pt.index('BAGRATION') + len('BAGRATION')
i_close = pt.index('TOTHEPROCESS')
key = [{'n': n + 1, 'arg': N + n, 'entry': E(N + n), 'dd': E(N + n) % 100, 's': (E(N + n) % 100) % 26,
        'c': fixed[n], 'delta': (E(N + n) - E(N + n - 1)) if n else None} for n in range(Lc)]
# z-scores over all N for the restored ciphertext (monogram), binned for the chart
FREQ = np.array([8.17,1.49,2.78,4.25,12.70,2.23,2.02,6.09,6.97,0.15,0.77,4.03,2.41,6.75,7.51,1.93,0.10,5.99,6.33,9.06,2.76,0.98,2.36,0.15,1.97,0.07])
LP = np.log(FREQ / FREQ.sum())
R = np.arange(10000, 100000 + 600, dtype=np.float64)
EN = np.floor((np.log10(R) - np.floor(np.log10(R))) * 1e7 + 0.5).astype(np.int64)
SH = (EN % 100) % 26
c = np.array([ord(x) - 65 for x in fixed])
sc = np.empty(90000)
for b in range(0, 90000, 5000):
    idx = np.arange(b, b + 5000)[:, None] + np.arange(Lc)[None, :]
    sc[b:b + 5000] = LP[(c[None, :] - SH[idx]) % 26].sum(axis=1)
z = (sc - sc.mean()) / sc.std()
BIN = 250
bins = [{'lo': 10000 + i, 'hi': 10000 + i + BIN - 1, 'zmax': round(float(z[i:i + BIN].max()), 2),
         'argmax': int(10000 + i + int(np.argmax(z[i:i + BIN])))} for i in range(0, 90000, BIN)]
lc = []
for line in open(os.path.join(HERE, 'aca_lc.txt')):
    name, k, *g = line.split(); ct = ''.join(g); k = int(k)
    p = ''.join(chr((ord(a) - 65 - (E(k + i) % 100) % 26) % 26 + 65) for i, a in enumerate(ct))
    lc.append({'name': name, 'N': k, 'ct': ' '.join(g), 'pt': p})
data = {
  'repro_groups': [repro[i:i + 5] for i in range(0, Lc, 5)],
  'fixed_groups': [fixed[i:i + 5] for i in range(0, Lc, 5)],
  'perm': perm, 'N': N,
  'pt_open': pt[:i_open], 'pt_close': pt[i_close:], 'close_start': i_close + 1,
  'key': key, 'bins': bins, 'bin': BIN,
  'top10': solve['bruteforce_restored_top10'], 'top10_repro': solve['bruteforce_reproduction_top10'],
  'planted': solve['planted_controls'], 'nullz': solve['null_max_z'],
  'groups_bad_in_place': [g for g, s in solve['per_group_quadgram_in_place'] if s < -12.5],
  'wilson': json.load(open(os.path.join(RES, 'wilson_word_tests.json'))),
  'lc': lc,
}
json.dump(data, open(os.path.join(RES, 'report_data.json'), 'w'))
print('ok', len(key), 'opening letters', i_open, 'closing from', i_close + 1, 'bins', len(bins), 'max z', round(float(z.max()), 2))
# word-spaced plaintexts of the three short ACA quotations (checked against the decryption)
WORDS = {
 'LC1': 'FEW FALSE IDEAS HAVE MORE FIRMLY GRIPPED THE MINDS OF SO MANY INTELLIGENT MEN THAN THE ONE THAT IF THEY JUST TRIED THEY COULD INVENT A CIPHER THAT NO ONE COULD BREAK. DAVID KAHN',
 'LC2': 'NAIVE REALISM LEADS TO PHYSICS AND PHYSICS IF TRUE SHOWS THAT NAIVE REALISM IS FALSE. THEREFORE NAIVE REALISM IF TRUE IS FALSE. THEREFORE IT IS FALSE. BERTRAND RUSSELL',
 'LC3': 'THEORETICALLY ANY CIPHER WITH ONLY A FINITE NUMBER OF KEYS CAN BE BROKEN. DIFFIE AND HELLMAN HAVE SUGGESTED IT MAY BE POSSIBLE TO INVENT CIPHERS THAT HAVE ONLY A FINITE NUMBER OF KEYS BUT CAN BE PROVED UNBREAKABLE IN PRACTICE.',
}
for l in data['lc']:
    assert letters(WORDS[l['name']]) == l['pt'], l['name']
    l['words'] = WORDS[l['name']]
json.dump(data, open(os.path.join(RES, 'report_data.json'), 'w'))
print('words added')
