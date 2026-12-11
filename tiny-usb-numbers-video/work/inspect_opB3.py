import re, glob, sys, base64
sys.path.insert(0, 'work')
from chain import *
def load(cid):
    t = open(glob.glob('source/comment_%s_*' % cid)[0]).read()
    t = re.sub(r'^\D*(Page|Pages)[^:]*:', '', t)
    return [n for n in map(int, re.findall(r'\d+', t)) if 1 <= n <= 26]
op = load('g6p3foh') + load('g6pcjvm') + load('g6pcnrg')
ph, rest, bad, amb = best_b64(letters(op))
L3 = b64_lenient(rest)
groups = L3.split(' ')
L4 = ''.join(chr(int(w, 2)) for w in groups[1:-1])   # skip partial first/last
print('first groups', groups[:16])
print('L4 head', L4[:40])
# re-encode the decoded L4 back to binary and compare char by char with OP's groups
re3 = [bin(ord(c))[2:] for c in L4]
diff = [(i, a, b) for i, (a, b) in enumerate(zip(groups[1:], re3)) if a != b]
print('group diffs', diff[:5])
# now check the inner base64 of L4: decode, re-encode, compare
s = L4[1:]  # phase so that blocks align (L4 index 2 in full = index 1 here)
dec = base64.b64decode(s[:len(s)//4*4]).decode('latin1')
print('L5 head', repr(dec[:80]))
reenc = base64.b64encode(dec.encode('latin1')).decode()
print('inner re-encode identical:', reenc == s[:len(reenc)])
