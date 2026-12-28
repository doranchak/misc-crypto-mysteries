"""Stages 2-4 of ROVER (u/anon00f, r/codes 1ce851u).

2. Vigenere-decrypt the QR text with the key ROSALINDELSIEFRANKLIN (the full
   name of the ExoMars rover's namesake, Rosalind Elsie Franklin).  The key
   runs over letters only; spaces are kept, so the 60 groups survive.
3. Each group is an anagram ("ookl ofr arsmagna" = look for anagrams) of an
   English word.  Every word starts with B, E, F or J.
4. The initials are DNA: E=A, B=T, J=G, F=C (fixed by the ATG start codon).
   60 bases = 20 codons, translated with the standard genetic code:
   MAGNIFICENT NAILED IT + stop codon.

Run:  /opt/homebrew/bin/python3.11 -I work/solve.py
"""
import collections, itertools, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CT = open(os.path.join(ROOT, 'results', 'qr_text.txt')).read().strip()
KEY = 'ROSALINDELSIEFRANKLIN'


def vig(text, key, sign=-1):
    out, i = [], 0
    for ch in text:
        if ch.isalpha():
            out.append(chr((ord(ch) - 65 + sign * (ord(key[i % len(key)]) - 65)) % 26 + 65))
            i += 1
        else:
            out.append(ch)
    return ''.join(out)


pt = vig(CT, KEY)
groups = pt.split()
print('Vigenere (key %s, %d letters):' % (KEY, len(KEY)))
print(pt)

# the short key YefimShifrin tried first: how much of it is right?
short = vig(CT, 'ROSALINDFRANKLIN')
same = sum(a == b for a, b in zip(short.replace(' ', ''), pt.replace(' ', '')))
print('\nROSALINDFRANKLIN agrees with the full key on the first 8 letters only (%d/%d letters overall)' % (same, len(pt.replace(' ', ''))))

# anagram solving: dictionary + the inflected forms /usr/share/dict lacks
dict_words = set()
for fn in ('/usr/share/dict/words', '/usr/share/dict/web2a'):
    if os.path.exists(fn):
        dict_words |= {w.strip().upper() for w in open(fn) if w.strip().isalpha()}
EXTRA = ['JACKPOTS', 'BOUNDARIES', 'BREATHTAKING', 'BENEFACTORS', 'BURGEONING', 'JUSTICES',
         'BLOSSOMING', 'BANDWIDTH', 'JOURNEYS', 'JEWELERS', 'BIODIVERSITY', 'JOURNEYED']
idx = collections.defaultdict(set)
for w in dict_words | set(EXTRA):
    idx[''.join(sorted(w))].add(w)
words = []
print('\n#  cipher group      Vigenere output   word            (dictionary hits)')
for i, (c, g) in enumerate(zip(CT.split(), groups)):
    hits = sorted(idx[''.join(sorted(g))])
    w = [h for h in hits if h[0] in 'BEFJ' and h not in ('BROTHELRY',)]
    w = w[0] if len(w) == 1 else (w[0] if w else '?')
    if g == 'NTANRTIEE':
        w = 'ENTERTAIN'      # other hits are the proper adjectives Tarentine / Terentian
    words.append(w)
    print('%2d %-16s %-16s %-14s %s' % (i + 1, c, g, w, ','.join(hits)))
assert '?' not in words
initials = ''.join(w[0] for w in words)
print('\ninitials (%d): %s' % (len(initials), initials))
print('letters used:', sorted(set(initials)), collections.Counter(initials))

BASES = 'TCAG'
AA = 'FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG'
CODE = {a + b + c: AA[16 * i + 4 * j + k] for i, a in enumerate(BASES) for j, b in enumerate(BASES) for k, c in enumerate(BASES)}

print('\nall 24 letter->base assignments (start/stop shown):')
for p in itertools.permutations('ACGT'):
    m = dict(zip('BEFJ', p))
    dna = ''.join(m[ch] for ch in initials)
    prot = ''.join(CODE[dna[i:i + 3]] for i in range(0, len(dna), 3))
    tag = 'starts ATG' if dna.startswith('ATG') else ''
    print('  B=%s E=%s F=%s J=%s  %s  %s' % (p[0], p[1], p[2], p[3], prot, tag))

M = {'E': 'A', 'B': 'T', 'J': 'G', 'F': 'C'}
dna = ''.join(M[ch] for ch in initials)
codons = [dna[i:i + 3] for i in range(0, 60, 3)]
prot = ''.join(CODE[c] for c in codons)
print('\nDNA     :', ' '.join(codons))
print('protein :', prot)
assert prot == 'MAGNIFICENTNAILEDIT*'
print('reading : MAGNIFICENT NAILED IT (+ stop codon TAG)')

json.dump({'ciphertext_groups': CT.split(), 'key': KEY, 'vigenere_groups': groups, 'words': words,
           'initials': initials, 'letter_to_base': M, 'dna': dna, 'codons': codons,
           'protein': prot, 'plaintext': 'MAGNIFICENT NAILED IT'},
          open(os.path.join(ROOT, 'results', 'solution.json'), 'w'), indent=1)
open(os.path.join(ROOT, 'results', 'vigenere_output.txt'), 'w').write(pt + '\n')
open(os.path.join(ROOT, 'results', 'solution.txt'), 'w').write(
    'Words   : ' + ' '.join(words) + '\nInitials: ' + initials + '\nDNA     : ' + ' '.join(codons) +
    '\nProtein : ' + prot + '\nMessage : MAGNIFICENT NAILED IT\n')
