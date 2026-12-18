"""Usage: python3 -I analyze_codes.py <wordlist count_1w-style> <out.json>
Character inventory of the five 'secret' codes plus a battery of standard decodings.
Prints only scores, never candidate texts (none read as language)."""
import json, sys, string, base64, math, itertools, random
CODES = ['jtp7bnHy', 'up6hYjkT', 'DCaq4sUE', '9XyAWFB2', 'tYXeDAeD']
ARG_CODES = ['72O9N0YW', '85GR4DQ7', 'JJ69IMD2', 'B928AA6D']  # genuine Accounting+ ARG codes (tweeted 2018-01-16)
words = set()
for line in open(sys.argv[1]):
    w = line.split()[0].lower() if line.strip() else ''
    if len(w) >= 4 and w.isalpha(): words.add(w)
res = {}
allc = ''.join(CODES)
B62 = string.digits + string.ascii_uppercase + string.ascii_lowercase
LOOKALIKE = set('01ILOilo')
res['length'] = len(allc)
res['distinct'] = len(set(allc))
res['classes'] = dict(lower=sum(c.islower() for c in allc), upper=sum(c.isupper() for c in allc), digit=sum(c.isdigit() for c in allc))
res['lookalikes_present'] = sorted(set(allc) & LOOKALIKE)
res['unused_base62'] = ''.join(c for c in B62 if c not in allc)
res['p_no_lookalike_if_uniform_base62'] = (54 / 62) ** len(allc)
res['p_no_0OIl_if_uniform_base62'] = (58 / 62) ** len(allc)
res['arg_codes_lookalikes'] = sorted(set(''.join(ARG_CODES)) & LOOKALIKE)
# expected class counts for a 54-symbol look-alike-free alphabet (23 lower, 23 upper, 8 digits)
res['expected_classes_54'] = dict(lower=round(40 * 23 / 54, 1), upper=round(40 * 23 / 54, 1), digit=round(40 * 8 / 54, 1))

def printable(b):
    return sum(32 <= x < 127 for x in b) / max(1, len(b))
def wordhits(t):
    t = ''.join(ch.lower() for ch in t if ch.isalpha())
    return max([len(t[i:j]) for i in range(len(t)) for j in range(i + 4, min(len(t), i + 12) + 1) if t[i:j] in words] or [0])
def null_wordhits(n=2000):
    rnd = random.Random(1); a = [c for c in B62 if c not in LOOKALIKE]
    return [wordhits(''.join(rnd.choice(a) for _ in range(40))) for _ in range(n)]

tests = []
def add(name, data, kind):
    if kind == 'bytes':
        tests.append(dict(test=name, printable_fraction=round(printable(data), 3), bytes=len(data)))
    else:
        tests.append(dict(test=name, longest_dictionary_word=wordhits(data)))
for label, s in [('concatenated', allc)] + [(c, c) for c in CODES]:
    try:
        add('base64 ' + label, base64.b64decode(s + '=' * (-len(s) % 4)), 'bytes')
    except Exception as e:
        tests.append(dict(test='base64 ' + label, error=str(e)))
B58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
def bdec(s, alpha):
    n = 0
    for ch in s: n = n * len(alpha) + alpha.index(ch)
    return n.to_bytes((n.bit_length() + 7) // 8 or 1, 'big')
add('base58 (bitcoin) concatenated', bdec(allc, B58), 'bytes')
add('base62 0-9A-Za-z concatenated', bdec(allc, B62), 'bytes')
add('base62 0-9a-zA-Z concatenated', bdec(allc, string.digits + string.ascii_lowercase + string.ascii_uppercase), 'bytes')
rot = lambda s, k: ''.join(chr((ord(c) - 65 + k) % 26 + 65) if c.isupper() else chr((ord(c) - 97 + k) % 26 + 97) if c.islower() else c for c in s)
for k in range(1, 26): add(f'Caesar shift {k}', rot(allc, k), 'text')
add('Atbash', ''.join(chr(155 - ord(c)) if c.isupper() else chr(219 - ord(c)) if c.islower() else c for c in allc), 'text')
add('reversed', allc[::-1], 'text')
add('ROT47', ''.join(chr(33 + (ord(c) - 33 + 47) % 94) for c in allc), 'text')
add('lowercase letters only', ''.join(c for c in allc if c.islower()), 'text')
add('uppercase letters only', ''.join(c for c in allc if c.isupper()), 'text')
add('columns (1st chars, 2nd chars, ...)', ''.join(''.join(c[i] for c in CODES) for i in range(8)), 'text')
null = null_wordhits()
res['null_longest_word_mean'] = round(sum(null) / len(null), 2)
res['null_longest_word_p95'] = sorted(null)[int(.95 * len(null))]
res['tests'] = tests
json.dump(res, open(sys.argv[2], 'w'), indent=1)
for k, v in res.items():
    if k != 'tests': print(f'{k}: {v}')
for t in tests: print(t)
