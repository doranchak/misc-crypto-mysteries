"""Decode the transcription with the recovered 22-symbol monoalphabetic key; dots shown as word breaks."""
import sys, json
sys.path.insert(0, sys.argv[2])
from parse_tx import load
KEY = {'α': 'A', 'Ψ': 'B', 'Σ': 'C', 'ϙ': 'D', 'ꓘ': 'E', 'Λ': 'F', '⦵': 'G', 'λ': 'H', '⊥': 'I', 'ϖ': 'J',
       'θ': 'L', '⎅': 'M', 'μ': 'N', '⌖': 'O', 'Ω': 'P', 'ψ': 'R', '#': 'S', 'Δ': 'T', 'A': 'U', 'β': 'V',
       'φ': 'W', 'Γ': 'Y'}
rows = load(sys.argv[1])
stream = [x for r in rows for x in r]
letters = ''.join(KEY[x['g']] for x in stream)
withdots = ''.join(KEY[x['g']] + ('·' if x['dot'] else '') for x in stream)
print('glyphs', len(stream), 'distinct', len(set(x['g'] for x in stream)), 'dots', sum(x['dot'] for x in stream))
for r in rows:
    print('R%-2d ' % r[0]['row'] + ' '.join(('[' + KEY[x['g']] + ']' if x['ins'] else KEY[x['g']]) + ('·' if x['dot'] else ' ') for x in r))
print(withdots)
json.dump({'key': KEY, 'letters': letters, 'withdots': withdots}, open(sys.argv[3], 'w'), ensure_ascii=False, indent=1)
# index of coincidence
from collections import Counter
c = Counter(letters); N = len(letters)
print('IC', round(sum(v * (v - 1) for v in c.values()) / (N * (N - 1)), 4))
