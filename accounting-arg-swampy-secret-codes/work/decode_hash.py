"""Usage: python3 -I decode_hash.py arizona.json '#.0.8e.q...'
Sugarcane (Twine 1.4) bookmark hashes list the visited passages oldest-first as base-36 indexes into #storeArea."""
import json, sys
d = json.load(open(sys.argv[1])); names = [p['name'] for p in d['passages']]
out = []
for step, tok in enumerate(t for t in sys.argv[2].lstrip('#').split('.') if t):
    n = int(tok, 36)
    out.append(dict(step=step + 1, token=tok, index=n, passage=names[n] if n < len(names) else None))
    print(f"{step+1:2d}  {tok:>3} = {n:3d}  {names[n] if n < len(names) else '(no such passage: ignored by the engine)'}")
json.dump(out, open(sys.argv[3], 'w'), indent=1, ensure_ascii=False) if len(sys.argv) > 3 else None
