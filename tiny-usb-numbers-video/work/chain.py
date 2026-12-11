"""Decoding chain for the tiny-USB number video.
numbers -> A1Z26 letters (case lost) -> base64 with case restored by validity
-> 0/1/space text -> binary groups -> characters ...
Case restoration: every 4-letter base64 block is decoded under all 2^k case choices
and the choice whose 3 bytes are all in the allowed byte set is kept."""
import base64, itertools, re

A1Z26 = {n: chr(64 + n) for n in range(1, 27)}

def letters(nums):
    return ''.join(A1Z26[n] for n in nums)

def restore_case(up, allowed=b'01 '):
    """return (restored base64 string, list of block indices that were ambiguous/invalid)"""
    out = []; bad = []; amb = []
    for k in range(0, len(up) - len(up) % 4, 4):
        blk = up[k:k + 4]
        opts = []
        for combo in itertools.product(*[(c, c.lower()) if c.isalpha() else (c,) for c in blk]):
            s = ''.join(combo)
            try:
                b = base64.b64decode(s)
            except Exception:
                continue
            if all(x in allowed for x in b):
                opts.append(s)
        if not opts:
            out.append(blk); bad.append(k // 4)
        else:
            if len(opts) > 1: amb.append(k // 4)
            out.append(opts[0])
    return ''.join(out), bad, amb

def b64(s):
    s = s[:len(s) - len(s) % 4]
    return base64.b64decode(s).decode('latin1')

def bin_to_chars(t):
    return ''.join(chr(int(w, 2)) if set(w) <= set('01') and w else '?' for w in t.split(' ') if w != '')

def caesar(t, k):
    r = []
    for ch in t:
        if 'a' <= ch <= 'z': r.append(chr((ord(ch) - 97 + k) % 26 + 97))
        elif 'A' <= ch <= 'Z': r.append(chr((ord(ch) - 65 + k) % 26 + 65))
        else: r.append(ch)
    return ''.join(r)

def dec_to_chars(t):
    return ''.join(chr(int(w)) if w.isdigit() and int(w) < 0x110000 else '?' for w in t.split())

def hex_to_chars(t):
    h = re.sub(r'[^0-9a-fA-F]', '', t)
    return bytes.fromhex(h[:len(h) - len(h) % 2]).decode('latin1')

def scheme_A(nums):
    """pages 1-5: b64 -> binary(6-bit, digits) -> hex -> decimal -> Caesar -5"""
    rest, bad, amb = restore_case(letters(nums))
    L3 = b64(rest); L4 = bin_to_chars(L3); L5 = hex_to_chars(L4); L6 = dec_to_chars(L5)
    return dict(b64=rest, bad=bad, amb=amb, L3=L3, L4=L4, L5=L5, L6=L6, plain=caesar(L6, -5))

def best_b64(up, allowed=b'01 '):
    """try the 4 base64 phases; return (phase, restored, bad, amb) with fewest invalid blocks"""
    best = None
    for ph in range(4):
        rest, bad, amb = restore_case(up[ph:], allowed)
        if best is None or len(bad) < len(best[2]): best = (ph, rest, bad, amb)
    return best

def b64_lenient(s):
    """decode block by block; invalid blocks -> '?'"""
    out = []
    for k in range(0, len(s) - len(s) % 4, 4):
        try: out.append(base64.b64decode(s[k:k + 4]).decode('latin1'))
        except Exception: out.append('???')
    return ''.join(out)

def hex_best(t):
    """digits-only string of hex pairs: choose the phase giving most printable ascii"""
    h = re.sub(r'[^0-9a-fA-F]', '', t)
    best = None
    for ph in (0, 1):
        s = h[ph:]; s = s[:len(s) - len(s) % 2]
        txt = bytes.fromhex(s).decode('latin1')
        sc = sum(c.isdigit() or c == ' ' for c in txt)
        if best is None or sc > best[0]: best = (sc, ph, txt)
    return best[1], best[2]

def scheme_A_any(nums):
    ph, rest, bad, amb = best_b64(letters(nums))
    L3 = b64_lenient(rest)
    # binary groups: drop the partial first/last group (page cut)
    L4 = bin_to_chars(L3)
    hph, L5 = hex_best(L4)
    L6 = dec_to_chars(L5)
    return dict(ph=ph, bad=bad, L2=rest, L3=L3, L4=L4, L5=L5, L6=L6, plain=caesar(L6, -5))

def scheme_B_any(nums):
    """pages 6+: b64 -> binary (7-bit) -> base64 text -> decimal -> Caesar -5"""
    ph, rest, bad, amb = best_b64(letters(nums))
    L3 = b64_lenient(rest)
    L4 = bin_to_chars(L3)
    best = None
    for p2 in range(4):
        s = L4[p2:]
        L5 = b64_lenient(s)
        sc = sum(c.isdigit() or c == ' ' for c in L5)
        if best is None or sc > best[0]: best = (sc, p2, L5)
    L5 = best[2]
    L6 = dec_to_chars(L5)
    return dict(ph=ph, bad=bad, L3=L3, L4=L4, L5=L5, L6=L6, plain=caesar(L6, -5))

def decode_any(nums):
    a = scheme_A_any(nums)
    if sum(c.isalpha() for c in a['L4']) > len(a['L4']) * 0.3:
        b = scheme_B_any(nums); b['scheme'] = 'B'; return b
    a['scheme'] = 'A'; return a

def encode(plain, scheme='A'):
    """forward chain (matches the video exactly for scheme A)"""
    L6 = caesar(plain, 5)
    L5 = ' '.join(str(ord(c)) for c in L6) + ' '
    if scheme == 'B': L4 = base64.b64encode(L5.encode('latin1')).decode()
    else: L4 = ''.join('%x' % ord(c) for c in L5)
    L3 = ' '.join(bin(ord(c))[2:] for c in L4) + ' '
    L2 = base64.b64encode(L3.encode()).decode().rstrip('=')
    return [ord(c) - 64 for c in L2.upper()]

def base36(n):
    d = '0123456789abcdefghijklmnopqrstuvwxyz'; s = ''
    while n: s = d[n % 36] + s; n //= 36
    return s or '0'

def encode_weird(plain):
    """chain of OP's r/Weird video: base-36 codes -> binary -> decimal codes -> Base64 -> ROT13 -> A1Z26"""
    L1 = ' '.join(base36(ord(c)) for c in plain) + ' '
    L2 = ' '.join(bin(ord(c))[2:] for c in L1) + ' '
    L3 = ''.join('%d ' % ord(c) for c in L2)
    L4 = base64.b64encode(L3.encode()).decode().rstrip('=')
    L5 = caesar(L4, 13)
    return [ord(c) - 64 for c in L5.upper()]
