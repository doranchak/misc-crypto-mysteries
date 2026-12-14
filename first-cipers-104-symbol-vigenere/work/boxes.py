#!/opt/homebrew/bin/python3.11
"""Glyph boxes (x ranges in the -2.5 deg deskewed photo, results/seg/rot.jpg), one list per text line,
derived from connected components (segment.py) with merged pairs split by hand."""
import json
B=json.load(open('../results/seg/boxes.json'))
BANDS=[(380,590),(650,870),(950,1160),(1280,1460),(1570,1770),(1880,2080)]
def glyphs_of(line):
    out=[[b[0],b[2]] for b in B[line] if b[5]=='G' and b[4]>500]
    return out
L=[glyphs_of(i) for i in range(6)]
# line 1: split VF|TIL and TRANS|RCORN
l=L[0]; i=[k for k,b in enumerate(l) if b[0]==788][0]; l[i:i+1]=[[788,950],[953,1052]]
i=[k for k,b in enumerate(l) if b[0]==1758][0]; l[i:i+1]=[[1758,1915],[1925,2023]]
# line 4: split MARS|OVER, SQD|bars
l=L[3]; i=[k for k,b in enumerate(l) if b[0]==138][0]; l[i:i+1]=[[138,300],[305,461]]
i=[k for k,b in enumerate(l) if b[0]==3703][0]; l[i:i+1]=[[3703,3815]]
BOXES=L
if __name__=='__main__':
    for i,l in enumerate(L): print(i+1,len(l))
