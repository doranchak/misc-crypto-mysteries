"""Build a phoneme-word frequency list (one char per ARPAbet phoneme) from CMUdict + Norvig counts.
Consonants -> lowercase letters, vowels -> uppercase letters.  Output: tab file 'phonword<TAB>count'.
Usage: phonetic_lm.py cmudict.dict count_1w.txt out.tsv"""
import sys, re, collections
CONS = ['B', 'CH', 'D', 'DH', 'F', 'G', 'HH', 'JH', 'K', 'L', 'M', 'N', 'NG', 'P', 'R', 'S', 'SH', 'T', 'TH', 'V', 'W', 'Y', 'Z', 'ZH']
VOWS = ['AA', 'AE', 'AH', 'AO', 'AW', 'AY', 'EH', 'ER', 'EY', 'IH', 'IY', 'OW', 'OY', 'UH', 'UW']
C2 = dict(zip(CONS, 'bcdDfgHjklmnNprsStTvwyzZ'.replace('D', 'q').replace('H', 'h').replace('N', 'x').replace('S', 'e').replace('T', 'o').replace('Z', 'u')))
V2 = dict(zip(VOWS, 'ABCDEFGHIJKLMNO'))
MAP = {**C2, **V2}
pron = {}
for ln in open(sys.argv[1], encoding='utf-8', errors='ignore'):
    ln = ln.split('#')[0].strip()
    if not ln: continue
    w, *ph = ln.split()
    if '(' in w: continue        # first pronunciation only
    pron[w] = ''.join(MAP[re.sub(r'\d', '', p)] for p in ph)
cnt = collections.Counter(); n = 0
for ln in open(sys.argv[2]):
    w, c = ln.split('\t')
    if w in pron: cnt[pron[w]] += int(c); n += 1
    if n >= 60000: break
with open(sys.argv[3], 'w') as f:
    for k, v in cnt.most_common(): f.write(f'{k}\t{v}\n')
print(len(cnt), 'phoneme words; legend:', {**{k: v for k, v in C2.items()}, **V2})
