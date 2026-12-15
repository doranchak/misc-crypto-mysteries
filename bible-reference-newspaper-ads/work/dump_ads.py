import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bible import *
D = json.load(open(os.path.join(HERE, "..", "data", "refs.json")))
B = load()
ad = int(sys.argv[1]); maxwhole = int(sys.argv[2]) if len(sys.argv) > 2 else 1
for ref in D["refs"]:
    if ref["ad"] != ad: continue
    print(f"## {ref['raw']}  -> {ref['book']} {ref['ch']}{('-'+str(ref['ch2'])) if ref.get('ch2') else ''} {ref['vs']}")
    if ref["book"] is None: continue
    if ref["vs"] is None:
        for c in range(ref["ch"], (ref.get("ch2") or ref["ch"]) + 1):
            print(f"   [{c}: whole ch, {nverses(B, ref['book'], c)} vv] 1: {verse(B, ref['book'], c, 1)}")
            if ref.get("ch2"): break
        continue
    for bk, c, v in expand(ref):
        t = verse(B, bk, c, v)
        print(f"   {c}:{v} {t if t else '*** OUT OF RANGE ***'}")
