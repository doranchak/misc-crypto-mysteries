"""Decode and round-trip-verify the solved u/Beileag posts (Genesis, Salvation, Labour, Unveiled).
Run from this folder:  python3 decode_solved.py   (reads ../src/reddit/arcticshift_posts_author_Beileag.json)"""
import json, re, os
HERE = os.path.dirname(os.path.abspath(__file__))
P = {p['id']: p for p in json.load(open(os.path.join(HERE, '../src/reddit/arcticshift_posts_author_Beileag.json')))['data']}

def caesar(s, k):
    out = []
    for c in s:
        if c.isalpha():
            b = 65 if c.isupper() else 97
            out.append(chr((ord(c) - b + k) % 26 + b))
        else:
            out.append(c)
    return ''.join(out)

def autokey(text, primer, decrypt=True):
    """Vigenere autokey: key stream = primer + plaintext letters (letters only; case and punctuation kept)."""
    key = [ord(c) - 65 for c in primer.upper()]
    out = []; ki = 0
    for c in text:
        if not c.isalpha():
            out.append(c); continue
        b = 65 if c.isupper() else 97
        x = ord(c) - b
        k = key[ki]; ki += 1
        if decrypt:
            p = (x - k) % 26; key.append(p)
        else:
            p = (x + k) % 26; key.append(x)
        out.append(chr(p + b))
    return ''.join(out)

def main():
    lines = []
    def rt(*a):
        lines.append(' '.join(str(x) for x in a)); print(lines[-1])
    def show(title, s):
        lines.append('%s\n  %s' % (title, s)); print(lines[-1])

    g = P['eaf17p']['selftext']
    genesis = ''.join(chr(int(h, 16)) for h in re.findall(r'&#x([0-9a-fA-F]+);', g))
    show('Genesis (HTML hex entities):', genesis)
    re_enc = ' '.join('\\&#x%x;' % ord(c) for c in genesis)
    rt('  round trip identical to post:', re_enc == g)

    sal = caesar(P['eaf1t4']['selftext'], 14)
    show('Salvation (Caesar, decrypt with ROT14 = shift back 12):', sal)
    rt('  round trip:', caesar(sal, 12) == P['eaf1t4']['selftext'])

    lab = caesar(P['eaf5az']['selftext'], 4)
    show('Labour (Caesar, decrypt with ROT4 = shift back 22):', lab)
    rt('  round trip:', caesar(lab, 22) == P['eaf5az']['selftext'])

    ct = P['eau3cw']['selftext']
    unv = autokey(ct, 'SIXTYFOUR', decrypt=True)
    show('Unveiled (Vigenere autokey, primer SIXTYFOUR):', unv)
    rt('  round trip:', autokey(unv, 'SIXTYFOUR', decrypt=False) == ct)

    with open(os.path.join(HERE, '../results/solved_plaintexts.txt'), 'w') as f:
        f.write('\n'.join(lines) + '\n')

if __name__ == '__main__':
    main()
