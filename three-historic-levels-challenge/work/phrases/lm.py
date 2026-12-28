import numpy as np, re, unicodedata
def norm(s):
    s = unicodedata.normalize('NFKD', s.lower())
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z]', '', s.replace('æ','ae').replace('œ','oe'))
def build(txt):
    a = np.frombuffer(norm(txt).encode(), dtype=np.uint8).astype(np.int64) - 97
    c1 = np.bincount(a, minlength=26) + 1.0
    c2 = np.bincount(a[:-1]*26+a[1:], minlength=26**2).reshape(26,26) + 0.0
    c3 = np.bincount((a[:-2]*26+a[1:-1])*26+a[2:], minlength=26**3).reshape(26,26,26) + 0.0
    c4 = np.bincount(((a[:-3]*26+a[1:-2])*26+a[2:-1])*26+a[3:], minlength=26**4).reshape(26,26,26,26) + 0.0
    p1 = c1/c1.sum()
    p2 = (c2 + p1[None,:]) / (c2.sum(1,keepdims=True)+1)
    p3 = (c3 + 2*p2[None]) / (c3.sum(2,keepdims=True)+2)
    p4 = (c4 + 3*p3[None]) / (c4.sum(3,keepdims=True)+3)
    return np.log(p4).astype(np.float32), np.log(p3).astype(np.float32), np.log(p2).astype(np.float32), np.log(p1).astype(np.float32)
