# List PNG chunks and check for data after IEND.
import os, struct
here = os.path.dirname(os.path.abspath(__file__))
b = open(os.path.join(here, '..', 'src', 'c7b0r5oenj7i1.png'), 'rb').read()
p, counts = 8, {}
while p < len(b):
    L = struct.unpack('>I', b[p:p + 4])[0]; t = b[p + 4:p + 8].decode('latin-1')
    counts[t] = counts.get(t, 0) + 1
    if t != 'IDAT': print(t, L, b[p + 8:p + 8 + min(L, 40)])
    p += 12 + L
    if t == 'IEND': break
print('file size', len(b), 'chunk counts', counts, 'bytes after IEND', len(b) - p)
