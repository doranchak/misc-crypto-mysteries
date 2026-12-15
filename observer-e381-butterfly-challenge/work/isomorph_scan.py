# Calibration: how often does English text (letters only) contain a 13-letter window with the same
# repetition pattern as the 13 numbers (only 4 distinct values: ABCDAABAACCBD)? Usage: python isomorph_scan.py <parquet>...
import sys, re
import pyarrow.parquet as pq
pat = [45, 33, 38, 31, 45, 45, 33, 45, 45, 38, 38, 33, 31]
def iso(seq):
    m = {}; return tuple(m.setdefault(x, len(m)) for x in seq)
target = iso(pat)
total = hits = low = 0
for f in sys.argv[1:]:
    t = pq.read_table(f, columns=['text'])
    for txt in t.column('text').to_pylist()[:300]:
        s = re.sub('[^A-Z]', '', txt.upper())
        for i in range(0, len(s) - 13, 1):
            w = s[i:i + 13]
            total += 1
            if len(set(w)) <= 4:
                low += 1
                if iso(w) == target: hits += 1
print('13-letter windows scanned: %d; windows with <=4 distinct letters: %d; exact isomorph hits: %d' % (total, low, hits))
