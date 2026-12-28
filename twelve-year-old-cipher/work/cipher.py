"""The 12-year-old's cipher, as reverse-engineered (u/PuzzleheadedLocal931, r/codes 1gbani7).

ENCRYPTION (key = Caesar shift k, grid R x C, padding words)
 1. Keep letters only.  Collapse every run of a repeated letter to one letter (MOON -> MON,
    HATEFUL LIFE -> HATEFULIFE).  Then write every H, I, U and Y twice (THE -> THHE).
 2. Pad the end with country names (NAURU, ELSALVADORVANUATU) until the stream fills R x C.
 3. Caesar-shift every letter forward by k.
 4. Fill the R x C grid column by column, starting with the RIGHTMOST column, each column
    written from the BOTTOM up.
 5. Read the rows boustrophedon: row 1 left->right, row 2 right->left, row 3 left->right, ...
 6. 'Zip': pair row 1 with the last row, row 2 with the second-to-last, ...; in each pair swap the
    letters in positions 1, 3, 5, ... (counted from 1).  (Middle row of an odd grid is untouched.)
 7. The R row strings, top to bottom, are the ciphertext.
DECRYPTION undoes 7 -> 1 (the zip is its own inverse).
"""
import re
DOUBLED = set('hiuy')

def prep(text):
    s = re.sub('[^a-z]', '', text.lower())
    out = []
    for ch in s:
        if out and out[-1] == ch:
            continue
        out.append(ch)
    return ''.join(ch * 2 if ch in DOUBLED else ch for ch in out)

def caesar(s, k):
    return ''.join(chr((ord(c) - 97 + k) % 26 + 97) for c in s)

def zip_rows(rows):
    rows = [list(r) for r in rows]
    R = len(rows)
    for g in range(R // 2):
        a, b = rows[g], rows[R - 1 - g]
        for j in range(0, len(a), 2):          # positions 1, 3, 5, ... (1-based)
            a[j], b[j] = b[j], a[j]
    return [''.join(r) for r in rows]

def encrypt_stream(stream, k, R, C):
    """stream = prepared + padded plaintext (length R*C). Returns list of R cipher rows."""
    assert len(stream) == R * C, (len(stream), R * C)
    s = caesar(stream, k)
    grid = [[None] * C for _ in range(R)]
    i = 0
    for c in range(C - 1, -1, -1):              # rightmost column first
        for r in range(R - 1, -1, -1):          # bottom up
            grid[r][c] = s[i]; i += 1
    rows = [''.join(grid[r]) if r % 2 == 0 else ''.join(grid[r][::-1]) for r in range(R)]
    return zip_rows(rows)

def decrypt_rows(rows, k):
    R, C = len(rows), len(rows[0])
    rows = zip_rows(rows)
    grid = [r if i % 2 == 0 else r[::-1] for i, r in enumerate(rows)]
    out = [grid[r][c] for c in range(C - 1, -1, -1) for r in range(R - 1, -1, -1)]
    return caesar(''.join(out), -k)

def undouble(s):
    out = []; i = 0
    while i < len(s):
        out.append(s[i])
        i += 2 if (s[i] in DOUBLED and i + 1 < len(s) and s[i + 1] == s[i]) else 1
    return ''.join(out)

def pad_to(stream, R, C, words=('nauru', 'elsalvador', 'vanuatu')):
    """pad with country names (cycled) and cut to length"""
    need = R * C - len(stream); pad = ''
    while len(pad) < need:
        for w in words: pad += w
    return stream + pad[:need]
