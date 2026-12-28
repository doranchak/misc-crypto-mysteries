# QWERTY keyboard-walk maps, derived empirically from the r/codes 85s5mx Valentine cipher.
rows=["QWERTYUIOP","ASDFGHJKL","ZXCVBNM"]
where={ch:(r,i) for r,row in enumerate(rows) for i,ch in enumerate(row)}
def R(x): r,i=where[x]; return rows[r][(i+1)%len(rows[r])]
def L(x): r,i=where[x]; return rows[r][(i-1)%len(rows[r])]
def _get(r,i):
    return rows[r][i] if 0<=i<len(rows[r]) else None
def U(x):
    r,i=where[x]
    if r==1: return rows[0][i]                    # home -> top, same column
    if r==2: return rows[1][i+1]                  # bottom -> home, one to the right
    # top -> wraps to bottom, one to the left; if no key there keep moving up
    if i==0: return 'Z'
    return _get(2,i-1) or _get(1,i) or rows[0][i]
def D(x):
    r,i=where[x]
    if r==0: return _get(1,i) or rows[0][i]       # top -> home same column (P stays P)
    if r==1: return _get(2,i) or rows[0][i]       # home -> bottom same column (K->I, L->O wrap)
    return rows[0][i+1]                           # bottom -> wraps to top, one to the right
moves={'U':U,'R':R,'D':D,'L':L}
if __name__=='__main__':
    for m,f in moves.items(): print(m,''.join(f(chr(65+i)) for i in range(26)))
