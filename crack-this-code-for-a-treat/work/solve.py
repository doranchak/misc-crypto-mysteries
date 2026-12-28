"""Decrypt lines 2-3 of r/codes 10sokn: 4 x 23 columnar transposition, columns read bottom-to-top.
Writes results/plaintext.txt and results/mapping.json and checks that re-encryption gives the post."""
import json,os
HERE=os.path.dirname(os.path.abspath(__file__)); RES=os.path.join(HERE,'..','results')
L2="EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO";L3="TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
C=L2+L3
ROWS,COLS=4,23
ORDER=[19,12,5,17,10,3,22,15,8,1,20,13,6,21,14,7,0,18,11,4,16,9,2]   # columns in the order they were read
def encrypt(p):
    return ''.join(p[r*COLS+c] for c in ORDER for r in range(ROWS-1,-1,-1))
def decrypt(c):
    grid=[[None]*COLS for _ in range(ROWS)];k=0
    for col in ORDER:
        for r in range(ROWS-1,-1,-1):
            grid[r][col]=c[k];k+=1
    return ''.join(''.join(row) for row in grid)
P=decrypt(C)
assert encrypt(P)==C
# the column order is itself a 7-column transposition of 0..22 (columns 5,3,1,6,0,4,2 read upward)
seven=[x for b in (5,3,1,6,0,4,2) for x in range(22,-1,-1) if x%7==b]
assert seven==ORDER, seven
# reversed ciphertext = ordinary keyed columnar (top-down) with a 7-periodic key
rev_order=ORDER[::-1]
assert ''.join(P[r*COLS+c] for c in rev_order for r in range(ROWS))==C[::-1]
mapping=[]
k=0
for col in ORDER:
    for r in range(ROWS-1,-1,-1):
        mapping.append(dict(cipher_pos=k,letter=C[k],row=r,col=col,plain_pos=r*COLS+col));k+=1
spaced="WELL DONE YOU HAVE FOUND THE SECRET MESSAGE TEXT SUCCESS TO TWO OH NINE TOP SECRET SO THAT I CAN CONGRATULATE YUO"
assert spaced.replace(' ','')==P
open(os.path.join(RES,'plaintext.txt'),'w').write(P+'\n'+spaced+'\n')
json.dump(dict(rows=ROWS,cols=COLS,order=ORDER,read='bottom-to-top',plaintext=P,mapping=mapping),open(os.path.join(RES,'mapping.json'),'w'),indent=1)
print(P);print(spaced)
for r in range(ROWS): print(P[r*COLS:(r+1)*COLS])
