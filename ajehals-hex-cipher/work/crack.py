import hashlib, sys
s=''.join(open('ciphertext.txt').read().split()).rstrip('%')
blocks=[s[32*k:32*k+32].lower() for k in range(16)]
targets=set(blocks)
words=set()
for f in sys.argv[1:]:
    for line in open(f, errors='ignore'):
        w=line.split()[0] if line.split() else ''
        if w: words.add(w)
found={}
def test(c):
    h=hashlib.md5(c.encode()).hexdigest()
    if h in targets: found.setdefault(h,set()).add(c)
suffixes=['','.',',','!','?',' ','\n',';',':',"'s"]
for w in words:
    for v in {w,w.lower(),w.upper(),w.capitalize()}:
        for suf in suffixes:
            test(v+suf)
for k,b in enumerate(blocks): print(k,b,found.get(b))
