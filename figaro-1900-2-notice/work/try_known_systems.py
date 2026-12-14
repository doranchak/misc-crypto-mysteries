import sys, json, re
sys.path.insert(0, '.')
from ct import L1, L2
codes = json.load(open('../results/mueller_codes.json'))
T98 = ["20 16 7 : 2 21 : 20 22 17 : 6 4 19 : 21 14 : 7 16 13",
       "5 10 : 14 : 4 6 . 18 : 21 22 . 2 : 17 : 14 6 . 7 2 10 : 21 : 20 16 22 7 :",
       "6 4 16 22 21 6 , 20 22 17 19 : 17 19 10 6 19 6 . 6 4 19 10 ."]
for s in codes:
    tab = dict(s['table'])
    if not any(re.fullmatch(r'\d+', k) for k in tab): continue
    def dec(txt):
        return re.sub(r'\d+', lambda m: (tab.get(m.group(0)) or '?').split('/')[0], txt).replace(', ', '').replace(',', '')
    print(s['num'], s['name'])
    print('   1900:', dec(L1 + ' / ' + L2))
    for t in T98: print('   1898:', dec(t))
