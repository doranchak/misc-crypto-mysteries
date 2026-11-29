import json, sys
from ids import SEQ
from stroke_fit import NAMES
fit=json.load(open(sys.argv[1]))
rows=[]
for r in range(1,9):
    for g in fit[str(r)]:
        up=''.join(n[1] for n in NAMES if n[0]=='U' and n in g['on'])
        lo=''.join(n[1] for n in NAMES if n[0]=='L' and n in g['on'])
        rows.append((r,up,lo))
for i,(r,up,lo) in enumerate(rows):
    print(f"g{i+1:3d} r{r} id{SEQ[i]:>3} top[{up:<6}] bot[{lo:<6}]")
