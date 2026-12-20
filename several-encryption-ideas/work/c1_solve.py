# Cipher 1 ("20 rounds of add-the-next-letter"): decrypt from the ciphertext alone, compare with u/YefimShifrin's
# plaintext, re-encrypt and check the round trip. Prints counts/booleans only (plaintext is copyrighted).
import re, os, json
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ct = open(os.path.join(base, 'results/c1_ciphertext.txt')).read()
ROUNDS = 20

def letters(s): return [ord(c) - 65 for c in s if 'A' <= c <= 'Z']
def put_letters(template, vals):
    it = iter(vals)
    return ''.join(chr(next(it) + 65) if 'A' <= c <= 'Z' else c for c in template)

def encrypt(pt, rounds=ROUNDS):
    x = letters(pt.upper())
    for _ in range(rounds):
        x = [(x[i] + (x[i + 1] if i + 1 < len(x) else 0)) % 26 for i in range(len(x))]   # last letter unchanged
    return put_letters(pt.upper(), x)

def decrypt(ct, rounds=ROUNDS):
    y = letters(ct)
    for _ in range(rounds):
        x = [0] * len(y)
        for i in range(len(y) - 1, -1, -1):          # start from the last letter (it never changes)
            x[i] = (y[i] - (x[i + 1] if i + 1 < len(y) else 0)) % 26
        y = x
    return put_letters(ct, y)

if __name__ == '__main__':
    pt = decrypt(ct)
    os.makedirs(os.path.join(base, 'private'), exist_ok=True)
    open(os.path.join(base, 'private/c1_decrypted.txt'), 'w').write(pt)
    yef = open(os.path.join(base, 'private/plaintext_yefim.txt')).read().upper()
    L = lambda s: re.sub(r'[^A-Z]', '', s)
    W = lambda s: [len(w) for w in re.findall(r"[A-Z]+", s.replace('’', '').replace("'", ''))]
    same_letters = L(pt) == L(yef)
    diffs = [i for i, (a, b) in enumerate(zip(L(pt), L(yef))) if a != b]
    rt = encrypt(pt) == ct
    # coefficient check: C_i = sum_j binom(20, j) P_{i+j} mod 26
    from math import comb
    coeffs = [comb(ROUNDS, j) % 26 for j in range(ROUNDS + 1)]
    p = letters(pt); c = letters(ct)
    closed = all(c[i] == sum(coeffs[j] * (p[i + j] if i + j < len(p) else 0) for j in range(ROUNDS + 1)) % 26 for i in range(len(p)))
    # how word splits compare
    wp = re.findall(r"[A-Z]+", pt); 
    res = dict(letters=len(p), matches_yefimshifrin_letters=same_letters, letter_mismatches=len(diffs),
               reencrypt_equals_ciphertext=rt, closed_form_binomial_holds=closed, coefficients_mod26=coeffs,
               last_letter_cipher=ct.rstrip()[-1], first_sentence=re.split(r'(?<=\.)\s', pt.replace('\n', ' '))[0])
    json.dump(res, open(os.path.join(base, 'results/c1_check.json'), 'w'), indent=1)
    print(json.dumps(res, indent=1))
