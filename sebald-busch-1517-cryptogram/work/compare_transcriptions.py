"""Align Kischko's transcription (blog post) and Gerry's refined one (comment #869) with
the glyph-by-glyph reading in glyphs.py and show which plaintext letters each label covers.
python3.11 -I work/compare_transcriptions.py > results/transcription_comparison.txt"""
import os, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glyphs
mine = [g[1] for w in glyphs.words() for g in w]
plain_key = {k: v[1] for k, v in glyphs.KEY.items()}
kis = ('GAAD AECHD JFCC EFA GAKKHA EFD ABAIEAI NHBKIHK ABG LFD IF GAA '
       'LHAEADAOHDJBHCEA BA MBJ CBAC CHPBCCABAC MBJ')
ger = ('GAOL PECHD JFCQ EFK GAKKHO EFD OBAI EKI QSBKIHK ASG LBD IF GAK JHKEADKOHDJ '
       'BSCEP BK CBJ QBKC QHRBQCABKQ CBJ')
intended = ('HILF MUTER GOTS UON HIMMEL UOR LAID UND SCANDEN ICH FAR DO HIN GEN NIRNBERG '
            'ACTUM AN TAG SANT SEBASTIANS TAG')
K = kis.replace(' ', ''); Gt = ger.replace(' ', ''); P = intended.replace(' ', '')
print('lengths: Kischko', len(K), ' Gerry', len(Gt), ' this report', len(mine), ' intended plaintext', len(P))
asis = ''.join(plain_key[x] for x in mine)
print()
print('Decryption of this report\'s transcription with the key:')
w = [len(x) for x in intended.split()]
i = 0; outw = []
for n in w:
    outw.append(asis[i:i + n]); i += n
print('  ' + ' '.join(outw))
print('Intended (corrected) plaintext:')
print('  ' + intended)
diff = [(j, asis[j], P[j], mine[j]) for j in range(len(P)) if asis[j] != P[j]]
print('Positions where the written symbol does not give the intended letter:')
for j, a, p, lab in diff:
    print(f'  symbol #{j+1}: label {lab} -> {a}, expected {p}')
print()
for name, T in (('Kischko', K), ('Gerry', Gt)):
    m = defaultdict(set)
    for a, b in zip(T, P):
        m[a].add(b)
    print(f'{name}: label -> plaintext letters it would have to stand for')
    for a in sorted(m):
        flag = '   <-- ambiguous' if len(m[a]) > 1 else ''
        print(f'  {a}: {"/".join(sorted(m[a]))}{flag}')
    dif = sum(1 for a, b in zip(T, mine) if a != b)
    print(f'  ({dif} of 88 labels differ from this report\'s labels)')
    print()
