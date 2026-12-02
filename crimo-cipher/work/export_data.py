"""Collect every result into ../data/report_data.json and write plain-text transcriptions."""
import json, collections, math, os, sys
import numpy as np
sys.path.insert(0,'.')
from fingerprint import CLS
os.makedirs('../data', exist_ok=True)
C=json.load(open('corrected.json'))
s=C['digits']; a=np.array([int(c) for c in s]); n=len(a)
cnt=np.bincount(a,minlength=10); B=np.zeros((10,10),int); np.add.at(B,(a[:-1],a[1:]),1)
E=np.outer(cnt,cnt)/n
# transcription files
with open('../data/arcturus-9-pages.txt','w') as f:
    f.write('# Arcturus (Robert Crimo, 2021): the 9 unique pages (pages 10-27 of the book repeat pages 1-9 twice).\n')
    f.write('# 38 rows x 86 characters per page. One backtick (`) on page 2 row 37 col 83. OCR-verified, 14 corrections vs the 2022 transcription.\n')
    for i,p in enumerate(C['pages_raw']):
        f.write(f'\n# page {i+1}\n')
        for r in range(38): f.write(p[r*86:(r+1)*86].replace("'","`")+'\n')
open('../data/arcturus-digits.txt','w').write(s+'\n')
labels={'mirror':'Other hand, same finger (1↔0, 2↔9, 3↔8, index↔index)','samefinger':'Same finger, other key (4↔5, 6↔7)',
        'in':'Same hand, inward roll (toward the index finger)','cross':'Other hand, different finger',
        'out':'Same hand, outward roll (toward the pinky)','skip':'Same hand, skipping a finger','same':'Same key twice (double)'}
fin=[]
for k in ['mirror','samefinger','in','cross','out','skip','same']:
    o=sum(B[x,y] for x in range(10) for y in range(10) if CLS[x][y]==k); e=sum(E[x,y] for x in range(10) for y in range(10) if CLS[x][y]==k)
    fin.append({'cls':k,'label':labels[k],'obs':int(o),'exp':round(float(e),1),'oe':round(o/e,3),'z':round((o-e)/math.sqrt(e),1)})
direction=[]
for x in range(9):
    u,d=int(B[x,x+1]),int(B[x+1,x]); direction.append({'lo':x,'hi':x+1,'up':u,'down':d,'z':round((u-d)/math.sqrt(u+d),1)})
par=float(np.mean((a[:-1]+a[1:])%2==1))
lag=json.load(open('lag_kappa.json'))
tri=collections.Counter(s[i:i+3] for i in range(n-2))
data={
 'pages':[p.replace("'","`") for p in C['pages_raw']],
 'fixes':C['fixes'],'ocr_hist':C['ocr_agree_hist'],'ocr_weak':C['weak'],
 'counts':cnt.tolist(),'B':B.tolist(),'finger':fin,'direction':direction,'parity_alt':par,
 'per_page':json.load(open('per_page.json')),
 'plants':json.load(open('plants_results.json')),
 'markov_repeats':json.load(open('repeat_vs_markov.json')),
 'lag':{'lag':lag['lag'][:150],'z':lag['z'][:150]},
 'partition':{k:json.load(open(f'partition_scan_k{k}_L{L}.json')) for k,L in ((2,40),(3,24),(4,18))},
 'homophonic':[json.loads(open(f).read().strip().splitlines()[-1]) for f in ['log_homo_control_1.txt','log_homo_control_2.txt','log_homo_0_0.txt','log_homo_1_0.txt','log_homo_0_15000.txt','log_homo_1_15000.txt','log_homo_shuffled_5.txt']],
 'additive':json.load(open('additive_bound.json')),
 'tri':[tri.get(f'{i:03d}',0) for i in range(1000)],
}
if os.path.exists('wordsearch_tests.json'): data['ws_tests']=json.load(open('wordsearch_tests.json'))
if os.path.exists('../wordsearch/grids.json'): data['grids']=[{k:g[k] for k in ('puzzle','rows','width','height','words','words_found','words_missing')} for g in json.load(open('../wordsearch/grids.json'))]
json.dump(data,open('../data/report_data.json','w'),default=float)
print('ok', os.path.getsize('../data/report_data.json'), 'parity alternation', round(par,4))
for f in fin: print(f)
