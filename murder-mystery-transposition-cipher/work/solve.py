"""Reproduce the solution of r/codebreaking ec1jel ("How do u crack this code?").

Ciphertext (438 chars incl. punctuation, typed in 5-letter groups) is a plain
columnar transposition: plaintext written in rows of 6, read off column by
column in natural order 1-2-3-4-5-6 (438 = 6 x 73, so every column has 73).

Run: /opt/homebrew/bin/python3.11 solve.py
"""
import itertools, math, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
ct = re.sub(r'\s', '', open(os.path.join(HERE, 'ciphertext.txt')).read())

WORDS = ("the and was she he his her that with for you this they have had not but "
         "were there when who will which would about would be is a to of in").split()
def score(t):
    t = t.lower()
    return sum(t.count(w) * len(w) for w in WORDS)

def col_decrypt(c, key):
    """key = column read order (list of 0-based column indices, in the order the
    columns appear in the ciphertext). Handles an incomplete last row."""
    w = len(key); n = len(c); rows = math.ceil(n / w); full = n % w or w
    lens = [rows if j < full else rows - 1 for j in range(w)]
    cols = {}; p = 0
    for j in key:
        cols[j] = c[p:p + lens[j]]; p += lens[j]
    return ''.join(cols[j][i] for i in range(rows) for j in range(w) if i < lens[j])

def col_encrypt(p, key):
    w = len(key)
    return ''.join(p[j::w] for j in key)

if __name__ == '__main__':
    out = []
    # 1) identity-key columnar for every width 2..100
    sc = sorted(((score(col_decrypt(ct, list(range(w)))), w) for w in range(2, 101)), reverse=True)
    out.append('identity-key widths, top 5 (score, width): %s' % sc[:5])
    # 2) all 720 column orders for width 6
    sc6 = sorted(((score(col_decrypt(ct, list(k))), k) for k in itertools.permutations(range(6))), reverse=True)
    out.append('width 6, top 3 column orders: %s' % [(s, ''.join(str(i + 1) for i in k)) for s, k in sc6[:3]])
    pt = col_decrypt(ct, list(range(6)))
    assert col_encrypt(pt, list(range(6))) == ct
    open(os.path.join(HERE, '..', 'results', 'plaintext_raw.txt'), 'w').write(pt + '\n')
    caps = [(i, ch) for i, ch in enumerate(pt) if ch.isupper()]
    out.append('capitals in plaintext: %s' % ' '.join(f'{ch}@{i}' for i, ch in caps))
    # capitals that are NOT at a sentence start / the pronoun I / proper name Duncan
    odd = [ch for i, ch in caps if i > 0 and pt[i - 1] != '.' and not (ch in 'ID' and not pt[i + 1].isalpha() or pt[i:i + 6] == 'Duncan')
           and not (ch == 'A' and pt[i - 1] == '.')]
    out.append('mid-word capitals: %s' % ''.join(odd))
    open(os.path.join(HERE, '..', 'results', 'solve_log.txt'), 'w').write('\n'.join(out) + '\n')
    print('\n'.join(out))
