# Apply a symbol->letter key (KEY line from azsolve, codes = ASCII ords) to a stream; show per-symbol contexts
import sys, re, collections
def load_key(path, rank=0):
    keys = [l for l in open(path) if l.startswith('KEY')]
    return {chr(int(a)): b for a, b in re.findall(r'(\d+)=(\w)', keys[rank])}
def load_stream(path):
    return ''.join(chr(int(x)) for x in open(path).read().split())
if __name__ == '__main__':
    key = load_key(sys.argv[1]); s = load_stream(sys.argv[2])
    for kv in sys.argv[3:]:
        a, b = kv.split('='); key[a] = b
    pt = ''.join(key.get(ch, '?') for ch in s)
    print(pt)
    pos = collections.defaultdict(list)
    for i, ch in enumerate(s): pos[ch].append(i)
    for ch in sorted(pos, key=lambda x: key.get(x, '?')):
        ctx = ' '.join(pt[max(0, i-3):i] + pt[i].upper() + pt[i+1:i+4] for i in pos[ch])
        print(repr(ch), key.get(ch), len(pos[ch]), ctx)
