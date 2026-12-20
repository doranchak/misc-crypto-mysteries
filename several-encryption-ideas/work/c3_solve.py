# Cipher 3: the plaintext was written as a Base64 *string* (words joined by '+', punctuation dropped,
# '/' fillers inserted wherever a decoded byte would fall in 0x00-0x1F or 0x7F) and then Base64-DECODED;
# the resulting bytes were posted as Latin-1 text. Solving = one "To Base64" click.
# Checks: (1) Base64-encoding the post bytes gives the slashed string; (2) dropping '/' and turning '+' into
# spaces gives u/YefimShifrin's text except "time out" -> "timeout"; (3) re-encoding with the greedy
# slash rule reproduces the posted ciphertext byte for byte. Prints counts/booleans only.
import os, re, json, base64, difflib
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
V = {c: i for i, c in enumerate(B64)}

def bad(b): return b < 0x20 or b == 0x7F

def first_bad(s):
    """(group start, byte index 0-2) of the first decoded byte that is a control character, or None.
    A trailing partial group of 2 or 3 chars is checked for the bytes it actually yields."""
    for g in range(0, len(s), 4):
        grp = s[g:g + 4]
        if len(grp) == 1: break
        v = [V[ch] for ch in grp] + [0] * (4 - len(grp))
        bs = [(v[0] << 2 | v[1] >> 4) & 255, (v[1] << 4 | v[2] >> 2) & 255, (v[2] << 6 | v[3]) & 255][:len(grp) - 1]
        for k, b in enumerate(bs):
            if bad(b): return g, k
    return None

def slashify(s):
    s = list(s)
    while True:
        r = first_bad(''.join(s))
        if r is None: return ''.join(s)
        g, k = r
        s.insert(g + k, '/')        # put a '/' right before the first character that feeds the bad byte

def to_b64_string(text):
    words = re.findall(r"[A-Za-z]+", text.replace("'", '').replace('’', ''))
    s = '+'.join(words) + '+'        # the final full stop also became '+'
    s = slashify(s)
    while len(s) % 4 in (1, 2):      # complete the last group with '/' filler (OP's last char is one of 8 9 + /)
        s = slashify(s + '/')
    return s

def encrypt(text):
    s = to_b64_string(text)
    return base64.b64decode(s + '=' * (-len(s) % 4)).decode('latin-1')

def decrypt(ct):
    s = base64.b64encode(ct.encode('latin-1')).decode()
    # drop the '/' fillers, '+' = word gap; the last group's filler char (one of 8 9 + /) is not a letter
    return s, ' '.join(re.findall(r'[A-Za-z]+', s.replace('/', '').replace('+', ' ')))

if __name__ == '__main__':
    ct = open(os.path.join(base, 'results/c3_ciphertext.txt'), encoding='utf-8').read()
    s, pt = decrypt(ct)
    res = {'cipher_bytes': len(ct), 'base64_chars': len(s), 'slashes': s.count('/'), 'plus_signs': s.count('+'),
           'tail': s[-3:], 'decoded_words': len(pt.split()),
           'bytes_0x80_0x9F_present': sum(0x80 <= ord(c) < 0xA0 for c in ct),
           'bytes_below_0x20_or_0x7F': sum(ord(c) < 0x20 or ord(c) == 0x7F for c in ct)}
    os.makedirs(os.path.join(base, 'private'), exist_ok=True)
    open(os.path.join(base, 'private/c3_decoded.txt'), 'w').write(pt + '\n')
    open(os.path.join(base, 'private/c3_base64_string.txt'), 'w').write(s + '\n')
    y = open(os.path.join(base, 'private/plaintext_yefim.txt')).read()
    yn = ' '.join(re.findall(r'[A-Za-z]+', y.replace('’', '').replace("'", '')))
    sm = difflib.SequenceMatcher(None, pt, yn, autojunk=False)
    res['differences_vs_yefimshifrin'] = [(op, pt[a1 - 4:a2 + 4], yn[b1 - 4:b2 + 4]) for op, a1, a2, b1, b2 in sm.get_opcodes() if op != 'equal']
    res['reencrypt_decoded_text_equals_ciphertext'] = encrypt(pt) == ct
    mine = to_b64_string(pt)
    # identical up to the very last character (OP's filler there is one of 8/9/+//, all decode to the same bytes)
    res['greedy_slash_string_identical_except_last_filler'] = mine[:-1] == s.rstrip('=')[:-1]
    res['my_last_filler'] = mine[-1]
    json.dump(res, open(os.path.join(base, 'results/c3_check.json'), 'w'), indent=1)
    print(json.dumps(res, indent=1))
