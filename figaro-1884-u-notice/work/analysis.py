"""Decode the transcribed notices with the 'unique' table and write results/decryptions.json.
usage: python3.11 -I analysis.py"""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..')
AL = '012345678abcdefghjklmnprst'; MKEY = 'lbfcdieamgpnkrtywvzxhjuoqs'
K = dict(zip(AL, MKEY)); K['o'] = 'l'
mu = {x[1].split('/')[-1]: x[2] for x in json.load(open(os.path.join(D, 'data', 'mueller_unique_system_notices.json')))}
def clean_mu(t):
    t = t.split(' chiffré')[0]
    return re.sub(r'\s+', ' ', t).strip()
rows = []
for l in open(os.path.join(D, 'data', 'transcription.txt')):
    if l.startswith('#'): continue
    n, d, h, c = l.rstrip('\n').split('\t')
    groups = c.rstrip('.').split()
    dec = [''.join(K.get(ch, '?' if ch != '.' else '.') for ch in g) for g in groups]
    rows.append({'img': n, 'date': d, 'heading': h, 'groups': groups, 'plain': dec,
                 'mueller': clean_mu(mu[n]) if n in mu else '(not deciphered in Müller DB)'})
json.dump(rows, open(os.path.join(D, 'results', 'decryptions.json'), 'w'), ensure_ascii=False, indent=1)
for r in rows: print(r['date'], r['heading'], ' '.join(r['plain']))
