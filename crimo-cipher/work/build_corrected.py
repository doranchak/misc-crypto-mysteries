import json, difflib, collections
D = json.load(open('pages.json')); P = [list(p) for p in D['pages_raw']]
O = json.load(open('ocr_lines.json'))
# (page 1-based, offset in raw page, old, new) confirmed visually in all 3 printed copies
FIX = [(4,595,'4','1'),(4,758,'4','1'),(4,775,'4','1'),(4,3098,'8','9'),(4,3117,'0','9'),
       (5,1118,'3','8'),
       (6,345,'0','6'),(6,382,'8','6'),(6,407,'6','8'),(6,432,'8','6'),(6,634,'4','1'),
       (6,3201,'4','1'),(6,3261,'8','6'),(6,3266,'8','6')]
for pg,pos,old,new in FIX:
    assert P[pg-1][pos]==old, (pg,pos,P[pg-1][pos]); P[pg-1][pos]=new
P = [''.join(p) for p in P]
# verification: per position count OCR copies agreeing
agree = [[0]*3268 for _ in range(9)]
for i in range(1,28):
    pg=(i-1)%9; ref=P[pg]; o=''.join(O[str(i)])
    sm=difflib.SequenceMatcher(None, ref, o, autojunk=False)
    for tag,a1,a2,b1,b2 in sm.get_opcodes():
        if tag=='equal':
            for k in range(a2-a1): agree[pg][a1+k]+=1
hist=collections.Counter(a for pg in agree for a in pg)
print('positions by # of OCR copies agreeing:', sorted(hist.items()))
weak=[(pg+1,k,k//86+1,k%86+1,P[pg][k]) for pg in range(9) for k in range(3268) if agree[pg][k]<2]
print('weak:',weak)
stream = ''.join(P)
digits = stream.replace("'", '')
json.dump({'pages_raw':P,'stream_raw':stream,'digits':digits,'fixes':FIX,'ocr_agree_hist':sorted(hist.items()),'weak':weak},
          open('corrected.json','w'))
print(len(stream), len(digits))
