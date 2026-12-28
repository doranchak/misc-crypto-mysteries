"""Show a key's decoding: phoneme strings per word and the dictionary word if matched (no raw junk: unmatched words shown as '?')."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import phon_dict, transcription
D = phon_dict.load(sys.argv[1], sys.argv[2])
res = json.load(open(sys.argv[3]))
idx = int(sys.argv[4]) if len(sys.argv) > 4 else 0
key = res[idx]['key']
for ln in transcription.LINES:
    out = []
    for w in ln.split():
        pr = tuple(key[g] for g in w)
        e = D.get(pr)
        out.append(e[1] if e else '?')
    print(' '.join(out))
print(' '.join(f'{transcription.pretty(g)}={p}' for g, p in sorted(key.items(), key=lambda kv: kv[1])))
