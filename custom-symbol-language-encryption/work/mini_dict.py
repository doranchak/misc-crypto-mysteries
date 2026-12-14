"""Compact pronunciation dictionary for the report's encoder/decoder: the N most frequent English words (Norvig count_1w)
with their CMUdict pronunciation (first variant), stress kept only on AH (AH0 vs AH1).  Output: results/mini_dict.json
Usage: python3.11 -I mini_dict.py CMUDICT COUNT_1W N"""
import sys, os, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
N = int(sys.argv[3])
cmu = {}
for line in open(sys.argv[1], encoding='latin-1'):
    p = line.split('#')[0].split()
    if not p or '(' in p[0] or p[0] in cmu: continue
    cmu[p[0]] = ' '.join(x if x.startswith('AH') else re.sub(r'\d', '', x) for x in p[1:])
extra = ["friends", "violent", "tendencies", "masks", "drawn", "donned", "gloves", "secret", "nobility", "instability",
         "chaos", "god", "there's", "grace", "irony", "hello", "name", "drowned"]
out = {}
for line in open(sys.argv[2]):
    w = line.split()[0]
    if w in cmu and len(out) < N: out[w] = cmu[w]
for w in extra:
    if w in cmu: out[w] = cmu[w]
json.dump(out, open(os.path.join(ROOT, 'results', 'mini_dict.json'), 'w'), separators=(',', ':'))
print(len(out), os.path.getsize(os.path.join(ROOT, 'results', 'mini_dict.json')))
