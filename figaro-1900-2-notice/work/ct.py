# Transcription of Le Figaro 1900-06-25(26) notice "2," (Müller img 1900/19000625-2.jpg)
# separators as printed: ',' between numbers, ' ' (no comma), '.' period
L1 = "7, 15, 7 9. 2, 1, 8, 2, 17, 10, 9, 4 9, 13, 17. 8, 6"
L2 = "4, 5, 5, 9, 2, 13, 7, 5, 9, 2, 17, 9 17, 10, 4, 13, 17, 9."
import re
def tokens(s): return [int(x) for x in re.findall(r'\d+', s)]
CT = tokens(L1) + tokens(L2)
def words(s):
    # split on: space not preceded by comma, or period
    s = re.sub(r'\.', ' | ', s)
    parts = re.split(r'(?<!,) (?=\d)| \| ?', s)
    out = []
    for p in parts:
        t = tokens(p)
        if t: out.append(t)
    return out
W1, W2 = words(L1), words(L2)
if __name__ == '__main__':
    print(len(CT), CT)
    print(W1); print(W2)
    from collections import Counter
    print(sorted(Counter(CT).items(), key=lambda x: -x[1]))
