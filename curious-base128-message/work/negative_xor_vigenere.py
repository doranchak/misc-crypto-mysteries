"""First (negative) attempt, kept for the record: treat each posted character as a
7-bit value (U+0100+v -> v) and look for a repeating-key XOR / Vigenere (mod 128)
key of length 1..24, scoring each column by English letter frequencies.
A null control (the same 94 values, randomly redrawn from 0..127) is run through the
same scorer, so the scores can be compared.  Usage:
    python3 -I negative_xor_vigenere.py ../src/reddit-post-arctic-shift.json
"""
import json, re, sys, random
s = json.load(open(sys.argv[1]))['data'][0]['selftext']
r = re.sub(r'\\(.)', r'\1', s)                     # undo Reddit markdown escapes
b = [ord(c) - 0x100 if ord(c) >= 0x100 else ord(c) for c in r]
freq = dict(zip('etaoinshrdlcumwfgypbvkjxqz', [12.7, 9.1, 8.2, 7.5, 7.0, 6.7, 6.3, 6.1, 6.0, 4.3, 4.0, 2.8,
               2.8, 2.4, 2.4, 2.2, 2.0, 2.0, 1.9, 1.5, 1.0, 0.8, 0.15, 0.15, 0.1, 0.07]))
def sc(t):
    tot = 0
    for x in t:
        if x == 32: tot += 13
        elif chr(x).lower() in freq: tot += freq[chr(x).lower()]
        elif 33 <= x < 127: tot += 0
        else: tot -= 20
    return tot
OPS = {'xor': lambda x, k: x ^ k, 'sub': lambda x, k: (x - k) % 128}
def best(vals, op, L):
    f = OPS[op]; tot = 0
    for c in range(L):
        col = vals[c::L]
        tot += max(sc([f(x, k) for x in col]) for k in range(128))
    return tot / len(vals)
rng = random.Random(1)
nulls = [[rng.randrange(128) for _ in b] for _ in range(20)]
print('op  L  score(ciphertext)  null mean  null max   (score = mean per-char English weight)')
for op in OPS:
    for L in range(1, 25):
        real = best(b, op, L)
        ns = [best(n, op, L) for n in nulls]
        print(f'{op} {L:2d}  {real:7.2f}  {sum(ns)/len(ns):7.2f}  {max(ns):7.2f}')
