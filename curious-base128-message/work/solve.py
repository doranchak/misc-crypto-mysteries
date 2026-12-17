"""Decode the r/Decoders 1ym65ol string ("help me decode this, most likely an english word").

Scheme (a base-128 encoding):
  * every character carries 7 bits;
  * the 7-bit value v is written as chr(v) when v >= 32 (printable ASCII; 127 never occurs),
    and as chr(0x100 + v) when v < 32 (the 32 control codes are moved up into
    Latin Extended-A, U+0100..U+011F, so that they stay visible);
  * the 7-bit groups are concatenated most-significant-bit first and re-cut into
    8-bit bytes; the 2 bits left over at the end are zero padding.
Standard library only.  Usage:
    python3 -I solve.py ../src/reddit-post-arctic-shift.json ../results
"""
import json, re, sys, os

post = json.load(open(sys.argv[1]))['data'][0]
outdir = sys.argv[2]
raw = post['selftext']                       # Reddit markdown, as stored
posted = re.sub(r'\\(.)', r'\1', raw)        # what the page shows (escapes removed)

def char_to_val(c):
    o = ord(c)
    if 0x20 <= o <= 0x7F: return o
    if 0x100 <= o <= 0x11F: return o - 0x100
    raise ValueError(f'character {c!r} (U+{o:04X}) is outside the alphabet')

def val_to_char(v):
    return chr(v) if v >= 32 else chr(0x100 + v)

def decode(text):
    bits = ''.join(format(char_to_val(c), '07b') for c in text)
    n = len(bits) // 8
    data = bytes(int(bits[8*i:8*i+8], 2) for i in range(n))
    return data, bits[8*n:]

def encode(data):
    bits = ''.join(format(b, '08b') for b in data)
    bits += '0' * (-len(bits) % 7)
    return ''.join(val_to_char(int(bits[i:i+7], 2)) for i in range(0, len(bits), 7))

data, leftover = decode(posted)
pt = data.decode('ascii')
re_enc = encode(data)
print('raw selftext length      :', len(raw), '(with', raw.count('\\'), 'backslashes)')
print('posted (unescaped) length:', len(posted), 'chars =', 7*len(posted), 'bits')
print('decoded bytes            :', len(data), '+ leftover bits', repr(leftover))
print('plaintext                :', pt)
print('re-encode == posted      :', re_enc == posted)

# What if the markdown backslashes were part of the message?  (They are not.)
try:
    d2, l2 = decode(raw)
    good = 0
    for a, b in zip(d2, data):
        if a != b: break
        good += 1
    print('decoding the raw markdown instead: first', good, 'bytes agree, printable bytes',
          sum(32 <= x < 127 for x in d2), '/', len(d2))
except ValueError as e:
    print('raw markdown decode failed:', e)

# full key table: all 128 values
used = {}
for i, c in enumerate(posted):
    used.setdefault(char_to_val(c), []).append(i)
table = []
for v in range(128):
    c = val_to_char(v) if v != 127 else chr(0x17F)   # 127 never occurs; U+017F is a guess
    table.append({'value': v, 'bits': format(v, '07b'), 'char': c, 'codepoint': f'U+{ord(c):04X}',
                  'count': len(used.get(v, [])), 'positions': used.get(v, []),
                  'guess': v == 127})
res = {
    'post_id': '1ym65ol',
    'raw_selftext': raw,
    'posted_text': posted,
    'values_7bit': [char_to_val(c) for c in posted],
    'bytes_hex': data.hex(),
    'leftover_bits': leftover,
    'plaintext': pt,
    'answer_word': 'trebuchet',
    'reencode_matches': re_enc == posted,
    'key_table': table,
}
os.makedirs(outdir, exist_ok=True)
json.dump(res, open(os.path.join(outdir, 'results.json'), 'w'), ensure_ascii=False, indent=1)
open(os.path.join(outdir, 'plaintext.txt'), 'w').write(pt + '\n')
open(os.path.join(outdir, 'ciphertext.txt'), 'w', encoding='utf-8').write(posted + '\n')
print('wrote results.json, plaintext.txt, ciphertext.txt')
