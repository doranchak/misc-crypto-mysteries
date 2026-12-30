# Language-ID models: Tatoeba sentences per language -> romanised a-z stream -> n-gram byte table,
# plus a held-out 686-letter control passage (mono-substituted) for calibration.
# Also English respelled by sound (CMUdict) in several schemes, some with a larger phoneme alphabet.
# Usage: python build_lang_tables.py TATDIR CMUDICT OUTDIR   (run with the scratch venv: pykakasi, pypinyin, unidecode, indic_transliteration)
import sys, os, re, json, random, unicodedata
import numpy as np
from unidecode import unidecode

TAT, CMU, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
CTRL_LEN = 686
CS = "abcdefghijklmnopqrstuvwxyz0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"

def romanize(code, text):
    if code == 'jpn':
        import pykakasi
        kk = romanize.kk = getattr(romanize, 'kk', None) or pykakasi.kakasi()
        out = []
        for it in kk.convert(text):
            h = it['hepburn']
            if it['orig'] == 'は': h = 'wa'
            if it['orig'] == 'へ': h = 'e'
            out.append(h)
        return ' '.join(out)
    if code in ('cmn', 'yue'):
        from pypinyin import lazy_pinyin
        return ' '.join(lazy_pinyin(text))
    if code in ('hin', 'mar', 'ben', 'tam', 'tel'):
        from indic_transliteration import sanscript
        src = {'hin': sanscript.DEVANAGARI, 'mar': sanscript.DEVANAGARI, 'ben': sanscript.BENGALI,
               'tam': sanscript.TAMIL, 'tel': sanscript.TELUGU}[code]
        return unidecode(sanscript.transliterate(text, src, sanscript.IAST))
    return unidecode(text)

def letters(s):
    return re.sub('[^a-z]', '', s.lower())

def table(s, A, n, fn):
    a = np.array([CS.index(c) for c in s], dtype=np.int64)
    idx = np.zeros(len(a) - n + 1, dtype=np.int64)
    for k in range(n):
        idx = idx * A + a[k:len(a) - n + 1 + k]
    c = np.bincount(idx, minlength=A ** n).astype(np.float64)
    lc = np.log(np.maximum(c, 1)); m = lc.max()
    np.where(c > 0, np.round(10 + 189 * lc / m), 0).astype(np.uint8).tofile(fn)
    return float((c > 0).mean())

def emit(name, s, A, info):
    mf = os.path.join(OUT, name + '.meta.json')
    if os.path.exists(mf):
        return json.load(open(mf))
    if len(s) < 4000:
        print('skip', name, len(s)); return None
    mid = len(s) // 2
    ctrl = s[mid:mid + CTRL_LEN]
    train = s[:max(0, mid - 2000)] + s[mid + CTRL_LEN + 2000:]
    train = train[:3_000_000]
    n = 4 if len(train) >= 300_000 else 3
    cov = table(train, A, n, os.path.join(OUT, name + '.bin'))
    syms = sorted(set(ctrl)); rnd = random.Random(name)
    nums = list(range(1, len(syms) + 1)); rnd.shuffle(nums); mp = dict(zip(syms, nums))
    open(os.path.join(OUT, name + '.ctrl'), 'w').write(' '.join(str(mp[c]) for c in ctrl) + '\n')
    open(os.path.join(OUT, name + '.ctrl.plain'), 'w').write(ctrl)
    meta = {'name': name, 'A': A, 'n': n, 'train': len(train), 'coverage': cov, 'ctrl_syms': len(syms)}
    meta.update(info)
    json.dump(meta, open(mf, 'w'))
    print(json.dumps(meta), flush=True)
    return meta

metas = []
for code in open(os.path.join(TAT, 'langs.txt')).read().split():
    fn = os.path.join(TAT, code + '.txt')
    if not os.path.exists(fn): continue
    if os.path.exists(os.path.join(OUT, code + '.meta.json')):
        metas.append(json.load(open(os.path.join(OUT, code + '.meta.json')))); continue
    txt = open(fn, encoding='utf-8', errors='ignore').read()
    if code in ('jpn', 'cmn', 'yue'):
        txt = '\n'.join(txt.split('\n')[:20000])
    if not txt.strip(): continue
    print('building', code, flush=True)
    s = letters(romanize(code, txt))
    m = emit(code, s, 26, {'kind': 'tatoeba'})
    if m: metas.append(m)

