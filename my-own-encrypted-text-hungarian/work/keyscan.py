import re, collections, math, numpy as np
import os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sources') + '/'
def clean(raw):
    body = raw[raw.index('<poem>') + 6: raw.index('</poem>')]
    body = re.sub(r'<ref>.*?</ref>', '', body, flags=re.S).replace("'''", '')
    body = re.sub(r'^:+', '', body, flags=re.M); body = re.sub(r'^ +', '', body, flags=re.M)
    return body.strip('\n')
texts = [clean(open(D + 'toldi_00_elohang.wiki').read())] + [clean(open(D + 'toldi_%02d.wiki' % i).read()) for i in range(1, 13)]
full = '\n\n'.join(texts)
p = open('../plaintext.txt', 'rb').read(); c = open('../ciphertext.bin', 'rb').read()
kb = np.array([((a ^ b).bit_length() - 1 if a ^ b else 5) for a, b in zip(p, c)])
n = len(kb)
def scan(keyseq, name):
    keyseq = np.array(keyseq)
    best = []
    for off in range(0, len(keyseq) - 1000):
        seg = keyseq[off:off + n]; m = len(seg)
        kk = kb[:m]
        # conditional entropy H(kb | seg)
        j = collections.Counter(zip(seg.tolist(), kk.tolist()))
        mm = collections.Counter(seg.tolist())
        h = -sum(v / m * math.log2(v / mm[a]) for (a, b), v in j.items())
        best.append((h, off, m))
    best.sort()
    print(name, best[:3])
for nl in ('\r\n', '\n'):
    t = full.replace('\n', nl)
    scan(list(t.encode('utf-8')), 'bytes' + repr(nl))
    scan([ord(ch) for ch in t], 'chars' + repr(nl))
