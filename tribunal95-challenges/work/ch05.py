import sys, codecs
sys.path.insert(0, sys.argv[1])
from morse import decode
t = open(sys.argv[2]).read()
B = ''.join(l.strip() for l in t.split('\n') if l.startswith('    ') and l.strip())
bits = ''.join('0' if c == 'i' else '1' for c in B)
s = bytes(int(bits[i:i+8], 2) for i in range(0, len(bits), 8)).decode()
r = codecs.decode(s, 'rot13')
print('rot13 words:', sorted(set(r.replace(' ', '|').replace('dot','.').replace('dash','-').replace('slash','/'))))
m = ' '.join(tok.replace('dot','.').replace('dash','-') if tok != 'slash' else '/' for tok in [
    ''.join(w) for w in [r.split(' ')]][0] for _ in [0]) if False else None
toks = r.split(' ')
morse = ' '.join('/' if tk == 'slash' else tk.replace('dot', '.').replace('dash', '-') for tk in toks)
print(morse[:200])
cur = morse
for lvl in range(5):
    cur = decode(cur); print(lvl+1, cur[:400])
    if set(cur) - set('.-/ '): break
open(sys.argv[3], 'w').write(cur)
