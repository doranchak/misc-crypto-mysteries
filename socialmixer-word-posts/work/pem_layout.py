import sys, json
sys.path.insert(0, 'work')
from smcode import *
from align import try_align
msgs = load_messages(sys.argv[1]); val = json.load(open(sys.argv[2]))
inv = {v: w for w, v in val.items()}
foot = b'\n-----END CERTIFICATE-----\n'
hdr_words = "fais Haye fais hemm".split()
res = []
for m in msgs:
    for fi, f in enumerate(m['fields']):
        # locate BEGIN anywhere (nibble offset multiple of 3 * word index or shifted)
        for start_w in range(len(f)):
            if f[start_w:start_w+4] == hdr_words: break
        else: continue
        best = None
        for off in range(start_w*3, len(f)*3):
            ag, cf, new = try_align(f, val, inv, foot, off)
            if cf == 0 and ag >= 3 and (best is None or ag > best[0]): best = (ag, off)
        if best:
            L_nib = best[1] + len(foot) * 2 - start_w * 3
            res.append((m['post'], m['sender'], m['recipient'], fi, start_w, len(f), best[1], L_nib // 2, (len(f) * 3 - best[1] - len(foot) * 2)))
for r in res: print(r)
