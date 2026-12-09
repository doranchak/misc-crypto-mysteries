from PIL import Image
import numpy as np
from scipy import ndimage

def load(p):
    return np.array(Image.open(p).convert('L')) < 110

BRO = load('crop_pg54-54.png'); POST = load('crop_pg53.png')

def split2(ink, band, x0, x1, lo=.35, hi=.65):
    sub = ink[band[0]:band[1], x0:x1]; col = sub.sum(axis=0); L = x1-x0
    cut = min(range(int(L*lo), int(L*hi)), key=lambda i: col[i])
    return (x0, x0+cut), (x0+cut, x1)

def measure(ink, band, x0, x1):
    cell = ink[band[0]:band[1], x0:x1]
    ys, xs = np.where(cell)
    cell = cell[ys.min():ys.max()+1, xs.min():xs.max()+1]
    edt = ndimage.distance_transform_edt(np.pad(cell, 1))[1:-1, 1:-1]
    v = np.sort(edt[cell])[::-1]
    return float(v[:max(4, len(v)//4)].mean())

# ---- Brokaw (x already relative to crop, +150 offset used before) ----
OB = 150
BB = {'1':(760,890),'2':(990,1118),'3':(1285,1418),'4':(1462,1598),'5':(1735,1878)}
TH_b  = split2(BRO, BB['1'], OB+79, OB+205)
TA_b  = split2(BRO, BB['2'], OB+115, OB+229)
TO3_b = split2(BRO, BB['3'], OB+531, OB+631)
AT4_b = split2(BRO, BB['4'], OB+265, OB+344)
TO4_b = split2(BRO, BB['4'], OB+516, OB+603)
BRO_CH = [
 ('T','THIS',BB['1'],*TH_b[0]), ('T','NEXT',BB['1'],OB+729,OB+787),
 ('T','TAKE',BB['2'],*TA_b[0]), ('A','TAKE',BB['2'],*TA_b[1]),
 ('A','PENACILIN',BB['2'],OB+663,OB+707),
 ('A','DEATH-3',BB['3'],OB+285,OB+331), ('T','DEATH-3',BB['3'],OB+340,OB+388),
 ('T','TO-3',BB['3'],*TO3_b[0]),
 ('A','AMERICA-1',BB['3'],OB+729,OB+782), ('A','AMERICA-2',BB['3'],OB+1112,OB+1156),
 ('A','DEATH-4',BB['4'],*AT4_b[0]), ('T','DEATH-4',BB['4'],*AT4_b[1]),
 ('T','TO-4',BB['4'],*TO4_b[0]), ('A','ISRAEL',BB['4'],OB+880,OB+936),
 ('A','ALLAH-1',BB['5'],OB+141,OB+203), ('A','ALLAH-2',BB['5'],OB+355,OB+404),
 ('A','GREAT',BB['5'],OB+964,OB+1010), ('T','GREAT',BB['5'],OB+1055,OB+1128)]

# ---- NY Post ----
OP = 200
PB = {'1':(779,905),'2':(1020,1131),'3':(1315,1419),'4':(1499,1605),'5':(1761,1896)}
TH_p  = split2(POST, PB['1'], OP+68, OP+194)
TA_p  = split2(POST, PB['2'], OP+100, OP+214)
TO3_p = split2(POST, PB['3'], OP+517, OP+616)
TO4_p = split2(POST, PB['4'], OP+497, OP+583)
POST_CH = [
 ('T','THIS',PB['1'],*TH_p[0]), ('T','NEXT',PB['1'],OP+721,OP+777),
 ('T','TAKE',PB['2'],*TA_p[0]), ('A','TAKE',PB['2'],*TA_p[1]),
 ('A','PENACILIN',PB['2'],OP+651,OP+695),
 ('A','DEATH-3',PB['3'],OP+269,OP+314), ('T','DEATH-3',PB['3'],OP+325,OP+373),
 ('T','TO-3',PB['3'],*TO3_p[0]),
 ('A','AMERICA-1',PB['3'],OP+712,OP+764), ('A','AMERICA-2',PB['3'],OP+1100,OP+1142),
 ('A','DEATH-4',PB['4'],OP+243,OP+283), ('T','DEATH-4',PB['4'],OP+284,OP+324),
 ('T','TO-4',PB['4'],*TO4_p[0]), ('A','ISRAEL',PB['4'],OP+870,OP+920),
 ('A','ALLAH-1',PB['5'],OP+119,OP+181), ('A','ALLAH-2',PB['5'],OP+334,OP+382),
 ('A','GREAT',PB['5'],OP+944,OP+991), ('T','GREAT',PB['5'],OP+1037,OP+1108)]

FBI9 = {('T','THIS'),('T','NEXT'),('T','TAKE'),('A','PENACILIN'),
        ('A','DEATH-3'),('T','TO-3'),('T','TO-4'),('A','ALLAH-1'),('T','GREAT')}

def table(ink, CH, name):
    out = {}
    for ch, w, band, x0, x1 in CH:
        out[(ch, w)] = measure(ink, band, x0, x1)
    # normalise within letter class (z-score)
    for L in 'AT':
        ks = [k for k in out if k[0] == L]
        vals = np.array([out[k] for k in ks])
        mu, sd = vals.mean(), vals.std()
        for k in ks: out[k] = (out[k]-mu)/sd
    return out

B = table(BRO, BRO_CH, 'Brokaw'); P = table(POST, POST_CH, 'Post')
keys = list(B.keys())
print(f'{"char":22s} {"Brokaw z":>9s} {"Post z":>8s}   FBI-9')
for k in sorted(keys, key=lambda k: -(B[k]+P[k])):
    print(f'{k[0]+" of "+k[1]:22s} {B[k]:9.2f} {P[k]:8.2f}   {"YES" if k in FBI9 else "-"}')
bv = np.array([B[k] for k in keys]); pv = np.array([P[k] for k in keys])
print('\nPearson r (Brokaw vs Post stroke z):', round(float(np.corrcoef(bv,pv)[0,1]),3))
sel = np.array([1 if k in FBI9 else 0 for k in keys], bool)
print('mean z, FBI-9 selected : Brokaw %.2f  Post %.2f' % (bv[sel].mean(), pv[sel].mean()))
print('mean z, not selected   : Brokaw %.2f  Post %.2f' % (bv[~sel].mean(), pv[~sel].mean()))
comb = bv+pv
order = np.argsort(-comb)
print('\nTop 9 by combined weight:', [keys[i][0]+'('+keys[i][1]+')' for i in order[:9]])
print('FBI 9 recovered in top 9:', sum(1 for i in order[:9] if keys[i] in FBI9), '/ 9')

import json
json.dump({'brokaw':{k[0]+'|'+k[1]:round(v,3) for k,v in B.items()},
           'post':{k[0]+'|'+k[1]:round(v,3) for k,v in P.items()},
           'fbi9':[k[0]+'|'+k[1] for k in FBI9],
           'pearson_r':round(float(np.corrcoef(bv,pv)[0,1]),4)},
          open('stroke_data.json','w'), indent=1)
print('wrote stroke_data.json')
