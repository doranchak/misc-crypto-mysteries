"""Naive phonetic spelling: CMUdict -> consonant phonemes (lowercase chars, as phonetic_map) + 5 vowels A E I O U,
diphthongs split into two vowels (AY=A I, AW=A U, OY=O I, EY=E I, OW=O U), ER = E r.
Usage: phonetic_simple.py cmudict count_1w out.tsv"""
import sys, re, collections
CONS = ['B', 'CH', 'D', 'DH', 'F', 'G', 'HH', 'JH', 'K', 'L', 'M', 'N', 'NG', 'P', 'R', 'S', 'SH', 'T', 'TH', 'V', 'W', 'Y', 'Z', 'ZH']
CM = dict(zip(CONS, 'bcdqfghjklmnxprsetovwyzu'))
VM = {'AA': 'A', 'AE': 'A', 'AH': 'U', 'AO': 'O', 'AW': 'AU', 'AY': 'AI', 'EH': 'E', 'ER': 'Er', 'EY': 'EI',
      'IH': 'I', 'IY': 'I', 'OW': 'OU', 'OY': 'OI', 'UH': 'U', 'UW': 'U'}
def conv(ph): return ''.join(CM.get(p, VM.get(p, '')) for p in ph)
def load(path):
    d = {}
    for ln in open(path, encoding='utf-8', errors='ignore'):
        ln = ln.split('#')[0].strip()
        if not ln: continue
        w, *ph = ln.split()
        if '(' in w or w in d: continue
        d[w] = conv([re.sub(r'\d', '', p) for p in ph])
    return d
if __name__ == '__main__':
    d = load(sys.argv[1]); cnt = collections.Counter(); n = 0
    for ln in open(sys.argv[2]):
        w, c = ln.split('\t')
        if w in d: cnt[d[w]] += int(c); n += 1
        if n >= 60000: break
    with open(sys.argv[3], 'w') as f:
        for k, v in cnt.most_common(): f.write(f'{k}\t{v}\n')
    print(len(cnt), list(cnt)[:12])
