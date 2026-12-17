"""Vigenere helpers: key advances only on the 26 Latin letters; Polish
diacritics (ą ć ę ł ń ó ś ź ż), digits, punctuation and the redaction
blocks pass through unchanged and do not use a key letter."""
import sys

def crypt(text, key, decrypt=True):
    k = [ord(c) - 65 for c in key.upper() if 'A' <= c <= 'Z']
    out, i = [], 0
    for ch in text:
        lo = ch.lower()
        if 'a' <= lo <= 'z':
            s = k[i % len(k)]
            x = ord(lo) - 97
            y = (x - s) % 26 if decrypt else (x + s) % 26
            c = chr(y + 97)
            out.append(c.upper() if ch.isupper() else c)
            i += 1
        else:
            out.append(ch)
    return ''.join(out), i

def body(path):
    """Ciphertext without the '#P1' page markers."""
    return '\n'.join(l for l in open(path, encoding='utf-8').read().split('\n') if not l.startswith('#'))

if __name__ == '__main__':
    path, key = sys.argv[1], sys.argv[2]
    src = open(path, encoding='utf-8').read()
    # keep page markers, decrypt the rest continuously
    out, i = [], 0
    k = key
    pt_all, n = crypt(body(path), key, True)
    pt_lines = iter(pt_all.split('\n'))
    for l in src.split('\n'):
        out.append(l if l.startswith('#') else next(pt_lines))
    print('\n'.join(out))
    sys.stderr.write(f'letters enciphered: {n}\n')
