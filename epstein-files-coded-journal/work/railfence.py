"""Two-row zigzag ("rail fence") used in the coded journal pages.

Rule (established from EFTA02731362/64 against the DOJ typed translation):
  * each row-pair on the page is an independent block;
  * spaces are dropped; letters/digits alternate top, bottom, top, ... starting on TOP;
  * punctuation does not take a turn: it is written in the same row as the
    letter just before it.
"""
import difflib, re

def is_letter(c):
    return c.isalnum() or c == '#'

def encode(text):
    top, bot = [], []
    row = 0  # 0 = top
    last = 0
    for c in text:
        if c.isspace():
            continue
        if is_letter(c):
            (top if row == 0 else bot).append(c)
            last, row = row, 1 - row
        else:
            (top if last == 0 else bot).append(c)
    return ''.join(top), ''.join(bot)

def decode(top, bot):
    """Inverse of encode (spaces in the rows are ignored).  Punctuation at the very end of a
    row is moved to the end of the block (the writer often puts the final '!' or '.' at the end
    of whichever row is longer)."""
    top = top.replace(' ', ''); bot = bot.replace(' ', '')
    mt = re.search(r'[^0-9A-Za-z#]*$', top).group(0); mb = re.search(r'[^0-9A-Za-z#]*$', bot).group(0)
    top = top[:len(top) - len(mt)]; bot = bot[:len(bot) - len(mb)]
    return _decode(top, bot) + mt + mb

def _decode(top, bot):
    i = j = 0; out = []; row = 0
    while i < len(top) or j < len(bot):
        if row == 0:
            if i >= len(top):
                out.append(bot[j:]); break
            out.append(top[i]); i += 1
            while i < len(top) and not is_letter(top[i]):
                out.append(top[i]); i += 1
        else:
            if j >= len(bot):
                out.append(top[i:]); break
            out.append(bot[j]); j += 1
            while j < len(bot) and not is_letter(bot[j]):
                out.append(bot[j]); j += 1
        row = 1 - row
    return ''.join(out)

def norm(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())

def diff(a, b):
    """Letter-level differences between two strings (case/punct/space ignored)."""
    A, B = norm(a), norm(b)
    sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
    ops = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != 'equal':
            ops.append((tag, i1, A[max(0,i1-6):i1] + '[' + A[i1:i2] + '>' + B[j1:j2] + ']' + A[i2:i2+6]))
    return sm.ratio(), ops

if __name__ == '__main__':
    t, b = encode("Close your eyes close your eyes close your eyes. Dont speak she doesnt talk.")
    print(t); print(b); print(decode(t, b))
    t, b = encode("cries. I dont understand. Just say these things happen. But he doesnt")
    print(t); print(b); print(decode(t, b))
