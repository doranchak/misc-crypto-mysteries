"""Decrypt the 1875 Preisaufgabe with Beaufort key NEGERAUSDARFUR, locate the encipherment slips, write results/solution.json."""
import os, sys, json
from math import comb
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from cipher import CT, KEY, A, beaufort
PT = beaufort(CT, KEY)
INTENDED = 'UNMOEGLICHWAEREESEINEMNEGERAUSDARFURDIESEGEHEIMSCHRIFTBEGREIFLICHZUMACHEN'
assert len(INTENDED) == len(CT) == 73
ideal_ct = beaufort(INTENDED, KEY)
slips = [dict(index=i, key=KEY[i % 14], printed=CT[i], decrypts_to=PT[i], intended_plain=INTENDED[i], correct_cipher=ideal_ct[i])
         for i in range(73) if PT[i] != INTENDED[i]]
key_a = [i for i in range(73) if KEY[i % 14] == 'A']
print('plaintext as printed :', PT)
print('intended plaintext   :', INTENDED)
print('correct ciphertext   :', ideal_ct)
print('printed ciphertext   :', CT)
print('slips:', slips)
print('key-A positions:', key_a, ' wrong:', [s['index'] for s in slips])
p_rand = comb(len(key_a), 3) / comb(73, 3)
print(f'P(3 random slips all on key-A positions) = {p_rand:.5f}; x (1/25)^3 for all three printing the key letter = {p_rand/25**3:.2e}')
words = 'UNMOEGLICH WAERE ES EINEM NEGER AUS DARFUR DIESE GEHEIMSCHRIFT BEGREIFLICH ZU MACHEN'.split()
assert ''.join(words) == INTENDED
# key appears verbatim inside the plaintext
print('key inside plaintext at index', INTENDED.find(KEY))
json.dump(dict(ciphertext=CT, key=KEY, plaintext_as_printed=PT, intended_plaintext=INTENDED, intended_words=words,
               corrected_ciphertext=ideal_ct, slips=slips, key_a_positions=key_a, p_random_on_key_a=p_rand,
               key_in_plaintext_at=INTENDED.find(KEY)),
          open(os.path.join(HERE, '..', 'results', 'solution.json'), 'w'), indent=1)