# ---- English by sound (from the Tatoeba English sentences: everyday register) ----
pron = {}
for ln in open(CMU, encoding='utf-8', errors='ignore'):
    p = ln.split()
    if not p or '(' in p[0]: continue
    pron[p[0]] = [re.sub(r'\d', '', x) for x in p[1:] if x != '#']
words = re.findall(r"[a-z']+", open(os.path.join(TAT, 'eng.txt'), encoding='utf-8').read().lower())
PH = ['AA','AE','AH','AO','AW','AY','B','CH','D','DH','EH','ER','EY','F','G','HH','IH','IY','JH','K','L','M','N','NG','OW','OY','P','R','S','SH','T','TH','UH','UW','V','W','Y','Z','ZH']
coarseV = {'AA':'o','AE':'a','AH':'u','AO':'o','AW':'ow','AY':'i','EH':'e','ER':'er','EY':'a','IH':'i','IY':'e','OW':'o','OY':'oi','UH':'u','UW':'u'}
C1 = {'B':'b','CH':'ch','D':'d','DH':'th','F':'f','G':'g','HH':'h','JH':'j','K':'k','L':'l','M':'m','N':'n','NG':'ng','P':'p','R':'r','S':'s','SH':'sh','T':'t','TH':'th','V':'v','W':'w','Y':'y','Z':'z','ZH':'zh'}
naiveV = {'AA':'ah','AE':'a','AH':'u','AO':'aw','AW':'ow','AY':'ai','EH':'e','ER':'ur','EY':'ay','IH':'i','IY':'ee','OW':'oh','OY':'oy','UH':'oo','UW':'oo'}

def phon_stream(fn_word, drop=False):
    out = []
    for w in words:
        w = w.strip("'")
        if w in pron: out.append(fn_word(pron[w]))
        elif not drop: out.append(letters(w))
    return ''.join(out)

# P1: one letter per vowel sound (coarse), digraphs th/sh/ch/ng as two letters
s = phon_stream(lambda ph: ''.join(coarseV.get(x) or C1[x] for x in ph))
m = emit('eng_phon_coarse', s, 26, {'kind': 'phonetic'}); metas.append(m)
# P2: naive respelling (ee, oo, ai, ay, oh ...)
s = phon_stream(lambda ph: ''.join(naiveV.get(x) or C1[x] for x in ph))
m = emit('eng_phon_naive', s, 26, {'kind': 'phonetic'}); metas.append(m)
# P3: one symbol per ARPAbet phoneme (39), no digraphs
P3 = {p: CS[i] for i, p in enumerate(PH)}
s = phon_stream(lambda ph: ''.join(P3[x] for x in ph), drop=True)
m = emit('eng_phon_39', s, 39, {'kind': 'phonetic', 'symbols': P3}); metas.append(m)
# P4: one symbol per phoneme but TH/DH -> t+h, SH -> s+h, CH -> c+h (the poster: "two separate consonants with one sound")
P4 = {p: CS[i] for i, p in enumerate([p for p in PH if p not in ('TH', 'DH', 'SH', 'CH')] + ['c_'])}
cidx = P4.pop('c_')
def p4(ph):
    o = ''
    for x in ph:
        if x in ('TH', 'DH'): o += P4['T'] + P4['HH']
        elif x == 'SH': o += P4['S'] + P4['HH']
        elif x == 'CH': o += cidx + P4['HH']
        else: o += P4[x]
    return o
s = phon_stream(p4, drop=True)
m = emit('eng_phon_36dig', s, 36, {'kind': 'phonetic', 'symbols': P4, 'C': cidx}); metas.append(m)
json.dump([x for x in metas if x], open(os.path.join(OUT, 'models.json'), 'w'), indent=0)
print('models', len([x for x in metas if x]))
