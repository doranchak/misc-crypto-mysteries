"""Shared helpers for the r/SocialMixer word code (12-bit big-endian chunks -> 3/4-letter words)."""
import json, re

HDR_RE = re.compile(r'(test\d+):(test\d+):(\d+):')

def parse_post(text):
    """Return list of messages: dict(sender, recipient, ts, fields=[[words...], ...]).
    Messages start with 'testN:testM:unixtime:' and may be separated by newlines or plain spaces."""
    out = []
    ms = list(HDR_RE.finditer(text))
    for k, m in enumerate(ms):
        end = ms[k + 1].start() if k + 1 < len(ms) else len(text)
        body = text[m.end():end].strip()
        fields = [f.split() for f in body.split('|')]
        out.append(dict(sender=m.group(1), recipient=m.group(2), ts=int(m.group(3)), fields=fields))
    return out

def load_messages(path):
    posts = json.load(open(path))
    msgs = []
    for pid, p in sorted(posts.items(), key=lambda kv: kv[1]['created_utc']):
        for i, mm in enumerate(parse_post(p.get('selftext') or '')):
            mm['post'] = pid; mm['idx'] = i; mm['created_utc'] = p['created_utc']
            msgs.append(mm)
    return msgs

def bits_of(b):
    return ''.join(f'{x:08b}' for x in b)

def decode_field(words, val, unknown='?'):
    """Decode a field to a nibble string (hex) with '?' for unknown words."""
    return ''.join(f'{val[w]:03x}' if w in val else unknown * 3 for w in words)

def nibbles_to_text(nib):
    """Pair nibbles into bytes; render printable ASCII, '.' for others, '?' if unknown."""
    out = []
    for i in range(0, len(nib) - 1, 2):
        pr = nib[i:i+2]
        if '?' in pr: out.append('·'); continue
        b = int(pr, 16)
        out.append(chr(b) if 32 <= b < 127 else ('↵' if b == 10 else '.'))
    return ''.join(out)
