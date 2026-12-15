"""dec29.py IDX...: decode with the DIA/DJA table T29 (1879-1883): a digit followed by a comma is a second letter
(1=e 1,=v 2=t 2,=l 3=n 3,=h 4=c 4,=y 5=i 5,=x 6=u 6,=f 7=d 7,=p 8=o 8,=j 9=b 9,=q 0=r d=m e=g i=z j=s n=a)."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from screen import load_trans
M = {'0': 'r', '1': 'e', '1,': 'v', '2': 't', '2,': 'l', '3': 'n', '3,': 'h', '4': 'c', '4,': 'y', '5': 'i', '5,': 'x',
     '6': 'u', '6,': 'f', '7': 'd', '7,': 'p', '8': 'o', '8,': 'j', '9': 'b', '9,': 'q', 'd': 'm', 'e': 'g', 'i': 'z', 'j': 's', 'n': 'a'}
def dec(t):
    t = re.sub(r'\{([^|}]*)\|[^}]*\}', r'\1', t).replace(' / ', ' ')
    out = []; i = 0
    while i < len(t):
        c = t[i]
        if c.isdigit() and i + 1 < len(t) and t[i+1] == ',' and c + ',' in M:
            out.append(M[c + ',']); i += 2; continue
        lc = c.lower()
        if c.isdigit() or (lc in M and not c.isupper()): out.append(M.get(lc, c))
        else: out.append(c)
        i += 1
    return ''.join(out)
R = load_trans()
for a in sys.argv[1:]:
    i = int(a); print(i, R[i]['date'], R[i]['sig'], '|', R[i]['text']); print('   =>', dec(R[i]['text']))
