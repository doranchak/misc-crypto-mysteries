# For each plaintext letter, list the homophone sequence in stream order (cycle check)
import sys, collections
sys.path.insert(0, __import__('os').path.dirname(__file__))
from keytool import load_key, load_stream
key = load_key(sys.argv[1]); s = load_stream(sys.argv[2])
for kv in sys.argv[3:]:
    a, b = kv.split('=', 1); key[a] = b
seq = collections.defaultdict(list)
for i, ch in enumerate(s): seq[key[ch]].append(ch)
for l in sorted(seq):
    print(l, len(seq[l]), len(set(seq[l])), ''.join(seq[l]))
