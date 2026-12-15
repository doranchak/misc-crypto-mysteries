"""Calibration for the blind periodic solver (periodic_sa):
   (1) null: best score per period on 40 letter-shuffles of the ciphertext (Beaufort and Vigenere);
   (2) planted: 40 German 73-letter texts from de_corpus.txt, Beaufort-enciphered with random 14-letter keys -> recovery rate.
   usage: python -I null_and_planted.py /path/to/periodic_sa"""
import os, sys, random, subprocess, json
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from cipher import CT, A, beaufort, KEY
SA = sys.argv[1]; QB = os.path.join(HERE, '..', 'results', 'de_quad.bin')
def run(ct, v, pmin, pmax, seed, R=60, K=100):
    out = subprocess.run([SA, QB, ct, str(v), str(pmin), str(pmax), str(R), str(K), str(seed)], capture_output=True, text=True).stdout
    return [(int(l.split()[0]), float(l.split()[1]), l.split()[2]) for l in out.strip().splitlines()]
random.seed(2026)
jobs = []
for t in range(40):
    s = list(CT); random.shuffle(s); jobs.append(('null', t, ''.join(s)))
txt = ''.join(ch for ch in open(os.path.join(HERE, 'de_corpus.txt')).read().upper() if 'A' <= ch <= 'Z')
for t in range(40):
    i = random.randrange(len(txt) - 100); pt = txt[i:i + 73]
    key = ''.join(random.choice(A) for _ in range(14))
    jobs.append(('planted', t, beaufort(pt, key), pt, key))
def work(j):
    if j[0] == 'null':
        return (j[0], j[1], run(j[2], 1, 1, 24, 100 + j[1]), run(j[2], 0, 1, 24, 200 + j[1]))
    r = run(j[2], 1, 14, 14, 300 + j[1])[0]
    return (j[0], j[1], j[3], j[4], r)
with ThreadPoolExecutor(16) as ex: res = list(ex.map(work, jobs))
null = {'beau': {}, 'vig': {}}
for r in res:
    if r[0] != 'null': continue
    for name, lst in (('beau', r[2]), ('vig', r[3])):
        for p, s, k in lst: null[name].setdefault(p, []).append(s)
actual = {}
for name, fn in (('vig', 'blind_v0.txt'), ('beau', 'blind_v1.txt')):
    for l in open(os.path.join(HERE, '..', 'results', fn)):
        p, s, k = l.split()[:3]; actual.setdefault(name, {})[int(p)] = (float(s), k)
summary = {}
print('period | beaufort actual  null mean+-sd  z | vigenere actual  null mean+-sd  z')
for p in range(1, 25):
    row = []
    for name in ('beau', 'vig'):
        xs = null[name][p]; m = sum(xs) / len(xs); sd = (sum((x - m) ** 2 for x in xs) / len(xs)) ** .5
        s, k = actual[name][p]; z = (s - m) / sd; row.append((s, m, sd, z, max(xs)))
        summary.setdefault(name, {})[p] = {'actual': s, 'key': k, 'null_mean': m, 'null_sd': sd, 'null_max': max(xs), 'z': z}
    print(f'{p:6d} | {row[0][0]:8.1f} {row[0][1]:8.1f}+-{row[0][2]:4.1f} {row[0][3]:+6.1f} | {row[1][0]:8.1f} {row[1][1]:8.1f}+-{row[1][2]:4.1f} {row[1][3]:+6.1f}')
pl = [r for r in res if r[0] == 'planted']
ok = 0; letters = 0; details = []
for _, t, pt, key, (p, s, k) in pl:
    good = sum(a == b for a, b in zip(k, key)); letters += good; ok += (k == key)
    details.append({'key': key, 'found': k, 'correct_letters': good, 'score': s, 'true_score': None})
print(f'planted Beaufort p=14, 73 letters: exact key {ok}/{len(pl)}, key letters correct {letters}/{14*len(pl)}')
json.dump({'null_vs_actual': summary, 'planted': {'exact': ok, 'n': len(pl), 'letters_correct': letters, 'details': details}},
          open(os.path.join(HERE, '..', 'results', 'calibration.json'), 'w'), indent=1)
