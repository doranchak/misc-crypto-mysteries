"""Shared definitions: ciphertext, key, Beaufort / Vigenere helpers (A=0..Z=25)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def load_ct():
    rows = [l.split() for l in open(os.path.join(HERE, 'transcription.txt')) if l.strip() and not l.startswith('#')]
    return ''.join(''.join(r) for r in rows).upper()
CT = load_ct()
KEY = 'NEGERAUSDARFUR'
def beaufort(text, key):            # involutory: C = K - P, P = K - C
    return ''.join(A[(A.index(key[i % len(key)]) - A.index(c)) % 26] for i, c in enumerate(text))
def vigenere_enc(text, key):        # C = P + K
    return ''.join(A[(A.index(c) + A.index(key[i % len(key)])) % 26] for i, c in enumerate(text))
def vigenere_dec(text, key):        # P = C - K
    return ''.join(A[(A.index(c) - A.index(key[i % len(key)])) % 26] for i, c in enumerate(text))
def varbeau_dec(text, key):         # variant Beaufort: P = C + K
    return ''.join(A[(A.index(c) + A.index(key[i % len(key)])) % 26] for i, c in enumerate(text))
if __name__ == '__main__':
    print(len(CT), CT)
