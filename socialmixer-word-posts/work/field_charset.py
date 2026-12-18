import sys, json, collections, string
sys.path.insert(0, 'work')
from smcode import *
msgs = load_messages(sys.argv[1]); val = json.load(open(sys.argv[2]))
B64 = set((string.ascii_letters + string.digits + '+/=').encode())
for kind in ['cert0', 'f0', 'f1', 'f2']:
    cnt = collections.Counter(); tot = 0
    for m in msgs:
        iscert = m['fields'][0][:4] == ['fais', 'Haye', 'fais', 'hemm']
        for fi, f in enumerate(m['fields']):
            k = ('cert0' if iscert and fi == 0 else f'f{fi}')
            if k != kind: continue
            nib = decode_field(f, val)
            for i in range(0, len(nib) - 1, 2):
                pr = nib[i:i+2]
                if '?' in pr: continue
                if kind == 'cert0' and i < 56: continue
                b = int(pr, 16); tot += 1
                cnt['b64' if b in B64 else ('nl' if b == 10 else ('zero' if b == 0 else ('print' if 32 <= b < 127 else 'bin')))] += 1
    print(kind, tot, dict(cnt))
