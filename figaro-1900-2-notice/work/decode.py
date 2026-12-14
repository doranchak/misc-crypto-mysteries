"""Decode the two Figaro 1900 number notices with the recovered key.
Words are separated by a space without comma; printed periods inside words are read as commas (misprints)."""
import re
KEY = {1:'c', 2:'n', 4:'i', 5:'m', 6:'u', 7:'a', 8:'o', 9:'e', 10:'r', 13:'s', 15:'d', 17:'t', 21:'h', 23:'l'}
NOTICES = {
  '1900-06-25/26 (Müller 19000625-2, cyphersolver 6151)':
     "2, 7, 15, 7 9. 2, 1, 8, 2, 17, 10, 9, 4 9, 13, 17. 8, 6 / 4, 5, 5, 9, 2, 13, 7, 5, 9, 2, 17, 9 17, 10, 4, 13, 17, 9.",
  '1900-07-15 (Müller 19000715, no heading)':
     "23,9,4,7 1,7,10,17,7 7,5,7,2,21,7 2,8 5,7,17,4,2.",
}
def words(s):
    s = s.replace(' / ', ' ')
    s = re.sub(r'(\d)\.\s*(?=\d)', r'\1, ', s)        # internal period = comma
    return [[int(x) for x in re.findall(r'\d+', w)] for w in re.split(r'(?<=\d)\s+(?=\d)', s.rstrip('.'))]
if __name__ == '__main__':
    for k, s in NOTICES.items():
        ws = words(s)
        print(k)
        print('  ', ' | '.join(' '.join(map(str, w)) for w in ws))
        print('  ', ' '.join(''.join(KEY.get(x, '?') for x in w) for w in ws))
