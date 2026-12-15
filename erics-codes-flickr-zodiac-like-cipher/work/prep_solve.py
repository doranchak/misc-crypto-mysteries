"""Write wsolve input files from the transcription: real stream (dots = word starts), no-dots variant,
and a shuffled-glyph null control. Glyph ids follow order of first appearance (no key knowledge used)."""
import sys, random
sys.path.insert(0, sys.argv[2])
from parse_tx import load
out = sys.argv[3]
stream = [x for r in load(sys.argv[1]) for x in r]
ids = {}
for x in stream: ids.setdefault(x['g'], len(ids))
g = [ids[x['g']] for x in stream]
ws = [1] + [1 if stream[i - 1]['dot'] else 0 for i in range(1, len(stream))]
def write(fn, g, ws):
    with open(fn, 'w') as f:
        f.write('%d %d\n' % (len(g), len(ids)))
        for a, b in zip(g, ws): f.write('%d 0 %d\n' % (a, b))
write(out + '/real_dots.txt', g, ws)
write(out + '/real_nodots.txt', g, [1] + [0] * (len(g) - 1))
rnd = random.Random(1)
for k in range(5):
    gg = g[:]; rnd.shuffle(gg)
    write(out + '/null%d_dots.txt' % k, gg, ws)
with open(out + '/step0.txt', 'w') as f:
    f.write('%d 1 0\n' % len(ids)); f.write('0\n' * len(ids))
with open(out + '/glyph_ids.txt', 'w') as f:
    f.write(' '.join(sorted(ids, key=ids.get)) + '\n')
print(len(g), len(ids), sum(ws))
