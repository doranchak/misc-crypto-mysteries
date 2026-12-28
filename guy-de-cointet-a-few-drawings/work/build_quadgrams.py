"""Build an English quadgram log-probability table from public-domain Gutenberg books.
Usage: python3.11 -I work/build_quadgrams.py <download_dir> <out.json>
Books: 1342 Pride and Prejudice, 2701 Moby Dick, 6852 Venus in Furs, 1661 Sherlock Holmes,
       84 Frankenstein, 98 Tale of Two Cities, 2814 Dubliners, 345 Dracula.
"""
import sys, os, re, json, math, collections, subprocess
d, out = sys.argv[1], sys.argv[2]
os.makedirs(d, exist_ok=True)
c = collections.Counter()
for b in [1342, 2701, 6852, 1661, 84, 98, 2814, 345]:
    f = os.path.join(d, f'pg{b}.txt')
    if not os.path.exists(f) or os.path.getsize(f) < 10000:
        subprocess.run(['curl', '-s', '-L', '-m', '120', '-o', f, f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt'])
    t = re.sub(r'[^A-Z]', '', open(f, encoding='utf-8', errors='replace').read().upper())
    for i in range(len(t)-3):
        c[t[i:i+4]] += 1
n = sum(c.values())
json.dump({'n': n, 'floor': math.log10(0.01/n), 'q': {k: round(math.log10(v/n), 3) for k, v in c.items()}}, open(out, 'w'))
print('quadgrams', len(c), 'total', n)
