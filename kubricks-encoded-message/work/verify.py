"""Independent check: 5-letter groups = columns of two 5x8 blocks; same take-off order in both; no scorer, no ng module."""
MSG='SGOAF HENNO MLEEA THEII SNFNA OLTNN CCRTF AIRRL RVNXY IRS6Y SUTOV AAR7Z AIUXZ RDIOX VE8XZ HSNXX'.split()
COLL='SGOAF HENNO MLEEA THEII SNFNA OLTNN CCRTF AIRRL RVNXY IRS6Y SUTOV AAR7Z AIUXZ RDIOX VE8XZ HNYXX'.split()
TAKE=[7,2,4,1,6,3,8,5]   # group i of a block is plaintext column TAKE[i]
def dec(g):
    out=[]
    for b in range(0,len(g),8):
        cols={TAKE[i]:g[b+i] for i in range(8)}
        for r in range(5): out.append(''.join(cols[c][r] for c in range(1,9)))
    return out
def enc(rows):
    out=[]
    for b in range(0,len(rows),5): 
        for c in TAKE: out.append(''.join(rows[b+r][c-1] for r in range(5)))
    return out
for n,g in (('message copy',MSG),('collation copy',COLL)):
    r=dec(g); print(n); print('\n'.join('  '+x for x in r)); assert enc(r)==g
fix='THOMASSCHELLINGCENTERFORINTERNATIONALAFFAIRSHARVARDUNIVERSITYUN8'+'76OOXXXX'+'ZYXVXZYZ'
rows=[fix[i:i+8] for i in range(0,80,8)]; e=enc(rows)
print('intended text enciphered:',' '.join(e)); print('differs from MSG at',[(i+1,a,b) for i,(a,b) in enumerate(zip(MSG,e)) if a!=b],'from COLL at',[(i+1,a,b) for i,(a,b) in enumerate(zip(COLL,e)) if a!=b])
