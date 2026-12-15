import sys
sys.path.insert(0, sys.argv[1])
from segscore import load, seg
d = load(sys.argv[2])
for fn in sys.argv[3:]:
    txts = []
    for line in open(fn):
        line = line.strip()
        if line.startswith("PLAIN "): txts.append(line[6:])
        elif fn.endswith(".truth"): txts.append(line)
    vals = []
    for t in txts[:5]:
        r = seg(t.upper(), d)
        vals.append(r[0])
    print(fn.split("/")[-1], " ".join("%.3f" % v for v in vals))
