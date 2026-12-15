#!/usr/bin/env python3
"""Build planted controls of the same size/system as the r/ciphers 1ykypo5 cipher.

Each control = a public-domain English snippet (Project Gutenberg) with the same number of
letters as the real message (194), word breaks and , . kept, enciphered with a random
one-to-one key onto the same 23 keyboard symbols the OP used.

usage: python3 make_controls.py OUT.json GUTENBERG_TXT [GUTENBERG_TXT ...]
"""
import sys, re, json, random

N_LETTERS = 194
SYMS = list("@x2315689" + "0-+/\\_*{]}7)('")      # the OP's 23 cipher symbols
N_CONTROLS = 30

def clean(raw):
    raw = raw.split('*** START OF', 1)[-1].split('*** END OF', 1)[0]
    t = re.sub(r"[^A-Za-z,.\s]", ' ', raw)
    t = re.sub(r'\s+', ' ', t).upper()
    return t

def main():
    out, files = sys.argv[1], sys.argv[2:]
    rng = random.Random(1663)
    texts = [clean(open(f, encoding='utf-8', errors='replace').read()) for f in files]
    controls = []
    while len(controls) < N_CONTROLS:
        t = rng.choice(texts)
        i = rng.randrange(len(t) - 2000)
        i = t.find(' ', i) + 1
        j, cnt = i, 0
        while cnt < N_LETTERS:
            cnt += t[j].isalpha()
            j += 1
        while j < len(t) and t[j].isalpha():
            j += 1
        pt = t[i:j].strip()
        letters = sorted(set(c for c in pt if c.isalpha()))
        if len(letters) > len(SYMS):
            continue                      # needs more than 23 distinct letters: skip
        syms = SYMS[:]
        rng.shuffle(syms)
        key = dict(zip(letters, syms))
        ct = ''.join(key.get(c, c) for c in pt)
        controls.append({'plain': pt, 'cipher': ct, 'key': key})
    json.dump(controls, open(out, 'w'), indent=1)
    print('wrote', len(controls), 'controls')

if __name__ == '__main__':
    main()
