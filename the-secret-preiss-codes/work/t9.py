import collections
K={'a':2,'b':2,'c':2,'d':3,'e':3,'f':3,'g':4,'h':4,'i':4,'j':5,'k':5,'l':5,'m':6,'n':6,'o':6,'p':7,'q':7,'r':7,'s':7,'t':8,'u':8,'v':8,'w':9,'x':9,'y':9,'z':9}
words=set(w.strip().lower() for w in open('/usr/share/dict/words') if w.strip().isalpha())
idx=collections.defaultdict(list)
for w in words:
    idx[''.join(str(K[c]) for c in w)].append(w)
for q in ['6397644','639','7644','532','67','5655','737747474733']:
    print(q, sorted(idx.get(q,[]))[:40])
# two-word splits of 6397644
for i in range(1,7):
    a,b=idx.get('6397644'[:i],[]),idx.get('6397644'[i:],[])
    if a and b: print(i, a[:10], b[:10])
