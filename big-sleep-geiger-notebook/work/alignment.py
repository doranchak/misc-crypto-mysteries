"""Explicit cell-by-cell source of the copied blocks.  Every run is checked against the table."""
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from pages import *
# word -> list of runs; run = (list of (row,col), note)
r=lambda row,*c:[(row,x) for x in c]; k=lambda col,*rows:[(x,col) for x in rows]
AL=[("RTFGO",[(k(11,3,4),"column 11, down"),(r(2,2,3),"row 2"),(r(2,9),"row 2, single letter")]),
("BLMPD",[(r(2,6,7,8),"row 2"),(r(3,2),"single letter"),(r(3,6),"single letter")]),
("CXRVE",[(r(3,9,8),"row 3, backwards"),(r(3,11,12),"row 3"),(r(3,7),"single letter")]),
("GPAN",[(r(3,1,2,3,4),"row 3")]),("LDXEC",[(r(3,5,6,8,7,9),"row 3, E and X swapped")]),
("LRVLQ",[(r(3,10,11,12),"row 3 (final W left out)"),(r(4,1,2),"row 4, start")]),
("WKOUX",[(r(5,7,9,10,11,12),"row 5, D skipped")]),("JOCEFH",[(r(4,3,4,5,6,7,9),"row 4, T skipped")]),("XE",[(r(3,8,7),"row 3, backwards")]),
("WFEL",[(k(7,5,4,3,2),"column 7, up")]),("DTXMOCH",[(k(8,5,4,3,2),"column 8, up"),(k(9,2,3,4),"column 9, down (K left out)")]),("CRTU",[(k(11,2,3,4,5),"column 11, down")])]
tot=run=0; out=[]
for w,rs in AL:
    s="".join(TABLE[a][b-1] for cells,_ in rs for a,b in cells); assert s==w,(s,w)
    tot+=len(w); run+=sum(len(c) for c,_ in rs if len(c)>1); out.append(dict(word=w,runs=[dict(cells=c,note=n) for c,n in rs]))
print("letters",tot,"in runs of 2+",run,"longest run",max(len(c) for _,rs in AL for c,_ in rs))
json.dump(out,open(H+"/../results/alignment.json","w"))
