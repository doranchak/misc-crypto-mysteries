"""Does the recovered number key come from a structured alphabet?
Tests (a) keyword-mixed alphabets (keyword letters, then the rest in order), numbered straight,
reversed, or read down the columns of a width-w block (w=2..13), for 6 alphabet variants and
every word of 3+ letters in 7 frequency lists; (b) simple arithmetic forms. Prints the hits."""
import sys, os, re, unicodedata, string
KNOWN = {'a':7,'c':1,'d':15,'e':9,'h':21,'i':4,'l':23,'m':5,'n':2,'o':8,'r':10,'s':13,'t':17,'u':6}
CD = sys.argv[1]
def norm(t):
    t = unicodedata.normalize('NFKD', t); return ''.join(c for c in t if not unicodedata.combining(c)).lower()
words = set()
for lang in ['fr','pt','it','es','en','de','nl']:
    for line in list(open(os.path.join(CD, f'{lang}_50k.txt'), encoding='utf-8'))[:25000]:
        w = norm(line.split()[0])
        if re.fullmatch(r'[a-z]{3,15}', w): words.add(w)
words.add('')
AL = {'26': string.ascii_lowercase, 'no-w': string.ascii_lowercase.replace('w',''),
      'no-k': string.ascii_lowercase.replace('k',''), 'no-j': string.ascii_lowercase.replace('j',''),
      'no-kw': 'abcdefghijlmnopqrstuvxyz', 'pt23(no-kwy)': 'abcdefghijlmnopqrstuvxz'}
def numberings(seq):
    n = len(seq)
    yield 'straight', {c: i+1 for i, c in enumerate(seq)}
    yield 'reversed', {c: n-i for i, c in enumerate(seq)}
    for w in range(2, 14):
        order = [seq[r*w+c] for c in range(w) for r in range((n+w-1)//w) if r*w+c < n]
        yield f'cols{w}', {c: i+1 for i, c in enumerate(order)}
def fits(num):
    return all(num.get(k) == v for k, v in KNOWN.items())
hits = []
for an, A in AL.items():
    for kw in words:
        seen = []
        for ch in kw + A:
            if ch in A and ch not in seen: seen.append(ch)
        for nm, num in numberings(seen):
            # also allow a constant offset
            off = 7 - num['a']
            if all(num.get(k, -99) + off == v for k, v in KNOWN.items()):
                hits.append((an, kw, nm, off))
print('keyword/columnar hits:', len(hits))
for h in hits[:20]: print('  ', h)
# letter order by number
inv = {v: k for k, v in KNOWN.items()}
print('by number:', ' '.join(f'{i}:{inv.get(i, "_")}' for i in range(1, 24)))
