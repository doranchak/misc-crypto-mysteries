"""Full decoder for u/TheLeocode's 'Transcending the Horizon' (r/codes 1eapq8p).
Layers (OP hints: Alt codes, 'A is the loneliest number', 'B can be as bad as A'):
 1. each symbol = CP437 glyph of Alt+1..Alt+26  -> number 1..26 -> letter A..Z
 2. Vigenere (standard tableau, key letter A = shift 0) with a chained key:
      line 1 key = VIGENERE (acrostic of line 0);
      every later section's key = the first LONGEST ciphertext word of the previous section ('THINK BIG')
 3. main text only: letters were first replaced by their rank in an elimination alphabet
      ('ONE OFF, TWO OFF'): from A count 1 -> B off, count 2 -> D off, count 3 -> G off ...
      rank 1..26 = B D G K P V E O Z Q H Y W X F N I C M J S U R L T A
    hint phrases (THINK BIG / KEEP GOING / BELIEVE / LIVE / Galileo quote) skip this layer.
 4. essay paragraphs: word groups shuffled by a Josephus count (see transpose.py)."""
import json, re, string, sys
CP437 = '☺☻♥♦♣♠•◘○◙♂♀♪♫☼►◄↕‼¶§▬↨↑↓→'
def elimination_alphabet():
    letters = list(string.ascii_uppercase); out = []; cur = 0; step = 1
    while len(letters) > 1:
        cur = (cur + step) % len(letters)
        out.append(letters.pop(cur)); step += 1; cur -= 1
    out.append(letters[0]); return ''.join(out)
ELIM = elimination_alphabet()            # rank 1..26 -> letter
assert ELIM == 'BDGKPVEOZQHYWXFNICMJSURLTA'
def sym2let(ch): return chr(64 + CP437.index(ch) + 1) if ch in CP437 else ch
def to_letters(text): return ''.join(sym2let(c) for c in text)
def vig_dec_word(word, key, j, sigma):
    out = ''
    for c in word:
        if c.isalpha() and c.isupper() and 'A' <= c <= 'Z':
            x = (ord(c) - ord(key[j % len(key)])) % 26; j += 1
            out += ELIM[x] if sigma else chr(65 + x)
        else: out += c
    return out, j
def longest_first(cipher_section):
    ws = [re.sub('[^A-Z]', '', w) for w in cipher_section.split()]
    m = max(len(w) for w in ws); return next(w for w in ws if len(w) == m)
def decode(raw):
    lines = raw.split('\n')
    L = [to_letters(l) for l in lines]
    # sections: header(0), line1(1), para2, para3, para4, closing (3 lines)
    idx = [i for i, l in enumerate(L) if l.strip()]
    header, s1, p2, p3, p4 = idx[:5]; closing = idx[5:]
    sections = [('line1', [s1], 'VIGENERE', 2),         # last 2 words = plain hint
                ('para2', [p2], None, 2), ('para3', [p3], None, 1), ('para4', [p4], None, 1),
                ('closing', closing, None, 'closing')]
    result = {'header': L[header]}; prev_cipher = None; keys = {}
    for name, lns, key, nhint in sections:
        if key is None: key = longest_first(prev_cipher)
        keys[name] = key
        j = 0; out_lines = []
        for li in lns:
            words = L[li].split(' ')
            dec = []
            for wi, w in enumerate(words):
                if nhint == 'closing': sigma = (li != closing[-1])
                else: sigma = wi < len([x for x in words if x]) - nhint
                d, j = vig_dec_word(w, key, j, sigma); dec.append(d)
            out_lines.append(' '.join(dec))
        result[name] = '\n'.join(out_lines)
        prev_cipher = '\n'.join(L[li] for li in lns)
    return result, keys
if __name__ == '__main__':
    raw = open(sys.argv[1]).read()
    res, keys = decode(raw)
    json.dump({'decryption': res, 'keys': keys}, open(sys.argv[2], 'w'), indent=1)
    for k, v in keys.items(): print(k, 'key', v)
