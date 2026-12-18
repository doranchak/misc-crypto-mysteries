"""u/Awesomenessiss's comment dke57kx (r/ciphers 5xscb8): align it with u/Ptyalin's
number, list every substitution, and test the letters for a hidden message.

python3 work/comment_align.py   (run from the report folder)
writes results/comment_alignment.tsv and results/comment_analysis.txt
"""
import collections, difflib, json, re

K = open('src/number.txt').read().strip()
C = json.load(open('src/comments_ciphers_5xscb8.json'))['data'][0]['body'].strip()
out = []
p = lambda *a: out.append(' '.join(str(x) for x in a))

letters = ''.join(c for c in C if c.isalpha())
digits = sum(c.isdigit() for c in C)
p('1. The comment')
p('  ', len(C), 'characters =', len(letters), 'letters +', digits, 'digits')

# expand A1Z26 letters back to two-digit numbers
E = ''.join('%02d' % (ord(c) - 64) if c.isalpha() else c for c in C)
p('   letters -> A1Z26 pairs gives', len(E), 'digits; posted number has', len(K))
ops = [o for o in difflib.SequenceMatcher(None, K, E, autojunk=False).get_opcodes() if o[0] != 'equal']
p('   differences from the posted number:', ops)
cands = [j for j in range(len(K)) if K[:j] + K[j + 1:] == E]
p('   deleting the digit at 1-based position', ' or '.join(str(j + 1) for j in cands),
  'of the posted number gives the expanded comment exactly')
j = cands[0]
p('   context: ...%s[%s]%s...  (pair %d of the posted number is "00"; pairs ...%s...)' % (K[j - 8:j], K[j], K[j + 1:j + 9], j // 2 + 1,
  ' '.join(K[i:i + 2] for i in range(j - 8 - (j - 8) % 2, j + 10, 2))))
R = E[:j] + '0' + E[j:]
p('   restoring the 0 gives the posted number:', R == K)
p('   expanded comment mod 17 =', int(E) % 17, '(not a Tupper constant on its own); restored mod 17 =', int(R) % 17)

# where did each letter come from (positions in the posted number)
toks = re.findall(r'[A-Z]|\d', C)
i = 0; rows = []
for t in toks:
    if t.isalpha():
        kpos = i if i < j else i + 1          # map back across the lost 0
        assert K[kpos:kpos + 2] == '%02d' % (ord(t) - 64)
        rows.append((len(rows) + 1, kpos + 1, kpos // 2 + 1, K[kpos:kpos + 2], t, i + 1))
        i += 2
    else:
        i += 1
ev = [q for q in range(0, len(K) - 1, 2) if 1 <= int(K[q:q + 2]) <= 26]
p()
p('2. Which pairs became letters')
p('   fixed pairs of the posted number (digits 1-2, 3-4, ...):', len(K) // 2, '+ lone digit' if len(K) % 2 else '(no digit left over)')
p('   pairs in 01..26:', len(ev), '; pairs replaced by letters:', len(rows))
p('   replaced set == in-range set:', [r[1] - 1 for r in rows] == ev)
p('   all replaced pairs start on an odd digit of the posted number:', all((r[1] - 1) % 2 == 0 for r in rows))

p()
p('3. The 81 letters')
p('  ', letters)
f = collections.Counter(letters); n = len(letters)
ic = sum(v * (v - 1) for v in f.values()) / (n * (n - 1))
p('   counts', ' '.join('%s%d' % (k, f[k]) for k in sorted(f)), '; missing:', ''.join(c for c in map(chr, range(65, 91)) if c not in f))
p('   IC %.4f (random letters 0.0385, English 0.066)' % ic)
W = set(w.strip().upper() for w in open('/usr/share/dict/words') if len(w.strip()) >= 4)
hits = [(q, letters[q:q + k]) for k in range(4, 10) for q in range(n - k + 1) if letters[q:q + k] in W]
p('   dictionary words (4+ letters, /usr/share/dict/words) in the letter string:', hits or 'none')
for s in range(1, 26):
    t = ''.join(chr((ord(c) - 65 + s) % 26 + 65) for c in letters)
    h = [t[q:q + k] for k in range(5, 10) for q in range(n - k + 1) if t[q:q + k] in W]
    if h: p('   Caesar +%d: 5+ letter words %s' % (s, h))
p('   (every letter is fixed by the posted number, so the letters cannot carry a second message)')

with open('results/comment_alignment.tsv', 'w') as fh:
    fh.write('n\tdigit_pos_in_k\tpair_no_in_k\tpair\tletter\tchar_pos_in_comment_expanded\n')
    for r in rows: fh.write('\t'.join(map(str, r)) + '\n')
open('results/comment_analysis.txt', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
