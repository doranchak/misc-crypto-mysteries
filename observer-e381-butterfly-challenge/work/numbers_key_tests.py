# Try combining the 13 numbers with the keys suggested by the post (BUTTERFLY / ATSSDQEKX / E381 / Observer_E381).
# Prints only outputs that are fully printable letters/digits/space, plus counts.
nums = [45, 33, 38, 31, 45, 45, 33, 45, 45, 38, 38, 33, 31]
keys = ['BUTTERFLY', 'butterfly', 'Butterfly', 'ATSSDQEKX', 'atssdqekx', 'E381', 'Observer_E381', 'OBSERVER',
        'BUTTERFLYEFFECT', 'CHAOS', 'LORENZ', 'SKIN', 'WING']
interps = {'dec': nums, 'hexval': [int(str(n), 16) for n in nums]}
ops = {
    'xor': lambda a, k: a ^ k,
    'add': lambda a, k: (a + k) % 256,
    'sub': lambda a, k: (a - k) % 256,
    'ksub': lambda a, k: (k - a) % 256,
}
def ok(s):
    return all(c.isalnum() or c in ' .,!?\'-' for c in s)
n_tried = n_print = 0
for iname, vals in interps.items():
    for key in keys:
        for oname, op in ops.items():
            out = ''.join(chr(op(v, ord(key[i % len(key)]))) for i, v in enumerate(vals))
            n_tried += 1
            if ok(out):
                n_print += 1
                print(iname, key, oname, repr(out))
# Vigenere over alphanumeric alphabets on the hex-decoded string
hx = ''.join(chr(n if n < 128 else 63) for n in [int(str(n), 16) for n in nums])
print('hex-decoded:', hx)
import string
for alpha in [string.digits + string.ascii_uppercase, string.ascii_uppercase + string.digits, '0123456789ABCDEF']:
    for key in ['BUTTERFLY', 'ATSSDQEKX', 'E381']:
        for sgn in (1, -1):
            try:
                out = ''.join(alpha[(alpha.index(c) + sgn * alpha.index(key[i % len(key)]) ) % len(alpha)] if key[i % len(key)] in alpha else '?' for i, c in enumerate(hx))
            except ValueError:
                continue
            n_tried += 1
            print('vig', alpha[:3] + '..', key, sgn, out)
print('tried', n_tried, 'printable', n_print)
