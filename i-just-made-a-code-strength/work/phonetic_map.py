import re
CONS = ['B', 'CH', 'D', 'DH', 'F', 'G', 'HH', 'JH', 'K', 'L', 'M', 'N', 'NG', 'P', 'R', 'S', 'SH', 'T', 'TH', 'V', 'W', 'Y', 'Z', 'ZH']
VOWS = ['AA', 'AE', 'AH', 'AO', 'AW', 'AY', 'EH', 'ER', 'EY', 'IH', 'IY', 'OW', 'OY', 'UH', 'UW']
MAP = {**dict(zip(CONS, 'bcdqfghjklmnxprsetovwyzu')), **dict(zip(VOWS, 'ABCDEFGHIJKLMNO'))}
INV = {v: k for k, v in MAP.items()}
def load(path):
    d = {}
    for ln in open(path, encoding='utf-8', errors='ignore'):
        ln = ln.split('#')[0].strip()
        if not ln: continue
        w, *ph = ln.split()
        if '(' in w or w in d: continue
        d[w] = ''.join(MAP[re.sub(r'\d', '', p)] for p in ph)
    return d
def phon(w, d): return d[w]
def show(s): return ' '.join(INV.get(c, c) for c in s)
