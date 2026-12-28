"""Write the real Vigenere-layer ciphertext (placeholder indices 0-25) + word lengths in solver format."""
import json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(R + '/results/layers.json'))
open(R + '/results/ct_real.txt', 'w').write(' '.join(str(ord(c) - 97) for c in d['vigenere_ct']) + '\n' + ' '.join(map(str, d['word_lengths'])) + '\n')
