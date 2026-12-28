"""Run polysolve on the real text, transformed variants, shuffled nulls and planted controls.
Writes results/polyphonic_summary.json with scores, dictionary coverage of the best run, and
restart agreement (share of letters on which the best two restarts agree). No candidate texts are saved.
usage: python3.11 -I run_polyphonic.py <polysolve binary> <g5s.bin> <count_1w.txt> <en_corpus> <de_corpus> <workdir> <out.json>
"""
import sys, os, re, random, json, subprocess
from concurrent.futures import ThreadPoolExecutor
binp, tab, cw1, enc, dec, wd, outp = sys.argv[1:8]
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(wd, exist_ok=True)
SHORT = set('a i am an as at be by do go he if in is it me my no of oh on or ok so to up us we ye'.split())
W = set()
for i, l in enumerate(open(cw1)):
    if i >= 30000: break
    w = l.split('\t')[0]
    if len(w) > 2: W.add(w)
W |= SHORT
ct = open(os.path.join(HERE, '..', 'src', 'ciphertext.txt')).read().strip().lower()
real = re.sub('[^a-z ]', '', ct)
jobs = {'real': real,
        'real_reversed': real[::-1],
        'real_words_reversed': ' '.join(w[::-1] for w in real.split()),
        'real_word_order_reversed': ' '.join(real.split()[::-1]),
        'real_typo_fixed(jykttjr->jykrtjr)': real.replace('jykttjr', 'jykrtjr')}
letters = [c for c in real if c != ' ']
for s in range(6):
    r = random.Random(s); m = letters[:]; r.shuffle(m); it = iter(m)
    jobs[f'null_shuffled_{s}'] = ''.join(next(it) if c != ' ' else ' ' for c in real)
truths = {}
FW = set('the of and to a in is it that was he for on are with as his they be at der die das und ist zu den ein nicht von'.split())
def controls(corpus, tag, n, seed):
    words = re.findall('[a-z]+', open(corpus, encoding='utf-8', errors='replace').read().lower())
    rng = random.Random(seed); k = 0
    while k < n:
        i = rng.randrange(len(words) - 80); w = []
        while sum(map(len, w)) < 158: w.append(words[i]); i += 1
        if sum(x in FW for x in w) < 0.2 * len(w): continue
        pt = ' '.join(w); used = sorted(set(pt.replace(' ', '')))
        if len(used) < 14: continue
        syms = rng.sample('abcdefghijklmnopqrstuvwxyz', 14); rng.shuffle(used)
        mp = {used[j]: syms[j] for j in range(14)}
        for u in used[14:]: mp[u] = rng.choice(syms)
        jobs[f'{tag}_{k}'] = ''.join(mp.get(c, c) for c in pt); truths[f'{tag}_{k}'] = pt; k += 1
controls(enc, 'control_english', 8, 7)
controls(dec, 'control_german', 8, 9)
# keyboard-mash model texts: switch hands with p=0.73, keys drawn with the note's own key frequencies, note's word lengths
import collections
LEFTK = set('qwertasdfgzxcvb'); cntk = collections.Counter(letters)
Lk = [c for c in cntk if c in LEFTK]; Rk = [c for c in cntk if c not in LEFTK]
for k in range(4):
    r = random.Random(100 + k); ws = []
    for w in real.split():
        hand = r.random() < .5; o = ''
        for j in range(len(w)):
            if j and r.random() < .73: hand = not hand
            pool = Lk if hand else Rk
            o += r.choices(pool, weights=[cntk[c] for c in pool])[0]
        ws.append(o)
    jobs[f'control_mash_{k}'] = ' '.join(ws)
def run(name):
    cf = os.path.join(wd, re.sub('[^A-Za-z0-9_]', '_', name) + '.txt'); open(cf, 'w').write(jobs[name] + '\n')
    tf = '-'
    if name in truths: tf = cf + '.truth'; open(tf, 'w').write(truths[name] + '\n')
    p = subprocess.run([binp, tab, cf, '40', '5000000', '11', tf], capture_output=True, text=True)
    rows = [l.split('\t') for l in p.stdout.strip().split('\n')]
    rows.sort(key=lambda r: -float(r[0]))
    best = rows[0]; ws = best[3].split()
    covg = sum(w in W for w in ws) / len(ws)
    # agreement between the best two restarts with different plaintexts
    other = next((r for r in rows[1:] if r[3] != best[3]), rows[1])
    agree = sum(a == b for a, b in zip(best[3], other[3]) if a != ' ') / sum(1 for a in best[3] if a != ' ')
    res = {'best_score': float(best[0]), 'second_score': float(other[0]), 'coverage_best': round(covg, 3),
           'restart_agreement': round(agree, 3), 'scores_top5': [float(r[0]) for r in rows[:5]]}
    if name.startswith('control_english'): res['accuracy_best'] = float(best[1])
    if name == 'real': res['best_key'] = best[2].strip()
    return name, res
with ThreadPoolExecutor(8) as ex:
    out = dict(ex.map(run, list(jobs)))
json.dump(out, open(outp, 'w'), indent=1)
for k, v in out.items():
    print(f"{k:42s} best={v['best_score']:.0f} cov={v['coverage_best']:.2f} agree={v['restart_agreement']:.2f}" + (f" acc={v['accuracy_best']:.3f}" if 'accuracy_best' in v else ''))
