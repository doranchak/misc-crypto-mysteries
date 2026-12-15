#!/usr/bin/env python3
"""Can the cipher be broken WITHOUT the OP's hint?  Calibrated test.

1. run monosolve.py on 30 planted controls (make_controls.py) -> letter accuracy distribution;
2. run the same solver, same settings, on the real ciphertext with no crib;
3. compare its key with the crib-derived key from decode.py (results/decode.json).

usage: python3 run_solver.py [NGRAM_TABLE.gz]
       default table: ~/projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams/Spaces/English/
                      5-grams_english+spaces_jarlve_reddit_v1912.gz
Only scores/accuracies are printed; decrypts go to ../results/.
"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monosolve as M

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TABLE = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(
    '~/projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams/Spaces/English/'
    '5-grams_english+spaces_jarlve_reddit_v1912.gz')
RESTARTS, ITERS = 6, 30000

G = M.load_table(TABLE)
controls = json.load(open(os.path.join(HERE, 'controls.json')))
dec = json.load(open(os.path.join(ROOT, 'results', 'decode.json')))
ct = dec['ciphertext']
crib_key = dec['key_symbol_to_letter']

def letter_acc(ct, key, truth_key):
    tot = ok = 0
    for c in ct:
        if c in M.PUNCT or c not in truth_key:
            continue
        tot += 1
        ok += key.get(c) == truth_key[c]
    return ok / tot

log = []
accs = []
t = time.time()
for i, c in enumerate(controls):
    truth = {v: k for k, v in c['key'].items()}          # symbol -> letter
    sc, key = M.solve(c['cipher'], G, RESTARTS, ITERS, seed=100 + i)
    acc = letter_acc(c['cipher'], key, truth)
    accs.append(acc)
    log.append({'control': i, 'score': sc, 'letter_accuracy': round(acc, 4)})
    print(f'control {i:2d}: score {sc:6d}  letter accuracy {acc:.3f}')
print(f'controls: {sum(a >= 0.95 for a in accs)}/{len(accs)} at >=95% letters, '
      f'{sum(a == 1 for a in accs)}/{len(accs)} perfect, mean {sum(accs)/len(accs):.3f}  ({time.time()-t:.0f} s)')

# real cipher, no crib
sc, key = M.solve(ct, G, RESTARTS, ITERS, seed=7)
acc = letter_acc(ct, key, crib_key)
syms_ok = sum(key.get(s) == l for s, l in crib_key.items())
# score of the crib-derived key under the same LM (u left as A, as intended)
import numpy as np
syms, arr = M.prepare(ct)
ck = dict(crib_key); ck['u'] = 'A'
karr = np.array([ord(ck[s]) - 65 for s in syms] + [M.SPACE], dtype=np.int64)
crib_sc = M.score_key(karr, arr, G)
print(f'real cipher, no crib: score {sc}  vs crib key score {crib_sc}; '
      f'letter agreement with crib key {acc:.3f}; symbols agreeing {syms_ok}/{len(crib_key)}')
diff = {s: (key.get(s), l) for s, l in crib_key.items() if key.get(s) != l}
print('symbols that differ (solver, crib):', diff)
with open(os.path.join(ROOT, 'results', 'nocrib_decrypt.txt'), 'w') as f:
    f.write(M.apply_key(ct, key) + '\n')
json.dump({'table': os.path.basename(TABLE), 'restarts': RESTARTS, 'iters': ITERS,
           'controls': log,
           'controls_summary': {'n': len(accs), 'ge95': sum(a >= 0.95 for a in accs),
                                'perfect': sum(a == 1 for a in accs), 'mean': sum(accs) / len(accs)},
           'real': {'score': sc, 'crib_key_score': crib_sc, 'letter_agreement': acc,
                    'symbols_agreeing': syms_ok, 'n_symbols': len(crib_key),
                    'solver_key': key, 'diff': {k: list(v) for k, v in diff.items()}}},
          open(os.path.join(ROOT, 'results', 'solver_summary.json'), 'w'), indent=1)
